"""Protocol v3 driver (experiments.phase5) on synthetic panels and calibration files."""

from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from experiments import datasets, phase5 as v3, phase5_analysis as an
from experiments.phase3 import euroc_sensor
from prism import max_harm

N, K = v3.N, v3.K

SENSOR = """sensor_type: camera
comment: VI-Sensor cam0 (MT9M034)
T_BS:
  cols: 4
  rows: 4
  data: [0.0148655429818, -0.999880929698, 0.00414029679422, -0.0216401454975,
         0.999557249008, 0.0149672133247, 0.025715529948, -0.064676986768,
        -0.0257744366974, 0.00375618835797, 0.999660727178, 0.00981073058949,
         0.0, 0.0, 0.0, 1.0]
rate_hz: 20
resolution: [752, 480]
camera_model: pinhole
intrinsics: [458.654, 457.296, 367.215, 248.375] #fu, fv, cu, cv
distortion_model: radial-tangential
distortion_coefficients: [-0.28340811, 0.07395907, 0.00019359, 1.76187114e-05]
"""

IDENTITY = """sensor_type: visual-inertial
T_BS:
  cols: 4
  rows: 4
  data: [1.0, 0.0, 0.0, 0.0,
         0.0, 1.0, 0.0, 0.0,
         0.0, 0.0, 1.0, 0.0,
         0.0, 0.0, 0.0, 1.0]
"""


def capped_panel(rng, share):
    return [[rng.random() < share for _ in range(K)] for _ in range(2 * N)]


def offline(capped):
    return any(sum(capped[r][k] for r in range(a * N, (a + 1) * N) for k in range(K)) >= v3.HALF for a in (0, 1))


def panel(rng):
    """Atoms in thousandths, capped flags and seconds of one synthetic ordered pair."""
    level = [rng.choice((40, 120, 300)) for _ in range(2)]
    atoms = [[min(1000, max(0, round(rng.gauss(level[r >= N], 60)))) for _ in range(K)] for r in range(2 * N)]
    capped = [[a >= 1000 or rng.random() < 0.1 for a in row] for row in atoms]
    seconds = [[rng.uniform(8, 14) for _ in range(K)] for _ in range(2 * N)]
    prices = [rng.uniform(8, 14)] * N + [rng.uniform(8, 14)] * N
    return atoms, capped, seconds, prices


class Guard(unittest.TestCase):
    def test_online_guard_matches_the_full_panel_for_every_batch(self):
        rng = Random(11)
        for share, batch, trial in product((0.1, 0.3, 0.45, 0.5, 0.6, 0.9), (1, 2, 4, 16), range(30)):
            capped = capped_panel(rng, share)
            revealed = rng.sample(range(2 * N), rng.randrange(2 * N + 1))
            prices = [rng.uniform(1, 2) for _ in range(2 * N)]
            bought = []
            fires, extra = v3.guard(capped, revealed, prices, bought.extend, batch)
            self.assertEqual(fires, offline(capped))
            self.assertEqual(extra, bought)
            self.assertFalse(set(extra) & set(revealed))
            self.assertEqual(len(set(extra)), len(extra))

    def test_cheapest_pending_rows_first(self):
        capped = [[False, False, True] for _ in range(2 * N)]  # 8 capped last atoms per arm: undecided
        for r in range(N):
            capped[r][0] = r < 5  # arm 0 sees 5 capped atoms, 8 pending can reach 12
        prices = [10 - r for r in range(N)] + [1.0] * N
        bought = []
        fires, extra = v3.guard(capped, [], prices, bought.extend)
        self.assertTrue(fires)
        self.assertEqual(extra, sorted(range(N), key=lambda r: prices[r])[:7])

    def test_no_purchase_when_the_visible_atoms_decide(self):
        none = [[False] * K for _ in range(2 * N)]
        self.assertEqual(v3.guard(none, [], [1.0] * 2 * N, lambda rows: self.fail(rows)), (False, []))
        full = [[True] * K for _ in range(2 * N)]
        self.assertEqual(v3.guard(full, [], [1.0] * 2 * N, lambda rows: self.fail(rows)), (True, []))


class Audit(unittest.TestCase):
    def test_audits_reproduce_the_full_panel_and_count_costs(self):
        rng = Random(5)
        for trial in range(60):
            atoms, capped, seconds, prices = panel(rng)
            out = v3.audit_pair(atoms, capped, seconds, prices, permutations=8, seed=trial)
            totals = [sum(a) for a in atoms]
            self.assertEqual(out["certified"], max_harm(totals[:N], totals[N:], v3.EPS) <= v3.H)
            mandatory, full = v3.costs(seconds)
            self.assertAlmostEqual(mandatory, sum(s[0] + s[1] for s in seconds))
            for name in ("cuts", "batch"):
                res = out[name]
                bought = res["bought"]
                self.assertEqual(len(set(bought)), len(bought))
                self.assertAlmostEqual(res["saving"],
                                       (full - mandatory - sum(seconds[r][K - 1] for r in bought)) / full)
                self.assertLessEqual(res["saving_with_guard"], res["saving"])
                self.assertFalse(set(res["guard_extra"]) & set(bought))
                if out["certified"]:
                    self.assertEqual(res["guard_fires"], offline(capped))
                else:
                    self.assertEqual((res["guard_fires"], res["guard_extra"]), (False, []))
            rounds, bought = out["batch"]["rounds"], len(out["batch"]["bought"])
            self.assertTrue(-(-bought // v3.WORKERS) <= rounds <= bought)
            self.assertEqual(out["cuts"]["rounds"], len(out["cuts"]["bought"]))
            self.assertEqual(out["authorized"], out["certified"] and not offline(capped))
            self.assertLessEqual(out["random_saving"], 1)

    def test_unit_panels_cover_the_thirty_ordered_pairs(self):
        rng = Random(3)
        per = {}
        for c in range(6):
            atoms, capped, seconds, _ = panel(rng)
            per[c] = dict(loss=atoms[:N], cause=[["cap" if x else "ok" for x in row] for row in capped[:N]],
                          seconds=seconds[:N], proxy=atoms[N:])
        out = v3.unit_panels(per, {c: 10.0 + c for c in per})
        self.assertEqual(sorted(out), sorted(f"{c}-{i}" for c, i in v3.PAIRS))
        self.assertEqual(len(out), 30)
        self.assertEqual(len(v3.proxy_panels(per)), 30)


class Outcome(unittest.TestCase):
    def outcomes(self, a, qa, b, qb):
        return {"0": dict(ate=a, coverage=qa), "1": dict(ate=b, coverage=qb)}

    def test_harm_cases(self):
        eta = 0.01
        self.assertTrue(v3.harm(self.outcomes(0.05, 1, 0.03, 1), 0, 1, eta)["harmful"])
        self.assertFalse(v3.harm(self.outcomes(0.035, 1, 0.03, 1), 0, 1, eta)["harmful"])
        self.assertTrue(v3.harm(self.outcomes(0.03, 0.9, 0.03, 1), 0, 1, eta)["harmful"])
        self.assertFalse(v3.harm(self.outcomes(0.03, 0.96, 0.03, 1), 0, 1, eta)["harmful"])
        self.assertTrue(v3.harm(self.outcomes(None, 1, 0.03, 1), 0, 1, eta)["harmful"])
        self.assertFalse(v3.harm(self.outcomes(0.03, 1, None, 1), 0, 1, eta)["harmful"])
        self.assertTrue(v3.harm(self.outcomes(0.03, 0.5, None, 1), 0, 1, eta)["harmful"])
        self.assertIsNone(v3.harm(self.outcomes(None, 1, None, 1), 0, 1, eta)["harmful"])
        self.assertTrue(v3.harm(self.outcomes(None, 0.5, None, 1), 0, 1, eta)["harmful"])

    def test_atom_causes(self):
        pose = lambda x: [1, 0, 0, x, 0, 1, 0, 0, 0, 0, 1, 0]
        ref = {300 + i: np.array([0.1 * i, 0, 0]) for i in range(10)}
        exact = dict(first=300, poses_wc=[pose(0.1 * i) for i in range(10)])
        a = v3.atom(exact, ref, 0.2)
        self.assertEqual((a["cause"], a["loss"], a["q"]), ("ok", 0, 1.0))
        self.assertEqual(v3.atom(dict(failed=True, poses_wc=[]), ref, 0.2)["cause"], "failed")
        few = dict(first=300, poses_wc=[pose(0)] * 5 + [None] * 5)
        self.assertEqual(v3.atom(few, ref, 0.2)["cause"], "few_poses")
        elsewhere = dict(first=900, poses_wc=[pose(0.1 * i) for i in range(10)])
        self.assertEqual(v3.atom(elsewhere, ref, 0.2)["cause"], "no_reference")
        noisy = dict(first=300, poses_wc=[pose(0.1 * i + (0.5 if i % 2 else -0.5)) for i in range(10)])
        b = v3.atom(noisy, ref, 0.2)
        self.assertEqual((b["cause"], b["loss"]), ("cap", 700))


class Calibration(unittest.TestCase):
    def test_doubling_rule(self):
        self.assertEqual(v3.calibration_rule([0.001] * 10, [0.05] * 10)["eta"], 0.010)
        self.assertEqual(v3.calibration_rule([0.008] * 10, [0.05] * 10)["eta"], 0.020)
        # 0.30 m reaches D = 0.7 eta / 0.03 up to eta = 0.0129: one doubling is enough
        self.assertEqual(v3.calibration_rule([0.001] * 10, [0.30] * 3 + [0.05] * 7)["eta"], 0.020)
        out = v3.calibration_rule([1.0] * 10, [5.0] * 10)
        self.assertEqual((out["eta"], len(out["steps"])), (0.080, v3.MAX_DOUBLINGS + 1))

    def test_provisional_records_only_in_development(self):
        if v3.ETA["euroc"] is None:
            self.assertEqual(v3.records("dev", "euroc"), v3.OUT["dev"] / "provisional")
            self.assertEqual(v3.eta("euroc", "dev"), v3.ETA_START)
            with self.assertRaises(RuntimeError):
                v3.eta("euroc", "test")
        self.assertEqual(v3.records("test", "tum"), v3.OUT["test"])
        self.assertEqual(v3.records("dev", "tum"), v3.OUT["dev"])


class TestGate(unittest.TestCase):
    """The gate of every test step, checked with stand-in files; no test step is run."""

    def test_no_test_step_without_a_committed_registration(self):
        with patch.object(v3, "REGISTRATION", v3.ROOT / "docs" / "osf" / "missing-registration.txt"):
            with self.assertRaisesRegex(RuntimeError, "registration"):
                v3.test_allowed()

    def test_the_protocol_must_match_its_seal(self):
        stand_in = v3.SEAL  # tracked and never edited, as the registration file will be
        with TemporaryDirectory() as tmp, patch.object(v3, "REGISTRATION", stand_in):
            wrong = Path(tmp) / "seal.txt"
            wrong.write_text("0" * 64 + "  docs/protocolo-v3.md\n")
            with patch.object(v3, "SEAL", wrong), self.assertRaisesRegex(RuntimeError, "seal"):
                v3.test_allowed()
            v3.test_allowed()  # the real seal matches the protocol


class Units(unittest.TestCase):
    def test_split_and_latency_plans_are_fixed(self):
        dev, test = v3.euroc_split()
        self.assertEqual(sorted(u[:3] for u in dev), ["MH_", "V1_", "V2_"])
        self.assertEqual(sorted(dev + test), sorted(datasets.EUROC_SEQUENCES))
        self.assertEqual(len(test), 8)
        self.assertEqual(v3.euroc_split(), (dev, test))
        self.assertFalse(set(v3.TUM_V3) & set(v3.TUM_DEV))
        for ds, unit in [("euroc", u) for u in dev + test] + [("tum", u) for u in v3.TUM_V3]:
            pair, order = v3.latency_plan(ds, unit)
            self.assertIn(pair, v3.PAIRS)
            self.assertEqual(sorted(order), sorted(v3.SCHEDULES))
            self.assertEqual(v3.latency_plan(ds, unit), (pair, order))

    def test_euroc_reference_is_the_cam0_centre(self):
        with TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "unit").mkdir()
            (tmp / "unit" / "cam0.yaml").write_text(SENSOR)
            (tmp / "gt.yaml").write_text(IDENTITY)
            rows = ["#timestamp,p_x,p_y,p_z,q_w,q_x,q_y,q_z,v_x,v_y,v_z"]
            c, s = np.cos(np.pi / 6), np.sin(np.pi / 6)
            rows.append("1000000000,1.0,2.0,3.0,1.0,0.0,0.0,0.0,0,0,0")
            rows.append(f"1050000000,1.0,2.0,3.0,{c},0.0,0.0,{s},0,0,0")  # rotation of 60 degrees about z
            (tmp / "gt.csv").write_text("\n".join(rows) + "\n")
            stamps, centres = v3.euroc_reference(tmp / "gt.csv", tmp / "unit")
            t_BC = euroc_sensor(tmp / "unit" / "cam0.yaml")["T_BS"][:3, 3]
            self.assertEqual(stamps.tolist(), [1.0, 1.05])
            np.testing.assert_allclose(centres[0], [1, 2, 3] + t_BC)
            Rz = np.array([[0.5, -np.sqrt(3) / 2, 0], [np.sqrt(3) / 2, 0.5, 0], [0, 0, 1]])
            np.testing.assert_allclose(centres[1], [1, 2, 3] + Rz @ t_BC)
            found = v3.reference_index("euroc", tmp / "gt.csv", tmp / "unit", [1.001, 1.03, 1.0525])
            self.assertEqual(sorted(found), [0, 2])

    def test_euroc_sensor_parses_calibration(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "cam0.yaml"
            path.write_text(SENSOR)
            cam = euroc_sensor(path)
        self.assertEqual(cam["resolution"], [752, 480])
        self.assertEqual(cam["intrinsics"], [458.654, 457.296, 367.215, 248.375])
        self.assertEqual(len(cam["distortion"]), 4)
        self.assertAlmostEqual(cam["T_BS"][1, 3], -0.064676986768)
        np.testing.assert_allclose(cam["T_BS"][3], [0, 0, 0, 1])


def synthetic_unit(rng, ds, unit, harm_share):
    """A decision and an outcome record with the layout written by experiments.phase5."""
    pairs, proxy, windows = {}, {}, {}
    for c, i in v3.PAIRS:
        atoms, capped, seconds, prices = panel(rng)
        key = f"{c}-{i}"
        pairs[key] = v3.audit_pair(atoms, capped, seconds, prices, permutations=4, seed=c)
        proxy[key] = dict(certified=rng.random() < 0.5)
        windows[key] = dict(harmful=rng.random() < harm_share, delta_ate=rng.gauss(0, 0.01), delta_coverage=0.0)
    atoms = {str(c): dict(cause=[["ok", "cap", "ok"]] * N) for c in range(6)}
    decision = dict(pairs=pairs, proxy=proxy, atoms=atoms, eta=0.01)
    outcome = dict(windows={v3.SEGMENT: dict(pairs=windows), v3.LATER: None})
    return dict(dataset=ds, unit=unit, decision=decision, outcome=outcome, latency=None)


class Analysis(unittest.TestCase):
    def test_primaries_on_synthetic_units(self):
        rng = Random(2)
        records = [synthetic_unit(rng, "euroc" if j < 3 else "tum", f"u{j}", 0.2) for j in range(6)]
        out = an.analyse(records)
        rows = [r for rec in records for r in an.pair_rows(rec)]
        self.assertEqual(out["pairs"], 180)
        auth = [r for r in rows if r["authorized"]]
        self.assertEqual(out["p1"]["authorized"], len(auth))
        self.assertEqual(out["p1"]["harmful"], sum(r["harm"] for r in auth))
        self.assertAlmostEqual(out["p1"]["estimate"], out["p1"]["harmful"] / len(auth))
        self.assertGreaterEqual(out["p1"]["upper"], out["p1"]["estimate"])
        self.assertAlmostEqual(out["p3"]["estimate"], np.mean([r["saving_with_guard"] for r in rows]))
        self.assertLessEqual(out["p3"]["lower"], out["p3"]["estimate"])
        self.assertAlmostEqual(out["p2"]["estimate"], np.mean([r["saving"] - r["random_saving"] for r in rows]))
        self.assertEqual(sorted(out["by_dataset"]), ["euroc", "tum"])
        units = out["by_unit"]
        self.assertEqual(len(units), 6)
        self.assertEqual(sum(u["pairs"] for u in units.values()), 180)
        self.assertEqual(sum(u["harmful_authorized"] for u in units.values()), out["p1"]["harmful"])
        self.assertEqual(sum(u["authorized"] for u in units.values()), out["p1"]["authorized"])
        self.assertEqual(an.analyse(records), out)  # fixed seed

    def test_no_harm_gives_a_zero_bound_and_power_decides(self):
        rng = Random(4)
        records = [synthetic_unit(rng, "tum", f"u{j}", 0.0) for j in range(4)]
        out = an.p1([r for rec in records for r in an.pair_rows(rec)])
        self.assertEqual((out["harmful"], out["upper"]), (0, 0.0))
        self.assertEqual(out["success"], out["power"] >= an.P1_POWER)

    def test_cluster_bootstrap_resamples_whole_clusters(self):
        clusters = [[1.0] * 3, [0.0] * 3]
        boots, dropped = an.cluster_bootstrap(clusters, lambda cs: np.mean([x for c in cs for x in c]), 2000)
        self.assertEqual(dropped, 0)
        self.assertEqual(sorted(set(np.round(boots, 6))), [0.0, 0.5, 1.0])
        empty, dropped = an.cluster_bootstrap(clusters, lambda cs: None, 10)
        self.assertEqual((len(empty), dropped), (0, 10))


if __name__ == "__main__":
    unittest.main()

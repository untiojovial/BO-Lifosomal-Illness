"""Deterministic parts of the protocol v2 study (no backend, no network)."""

from fractions import Fraction
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

import numpy as np

from experiments import phase3, phase3_analysis as analysis, phase3_report as report, phase3_study as study
from pilot.common import aligned_rmse


def write_list(path, stamps, folder):
    lines = ["# header", "# file", "# timestamp filename"]
    lines += [f"{t:.6f} {folder}/{t:.6f}.png" for t in stamps]
    Path(path).write_text("\n".join(lines) + "\n")


class Association(unittest.TestCase):
    def test_nearest_unique_within_20ms(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            write_list(base / "rgb.txt", [0.000, 0.033, 0.066, 0.200], "rgb")
            write_list(base / "depth.txt", [0.005, 0.030, 0.031, 0.150], "depth")
            rows = phase3.associate(base)
        self.assertEqual([round(t, 3) for t, _, _ in rows], [0.0, 0.033])
        self.assertEqual(rows[0][2], "depth/0.005000.png")
        self.assertEqual(rows[1][2], "depth/0.031000.png")


class Settings(unittest.TestCase):
    def test_tum_calibration_by_group(self):
        text = phase3.tum_settings(Path("freiburg2_desk"), 4, (480, 640))
        self.assertIn("Camera1.fx: 520.9", text)
        self.assertIn("RGBD.DepthMapFactor: 5000.0", text)
        self.assertIn("ORBextractor.nFeatures: 2100", text)
        self.assertIn("ORBextractor.iniThFAST: 12", text)
        with self.assertRaises(ValueError):
            phase3.tum_settings(Path("freiburg9_x"), 0, (480, 640))

    def test_perturbation_matches_pilot(self):
        image = np.random.default_rng(1).integers(0, 256, (6, 7), dtype=np.uint8)
        self.assertIsNone(phase3.perturbation(-1))
        ours = phase3.perturbation(5012)
        rng = np.random.default_rng(5012)  # pilot.worker, inline
        gamma, gain, sigma = rng.uniform(0.72, 1.45), rng.uniform(0.72, 1.05), rng.uniform(2, 9)
        lut = (255 * gain * (np.arange(256) / 255) ** gamma).astype(np.float32)
        for _ in range(2):
            expected = np.uint8(np.clip(lut[image] + rng.normal(0, sigma, image.shape), 0, 255))
            np.testing.assert_array_equal(ours(image), expected)


def record(first, positions):
    return dict(
        first=first,
        poses_wc=[
            None if p is None else [1, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, 1, p[2]] for p in positions
        ],
    )


class SecondBackend(unittest.TestCase):
    def test_open3d_grid_mirrors_orb_grid(self):
        from pilot.common import CONFIGS

        self.assertEqual(len(phase3.OPEN3D_CONFIGS), len(CONFIGS))
        # Same 3 x 2 layout: the first axis varies slowest in both lists.
        for (n, fast), (gate, term) in zip(CONFIGS, phase3.OPEN3D_CONFIGS):
            self.assertEqual((n - 900) // 600, (0.03, 0.07, 0.15).index(gate))
            self.assertEqual(fast == 28, term == "color")
        self.assertEqual(phase3.OPEN3D_CONFIGS[study.CONTROL[0]], (0.03, "color"))
        self.assertEqual(phase3.OPEN3D_CONFIGS[study.CONTROL[1]], (0.15, "hybrid"))

    def test_open3d_intrinsics_halved(self):
        w, h, fx, fy, cx, cy = phase3.open3d_intrinsics("freiburg1")
        self.assertEqual((w, h), (320, 240))
        self.assertAlmostEqual(fx, 517.3 / 2)
        self.assertAlmostEqual(cy, 255.3 / 2)

    def test_open3d_refuses_kitti(self):
        with self.assertRaises(ValueError):
            phase3.scene_run("kitti", Path("00"), "unused", "search", 0, -1, backend="open3d")


class PlaceInliers(unittest.TestCase):
    """The place check counts inliers of an estimated fundamental matrix only."""

    def fake_cv2(self, fundamental, mask):
        from types import SimpleNamespace

        class Match:
            def __init__(self, i):
                self.queryIdx, self.trainIdx, self.distance = i, i, 1.0

        matcher = SimpleNamespace(knnMatch=lambda a, b, k: [(Match(i), SimpleNamespace(distance=10.0)) for i in range(len(a))])
        return SimpleNamespace(
            BFMatcher=lambda norm: matcher,
            NORM_HAMMING=6,
            FM_RANSAC=8,
            findFundamentalMat=lambda x, y, method, threshold, confidence: (fundamental, mask),
        )

    def run_with(self, fake):
        import sys
        from unittest import mock

        points = np.zeros((20, 2), np.float32)
        descriptors = np.zeros((20, 32), np.uint8)
        with mock.patch.dict(sys.modules, {"cv2": fake}):
            return study._inliers((points, descriptors), (points, descriptors))

    def test_no_matrix_means_no_inliers(self):
        garbage = np.full((20, 1), 236, np.uint8)  # what OpenCV 5.1 returned for 06-10
        self.assertEqual(self.run_with(self.fake_cv2(None, garbage)), 0)

    def test_counts_mask_entries(self):
        mask = np.zeros((20, 1), np.uint8)
        mask[:7] = 1
        self.assertEqual(self.run_with(self.fake_cv2(np.eye(3), mask)), 7)


class Loss(unittest.TestCase):
    def test_proxy_scale_and_coverage(self):
        path = [(i, np.sin(i), 0.0) for i in range(10)]
        shifted = [(x, y, 0.01 * (-1) ** i) for i, (x, y, _) in enumerate(path)]
        self.assertEqual(phase3.proxy(record(0, path), record(0, path), 0.5), 0)
        rmse, _ = aligned_rmse(np.array(shifted), np.array(path))
        self.assertGreater(rmse, 0.009)
        for d0 in (0.05, 0.5):
            loss = phase3.proxy(record(0, path), record(0, shifted), d0)
            self.assertEqual(loss, round(700 * rmse / d0))
        half = path[:5] + [None] * 5
        self.assertEqual(phase3.proxy(record(0, path), record(0, half), 0.5), 1000)
        seven = path[:7] + [None] * 3
        self.assertEqual(phase3.proxy(record(0, path), record(0, seven), 0.5), 90)


class Lottery(unittest.TestCase):
    def setUp(self):
        self.place = dict(pairs={f"{x}-{y}": dict(max_inliers=0) for x, y in [("02", "05")]})
        self.counts = {n: (950 if i % 3 else 800) for i, n in enumerate(study.TUM_CANDIDATES)}

    def test_deterministic_and_disjoint(self):
        a = study.lottery("ab" * 32, self.place, self.counts)
        b = study.lottery("ab" * 32, self.place, self.counts)
        self.assertEqual(a, b)
        for ds in ("kitti", "tum"):
            self.assertFalse(set(a[ds]["dev"]) & set(a[ds]["test"]))
        self.assertEqual(len(set(a["kitti"]["dev"]) & set(study.KITTI_NOGT)), 2)
        self.assertEqual(len(a["kitti"]["test"]), 5 + 6)
        eligible = [n for n, c in self.counts.items() if c >= 900]
        self.assertEqual(sorted(a["tum"]["dev"] + a["tum"]["test"]), sorted(eligible))
        self.assertEqual(len(a["tum"]["dev"]), len(eligible) // 2)
        self.assertNotEqual(a, study.lottery("cd" * 32, self.place, self.counts))

    def test_place_matches_move_and_group(self):
        place = dict(
            pairs={
                "08-05": dict(max_inliers=400),
                "02-09": dict(max_inliers=200),
                "00-13": dict(max_inliers=151),
                "06-10": dict(max_inliers=149),
            }
        )
        units = study.lottery("12" * 32, place, self.counts)
        self.assertIn("05", units["kitti"]["dev"])
        self.assertIn("13", units["kitti"]["dev"])
        self.assertEqual(units["kitti"]["moved_to_dev"], ["05", "13"])
        self.assertEqual(len(set(units["kitti"]["dev"]) & set(study.KITTI_NOGT)), 2)
        groups = units["kitti"]["groups"]
        self.assertEqual(groups["02"], groups["09"])
        self.assertNotEqual(groups["06"], groups["10"])


class FakeRunner:
    def __init__(self, harm):
        self.harm = harm

    def loss(self, segment, cfg, seed):
        rng = Random(1000 * cfg + seed)
        base = 200 + rng.randrange(20)
        return base + (self.harm if cfg == 3 else 0)

    def seconds(self, segment, cfg, seed):
        return 10.0 + cfg + (seed % 7) / 10


class Audit(unittest.TestCase):
    def test_rules_agree_and_costs(self):
        for harm, accept in [(0, True), (150, False)]:
            panel = study.audit(FakeRunner(harm), (3, 1))
            self.assertEqual(panel["accept"], accept)
            self.assertEqual(panel["full"]["replays"], 50)
            for rule in study.RULES:
                r = panel["rules"][rule]
                self.assertEqual(r["accept"], accept)
                self.assertGreaterEqual(r["replays"], 34)
                self.assertLessEqual(r["seconds"], panel["full"]["seconds"] + 1e-9)
            self.assertGreaterEqual(panel["saving"], 0)
            self.assertLess(panel["saving"], 16 / 50 + 0.05)
            json.dumps(panel, allow_nan=False)

    def test_fractional_breaking_gamma_is_serialisable(self):
        # Rows 0-2 of the transfer arm and rows 1-2 of the local arm are high: one harmful
        # physical pair (d = 1 <= h = 2) but three in the free coupling (nu = 3), so
        # breaking_gamma = (2 - 1) / (3 - 1), a Fraction that JSON cannot encode by itself.
        runner = FakeRunner(0)
        high = {3: {0, 1, 2}, 1: {1, 2}}
        runner.loss = lambda s, c, seed: FakeRunner.loss(runner, s, c, seed) + (
            150 if (seed - 5000) // 10 in high[c] else 0
        )
        panel = study.audit(runner, (3, 1))
        self.assertEqual((panel["diagonal_harm"], panel["max_harm"]), (1, 3))
        self.assertFalse(panel["accept"])
        gamma = panel["breaking_gamma"]
        self.assertIsInstance(gamma, float)
        self.assertEqual(gamma, 0.5)
        self.assertEqual(float(Fraction(panel["breaking_gamma_exact"])), gamma)
        json.dumps(panel, allow_nan=False)


class Analysis(unittest.TestCase):
    def units(self):
        out = []
        for i, harm in enumerate([0, 0, 150, 0, 0]):
            runner = FakeRunner(harm)
            runner.loss = (lambda r, j: lambda s, c, seed: FakeRunner.loss(r, s, c, seed + j))(runner, i)
            panel = study.audit(runner, (3, 1))
            geometry = dict(
                transfer_vs_local=dict(delta_ate=0.3 if harm else 0.01, delta_coverage=0.0, harmful=bool(harm),
                                       relative=None),
                local_repeat=dict(delta_ate=0.001),
            )
            out.append(dict(dataset="kitti", unit=f"{i:02}", panel=panel, coincidence=False,
                            search=dict(seconds=1.0), geometry=geometry))
        return out

    def test_replay_reproduces_and_p2(self):
        units = self.units()
        for u in units:
            again = analysis.replay_panel(u["panel"])
            self.assertEqual(again["accept"], u["panel"]["accept"])
            self.assertAlmostEqual(again["saving"], u["panel"]["saving"], places=12)
        result = analysis.analyse(units, dict(kitti=0.2, tum=0.005), {})
        self.assertEqual(result["p2"]["units"], 5)
        self.assertLessEqual(result["p2"]["ci95"][0], result["p2"]["mean"])
        events = result["p1"]["eta x1.0"]
        self.assertEqual(events["units"], 5)
        self.assertEqual(events["authorize_and_harm"], 0)
        self.assertAlmostEqual(events["upper95"], 1 - 0.05 ** (1 / 5), places=9)
        self.assertEqual(events["upper95_defined"], events["upper95"])
        self.assertEqual(events["relative_units"], 0)  # the fake geometry has no relative field
        self.assertIsNone(events["relative_upper95"])
        self.assertEqual(analysis.noise_check(units)["kitti"]["doubled"], False)

    def test_report_macros_and_rows(self):
        units = self.units()
        result = analysis.analyse(units, dict(kitti=0.2, tum=0.005), {})
        result["eta"] = dict(kitti=0.2, tum=0.005)
        result["calibration"] = analysis.calibration(units, result["eta"])
        units[0]["coincidence"] = True  # an authorized control pair, not a transfer
        names = report.macros(result, "dev", "Orb", units, dict(tum=dict(p90_abs_delta_ate=0.006015)))
        self.assertEqual(names["devOrbAuthorizedAll"], "4")
        self.assertEqual(names["devOrbNoiseTum"], "0.0060")
        self.assertEqual((names["devOrbTransfers"], names["devOrbAuthorizedTransfers"]), ("4", "3"))
        self.assertEqual((names["devOrbControls"], names["devOrbAuthorizedControls"]), ("1", "1"))
        self.assertEqual((names["devOrbDeclinedDefined"], names["devOrbDeclinedHarmless"]), ("1", "0"))
        self.assertEqual((names["devOrbGoodRejectedDefined"], names["devOrbHarmful"]), ("0.0", "1"))
        self.assertTrue(all(k.isalpha() for k in names))
        self.assertEqual(names["devOrbUnits"], "5")
        self.assertEqual(names["devOrbMean"], f'{100 * result["p2"]["mean"]:.1f}')
        self.assertEqual(names["devOrbLowerFine"], f'{100 * result["p2"]["lower95"]:.2f}')
        self.assertEqual(names["devOrbAuthHarm"], "0")
        self.assertEqual(names["devOrbEtaKitti"], "0.2")
        rows = report.unit_rows(units)
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(r.endswith(r"\\") and r.count("&") == 8 for r in rows))
        self.assertIn("decline", rows[2])
        self.assertIn("$+0.300$ & yes", rows[2])
        # With the final eta from the analysis, the verdict follows P1, not the geometry file.
        harm = report.final_harm(result)
        self.assertIn("$+0.300$ & yes", report.unit_rows(units, harm)[2])
        relaxed = {k: False for k in harm}
        self.assertIn("$+0.300$ & no", report.unit_rows(units, relaxed)[2])
        with self.assertRaises(ValueError):
            report.macros(result, "dev", "Orb2")
        sens = report.sensitivity_rows(result)
        self.assertTrue(sens[0].startswith("Protocol") and sens[0].endswith(r"\\"))
        self.assertTrue(all(r.count("&") == 4 for r in sens))
        fig = "\n".join(report.dots(units, result, "Orb"))
        self.assertEqual(fig.count("("), 2 * 2 + 5)  # band corners, mean ends, one point per unit
        self.assertIn("[declined]", fig)

    def test_rule_choice_macros(self):
        def cell(spent, share):
            return dict(panels=10276, skipped=524, authorized_share=share, mean_oracle=1.0,
                        mean_spent=dict(zip(("cuts", "balance", "rounds", "cheapest"), spent)))
        levels = {"1.0": cell((3, 4, 5, 6), 0.9), "5.0": cell((5, 4, 6, 7), 0.1)}
        summary = dict(overall=dict(unit={"None": cell((4, 4.5, 5, 4.4), 0.5)},
                                    seconds={"None": cell((20, 25, 30, 26), 0.5)}),
                       by_stress=dict(unit=levels, seconds=levels))
        names = report.rule_choice_macros(summary)
        self.assertTrue(all(k.isalpha() for k in names))
        self.assertEqual(names["rcPanels"], "10{,}276")
        self.assertEqual((names["rcUnitCuts"], names["rcSecCuts"]), ("4.00", "20.0"))
        self.assertEqual((names["rcUnitCutsWins"], names["rcStressLevels"]), ("1", "2"))
        self.assertEqual((names["rcAuthMild"], names["rcUnitBalanceHarsh"]), ("90.0", "4.00"))

    def test_clopper_pearson(self):
        self.assertAlmostEqual(analysis.clopper_pearson_upper(0, 20), 1 - 0.05 ** (1 / 20), places=9)
        self.assertEqual(analysis.clopper_pearson_upper(3, 3), 1.0)


class Completeness(unittest.TestCase):
    PLAN = dict(
        kitti=dict(dev=["01"], test=["02", "11"], reference=["00", "01", "02"]),
        tum=dict(dev=["fr1"], test=["fr2"], reference=["fr1", "fr2"]),
    )

    @staticmethod
    def unit(dataset, name, backend="orb", phase="test", geometry=True):
        return dict(dataset=dataset, unit=name, backend=backend, phase=phase, geometry={} if geometry else None)

    def test_complete_folders_pass(self):
        orb = [self.unit("kitti", "02"), self.unit("kitti", "11", geometry=False), self.unit("tum", "fr2")]
        self.assertEqual(analysis.completeness(orb, self.PLAN, "test"), {})
        dense = [self.unit("tum", "fr2", backend="open3d")]
        self.assertEqual(analysis.completeness(dense, self.PLAN, "test"), {})

    def test_gaps_are_reported(self):
        # A missing unit, a unit of another phase and a referenced unit without geometry.
        units = [self.unit("kitti", "02", geometry=False), self.unit("tum", "fr1", phase="dev")]
        gaps = analysis.completeness(units, self.PLAN, "test")
        self.assertEqual(gaps["missing"], ["kitti-11", "tum-fr2"])
        self.assertEqual(gaps["unexpected"], ["tum-fr1"])
        self.assertEqual(gaps["wrong_phase"], ["tum-fr1"])
        self.assertEqual(gaps["missing_geometry"], ["kitti-02"])
        mixed = [self.unit("tum", "fr2"), self.unit("tum", "fr2", backend="open3d")]
        self.assertIn("backends", analysis.completeness(mixed, self.PLAN, "test"))

    def test_report_refuses_a_provisional_analysis(self):
        with TemporaryDirectory() as tmp:
            Path(tmp, "analysis.json").write_text(json.dumps(dict(provisional=dict(missing=["kitti-02"]))))
            with self.assertRaises(SystemExit):
                report.write(tmp, "test", "Orb", Path(tmp) / "generated")


class Geometry(unittest.TestCase):
    def test_delta_ate_and_coverage_rule(self):
        with TemporaryDirectory() as tmp:
            ref = Path(tmp) / "gt.txt"
            route = [(0.5 * i, 5 * np.sin(i / 40), 0.0) for i in range(900)]
            gt = [[1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z] for x, y, z in route]
            ref.write_text("\n".join(" ".join(map(str, r)) for r in gt) + "\n")
            good = record(600, route[600:900])
            bad = record(600, [(x, y, 0.3 * (-1) ** i) for i, (x, y, _) in enumerate(route[600:])])
            short = record(600, route[600:800] + [None] * 100)
            harm = study.compare("kitti", bad, good, ref)
            self.assertAlmostEqual(harm["delta_ate"], 0.3, places=2)
            self.assertTrue(harm["harmful"])
            self.assertFalse(study.compare("kitti", good, bad, ref)["harmful"])
            self.assertTrue(study.compare("kitti", short, good, ref)["harmful"])


if __name__ == "__main__":
    unittest.main()


class References(unittest.TestCase):
    def test_scope_fetches_only_committed_units_of_the_backend(self):
        units = dict(
            kitti=dict(dev=["01"], reference=["01"]),
            tum=dict(dev=["fr_a", "fr_b"], reference=["fr_a"]),
        )
        with TemporaryDirectory() as tmp:
            out, refs = Path(tmp) / "out", Path(tmp) / "refs"
            (out / "decisions").mkdir(parents=True)
            for key in ("kitti-01", "tum-fr_a", "tum-fr_b"):
                (out / "decisions" / f"{key}.json").write_text("{}\n")
            fetched = []
            with mock.patch.object(study, "committed", return_value=True), \
                    mock.patch.object(study.datasets, "kitti_poses", side_effect=lambda u, o: fetched.append(u) or "k"), \
                    mock.patch.object(study.datasets, "tum_groundtruth", side_effect=lambda u, o: fetched.append(u) or "t"):
                receipt = study.references(out, "dev", units, refs, scope=("tum",))
            self.assertEqual(fetched, ["fr_a"])
            self.assertEqual(receipt["references_sha256"], {"tum-fr_a": "t"})
            self.assertEqual(set(receipt["decisions_sha256"]), {"tum-fr_a"})
            self.assertTrue((out / "reference-receipt.json").exists())

    def test_refuses_uncommitted_decisions(self):
        units = dict(kitti=dict(dev=["01"], reference=["01"]), tum=dict(dev=[], reference=[]))
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "decisions").mkdir()
            (out / "decisions" / "kitti-01.json").write_text("{}\n")
            with mock.patch.object(study, "committed", return_value=False), \
                    mock.patch.object(study.datasets, "kitti_poses") as fetch:
                with self.assertRaises(RuntimeError):
                    study.references(out, "dev", units, out / "refs")
            fetch.assert_not_called()


class TestGate(unittest.TestCase):
    def test_test_phase_needs_committed_registration_and_seal(self):
        with TemporaryDirectory() as tmp:
            reg = Path(tmp) / "registro.txt"
            with mock.patch.object(study, "REGISTRATION", reg), \
                    mock.patch.object(study, "committed", return_value=True):
                with self.assertRaises(RuntimeError):
                    study.run_unit("test", "kitti", "02", None, None, tmp, tmp, {}, "orb")
                reg.write_text("https://osf.io/abcde\n")
                study.test_allowed()  # registered, and the real protocol matches its seal
                with mock.patch.object(study, "committed", return_value=False):
                    with self.assertRaises(RuntimeError):
                        study.test_allowed()
                seal = Path(tmp) / "sello.txt"
                seal.write_text("0" * 64 + "  docs/protocolo-v2.md\n")
                with mock.patch.object(study, "SEAL", seal):
                    with self.assertRaises(RuntimeError):
                        study.test_allowed()

"""Exploratory baselines recomputed from stored panels (experiments.phase4_baselines)."""

from random import Random
import unittest

from experiments import phase3_study as study, phase4_baselines as base
from tests.test_phase3 import FakeRunner


def decision(harm, unit, jitter=0):
    runner = FakeRunner(harm)
    runner.loss = lambda s, c, seed: FakeRunner.loss(runner, s, c, seed + jitter)
    return dict(dataset="kitti", unit=unit, panel=study.audit(runner, (3, 1)))


class Baselines(unittest.TestCase):
    def test_hindsight_bounds_the_cut_rule(self):
        for harm, accept in [(0, True), (150, False)]:
            record = base.unit_record(decision(harm, "00"))
            self.assertEqual(record["accept"], accept)
            oracle = record["hindsight"]
            # The hindsight audit decides with the fewest seconds of any exact rule,
            # and no rule saves more than skipping every optional replay.
            self.assertGreaterEqual(oracle["saving"] + 1e-12, record["cuts_saving"])
            self.assertLessEqual(oracle["saving"], record["ceiling"] + 1e-12)
            self.assertLessEqual(oracle["bought"], record["cuts_bought"] + 16)
            for name in ("impute", "conservative", "optimistic"):
                self.assertAlmostEqual(record["shortcuts"][name]["saving"], record["ceiling"], places=12)
            self.assertGreater(record["shortcuts"]["half_panel"]["saving"], record["ceiling"])

    def test_one_sided_shortcuts_err_in_one_direction_only(self):
        rng = Random(5)
        records = [base.unit_record(decision(rng.choice([0, 0, 60, 150]), f"{i:02}", rng.randrange(50)))
                   for i in range(12)]
        summary = base.summarize(records)["shortcuts"]
        # Pending atoms at their unfavourable ends can only lose authorizations,
        # at their favourable ends can only add them.
        self.assertEqual(summary["conservative"]["wrong_authorize"], 0)
        self.assertEqual(summary["optimistic"]["wrong_decline"], 0)
        for name in base.SHORTCUTS:
            s = summary[name]
            self.assertEqual(s["agree"] + s["wrong_authorize"] + s["wrong_decline"], s["units"])

    def test_summary_capture_and_macros(self):
        records = [base.unit_record(decision(h, f"{i:02}")) for i, h in enumerate([0, 150, 0])]
        summary = base.summarize(records)
        self.assertEqual((summary["authorized"]["units"], summary["declined"]["units"]), (2, 1))
        self.assertLessEqual(summary["all"]["captured"], 1 + 1e-12)
        result = dict(test=dict(orb=dict(summary=summary)))
        empty = dict(authorized_harmful=0, authorized_harmless=0)
        geometry = dict(reference=0, harmful=0, harmless=0,
                        **{k: dict(empty) for k in ("exact", "authorize_all", *base.SHORTCUTS)})
        result["pooled_geometry"] = dict(geometry, random_gate_p=1.0)
        result["test"]["orb"]["geometry"] = geometry
        tex = base.tex_macros(result)
        self.assertIn(r"\newcommand{\baseCaptured}", tex)
        self.assertIn(r"\newcommand{\baseTestExactGeoHarm}", tex)
        self.assertTrue(all(line.startswith(("%", r"\newcommand{\base")) for line in tex.splitlines()))


class Geometry(unittest.TestCase):
    def test_counts_against_p1_events(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        records = [base.unit_record(decision(h, f"{i:02}")) for i, h in enumerate([0, 150, 0])]
        events = [dict(unit="kitti-00", harmful=True), dict(unit="kitti-01", harmful=True),
                  dict(unit="kitti-02", harmful=None)]
        with TemporaryDirectory() as tmp:
            Path(tmp, "analysis.json").write_text(json.dumps(dict(p1={"eta x1.0": dict(events=events)})))
            g = base.geometry(records, tmp)
        self.assertEqual((g["reference"], g["harmful"], g["harmless"]), (3, 2, 0))
        self.assertEqual(g["exact"]["authorized_harmful"], 1)  # kitti-00 authorized, kitti-01 declined
        self.assertEqual(g["authorize_all"]["authorized_harmful"], 2)
        self.assertEqual(g["conservative"]["authorized_harmful"], 0)


if __name__ == "__main__":
    unittest.main()

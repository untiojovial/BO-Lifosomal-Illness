"""Exploratory diagnostics recomputed from stored panels (experiments.phase4_diagnostics)."""

import unittest

import numpy as np

from experiments import phase3, phase4_diagnostics as diag
from tests.test_phase4_baselines import decision


def record(points, first=300):
    """A replay record whose poses translate along ``points`` (None = lost frame)."""
    poses = [None if p is None else [1, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, 1, p[2]] for p in points]
    return dict(first=first, poses_wc=poses)


class AtomParts(unittest.TestCase):
    def test_reproduces_the_study_loss_and_flags_the_cap(self):
        rng = np.random.default_rng(3)
        path = np.cumsum(rng.normal(0, 0.1, (40, 3)), axis=0)
        nominal = record(path.tolist())
        for scale, capped in [(0.001, False), (0.2, True)]:
            noisy = path + rng.normal(0, scale, path.shape)
            lost = [None if i % 7 == 0 else p for i, p in enumerate(noisy.tolist())]
            disturbed = record(lost)
            loss, cap = diag.atom_parts(nominal, disturbed, 0.05)
            self.assertEqual(loss, phase3.proxy(nominal, disturbed, 0.05))
            self.assertEqual(cap, capped)
        self.assertEqual(diag.atom_parts(nominal, record([None] * 40), 0.05), (1000, True))
        self.assertEqual(diag.atom_parts(nominal, dict(failed=True), 0.05), (1000, True))


class Designs(unittest.TestCase):
    def test_actual_design_reproduces_the_stored_rules(self):
        for harm in (0, 150):
            d = decision(harm, "00")
            d["coincidence"] = False
            out = diag.design(d, diag.K - 1)
            savings = diag.rule_savings(d)
            self.assertAlmostEqual(out["cuts"], savings["cuts"], places=12)
            self.assertAlmostEqual(out["random"], savings["random"], places=12)
            # More pending replays can only raise the ceiling.
            ceilings = [diag.design(d, m)["ceiling"] for m in range(diag.K)]
            self.assertEqual(ceilings, sorted(ceilings, reverse=True))

    def test_hindsight_in_seconds_bounds_the_cut_rule(self):
        for harm in (0, 150):
            d = decision(harm, "00")
            self.assertGreaterEqual(diag.hindsight_seconds(d) + 1e-12, d["panel"]["saving"])


class Spearman(unittest.TestCase):
    def test_interval_contains_estimate_and_skips_missing(self):
        pairs = [(i, i + (i % 3)) for i in range(12)] + [(None, 1.0), (2.0, None)]
        s = diag.spearman(pairs)
        self.assertEqual(s["units"], 12)
        self.assertLessEqual(s["ci95"][0], s["rho"])
        self.assertLessEqual(s["rho"], s["ci95"][1])
        self.assertIsNone(diag.spearman([(1, 2), (2, 3)]))


if __name__ == "__main__":
    unittest.main()

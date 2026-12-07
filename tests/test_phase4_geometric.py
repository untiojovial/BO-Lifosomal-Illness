"""Geometric-loss reanalysis of the sealed panels (experiments.phase4_geometric)."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from experiments import phase3_study as study, phase4_geometric as geo
from tests.test_phase3 import FakeRunner


def record(positions, first=0):
    rows = []
    for p in positions:
        rows.append(None if p is None else [1, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, 1, p[2]])
    return dict(first=first, poses_wc=rows)


class Loss(unittest.TestCase):
    def test_margin_is_worth_eta_below_the_cap(self):
        for eta in (0.2, 0.01, 0.005):
            d = geo.scale(eta)
            for ate in (0.0, eta, 10 * eta):
                gap = geo.geometric_loss(ate + eta, 0.9, d) - geo.geometric_loss(ate, 0.9, d)
                self.assertAlmostEqual(gap, 1000 * geo.MARGIN, delta=1)
        self.assertEqual(geo.geometric_loss(None, 1.0, 1.0), 1000)
        self.assertEqual(geo.geometric_loss(5.0, 1.0, 1.0), 700)  # capped ATE term, full coverage

    def test_atom_error_against_a_kitti_reference(self):
        truth = [(float(i), 0.5 * i, 0.0) for i in range(10)]
        with TemporaryDirectory() as tmp:
            ref = Path(tmp, "00.txt")
            ref.write_text("\n".join(" ".join(map(str, [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z])) for x, y, z in truth))
            ate, q = geo.atom_error(record(truth), "kitti", ref)
            self.assertAlmostEqual(ate, 0.0, places=9)
            self.assertEqual(q, 1.0)
            # A rigid motion of the whole estimate is aligned away; lost frames lower coverage.
            moved = [(x + 3, y - 1, z + 2) for x, y, z in truth[:8]] + [None, None]
            ate, q = geo.atom_error(record(moved), "kitti", ref)
            self.assertAlmostEqual(ate, 0.0, places=9)
            self.assertEqual(q, 0.8)
            self.assertIsNone(geo.atom_error(record(truth[:5] + [None] * 5), "kitti", ref)[0])
            self.assertEqual(geo.atom_error(dict(failed=True), "kitti", ref), (None, 0.0))


class Panel(unittest.TestCase):
    def test_sealed_atoms_reproduce_the_audit(self):
        for harm in (0, 150):
            panel = study.audit(FakeRunner(harm), (3, 1))
            out = geo.audit_panel(panel, panel["atoms"])
            self.assertEqual(out["accept"], panel["accept"])
            self.assertAlmostEqual(out["cuts_saving"], panel["saving"], places=12)
            full = panel["full"]["seconds"]
            random = (full - panel["rules"]["random"]["seconds"]) / full
            self.assertAlmostEqual(out["random_saving"], random, places=12)

    def test_other_atoms_change_the_decision(self):
        panel = study.audit(FakeRunner(0), (3, 1))
        worse = [[a + (200 if r < study.N else 0) for a in row] for r, row in enumerate(panel["atoms"])]
        self.assertTrue(panel["accept"])
        self.assertFalse(geo.audit_panel(panel, worse)["accept"])
        self.assertGreater(np.mean([row[0] for row in worse[: study.N]]), np.mean([row[0] for row in worse[study.N:]]))


if __name__ == "__main__":
    unittest.main()

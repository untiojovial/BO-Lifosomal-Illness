"""Exploratory follow-ups to the external review (experiments.phase4_followup)."""

from itertools import product
from random import Random
import unittest

from experiments import phase3_study as study, phase4_followup as fu
from tests.test_phase3 import FakeRunner


def capped_panel(rng, share):
    return [[rng.random() < share for _ in range(study.K)] for _ in range(2 * study.N)]


class Guard(unittest.TestCase):
    def test_online_guard_matches_the_full_panel(self):
        panel = study.audit(FakeRunner(0), (3, 1))
        rng = Random(7)
        rows = range(2 * study.N)
        for share, trial in product((0.1, 0.3, 0.45, 0.5, 0.6, 0.9), range(40)):
            capped = capped_panel(rng, share)
            bought = rng.sample(list(rows), rng.randrange(2 * study.N + 1))
            fires, extra = fu.guard(panel, capped, bought)
            self.assertEqual(fires, fu.offline_guard(capped))
            self.assertFalse(set(extra) & set(bought))
            self.assertEqual(len(set(extra)), len(extra))

    def test_no_extra_atom_when_the_visible_atoms_decide(self):
        panel = study.audit(FakeRunner(0), (3, 1))
        none = [[False] * study.K for _ in range(2 * study.N)]
        self.assertEqual(fu.guard(panel, none, []), (False, []))  # 8 pending atoms cannot reach 12
        full = [[True] * study.K for _ in range(2 * study.N)]
        self.assertEqual(fu.guard(panel, full, []), (True, []))  # 16 visible capped atoms already fire
        # 11 visible capped atoms in the first arm: one more pending capped atom fires the guard.
        edge = [[r < study.N and k < study.K - 1 for k in range(study.K)] for r in range(2 * study.N)]
        for r in range(5):
            edge[r][0] = False
        self.assertEqual(sum(map(sum, edge)), 11)
        edge[5][study.K - 1] = True
        fires, extra = fu.guard(panel, edge, [])
        self.assertTrue(fires)
        self.assertIn(5, extra)


class Schedule(unittest.TestCase):
    def test_makespan(self):
        self.assertEqual(fu.makespan([3, 3, 2, 2, 2], 2), 7)
        self.assertEqual(fu.makespan([5, 1, 1], 4), 5)
        self.assertEqual(fu.makespan([1, 2, 3], 1), 6)

    def test_one_worker_is_the_registered_saving(self):
        for harm in (0, 150):
            panel = study.audit(FakeRunner(harm), (3, 1))
            bought = panel["rules"]["cuts"]["bought"]
            self.assertAlmostEqual(fu.latency(panel, bought)["1"], panel["saving"], places=12)
            self.assertAlmostEqual(fu.saving(panel, bought), panel["saving"], places=12)


class Audit(unittest.TestCase):
    def test_cut_audit_reproduces_the_sealed_panel(self):
        for harm in (0, 150):
            panel = study.audit(FakeRunner(harm), (3, 1))
            accept, bought, _, _ = fu.cut_audit(panel, panel["atoms"])
            self.assertEqual(accept, panel["accept"])
            self.assertEqual(bought, panel["rules"]["cuts"]["bought"])

    def test_random_mean_is_a_mean_over_permutations(self):
        panel = study.audit(FakeRunner(0), (3, 1))
        _, _, bounds, totals = fu.cut_audit(panel, panel["atoms"])
        mean = fu.random_saving(panel, bounds, totals)
        mandatory, full = fu.costs(panel)
        self.assertGreaterEqual(mean, 0.0)
        self.assertLessEqual(mean, (full - mandatory) / full)


if __name__ == "__main__":
    unittest.main()

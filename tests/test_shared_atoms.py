"""Small-panel oracles for the shared-atom sweep and rational cut certificates."""
from fractions import Fraction
from itertools import permutations, product
from math import inf
from random import Random
import unittest

from prism.shared import cut_bounds, mixed_cut_bound


def independent_harm(point, eps):
    return max(sum(u-eps > v for (u, _), v in zip(point, order))
               for order in permutations([v for _, v in point]))


class TestSharedAtoms(unittest.TestCase):
    def test_sweep_against_permutations_and_all_cuts(self):
        rng = Random(5012)
        for _ in range(400):
            n, eps = rng.randrange(1, 5), rng.randrange(3)
            rows = [tuple((rng.randrange(-2, 4), rng.randrange(-2, 4))
                          for _ in range(rng.choice((1, 2)))) for _ in range(n)]
            cuts = {-inf} | {t for row in rows for u, v in row for t in (u-eps, v)}
            costs = [independent_harm(point, eps) for point in product(*rows)]
            common = min(sum(max(int(u-eps > t) + int(v < t) for u, v in row)
                             for row in rows) for t in cuts)
            self.assertEqual(cut_bounds(rows, eps), (min(costs), common))
            self.assertLessEqual(max(costs), common)
            mix = [(rng.randrange(-3, 5), rng.randrange(1, 5)) for _ in range(3)]
            self.assertLessEqual(max(costs), mixed_cut_bound(rows, mix, eps))

    def test_ties_and_shared_threshold(self):
        self.assertEqual(cut_bounds([], 0), (0, 0))
        self.assertEqual(cut_bounds([((1, 0), (1, 0))], 1), (0, 0))
        rows = [((20, 20), (80, 80))] * 3
        self.assertEqual(cut_bounds(rows, 15), (0, 3))
        self.assertEqual(mixed_cut_bound(rows, [(20, 1), (65, 1)], 15), Fraction(3, 2))

    def test_both_inequalities_strict(self):
        rows = [((20, 20), (80, 80))] * 4 + [((49, 49), (51, 51))]
        self.assertEqual(max(independent_harm(p, 15) for p in product(*rows)), 3)
        self.assertEqual(cut_bounds(rows, 15)[1], 4)
        self.assertEqual(mixed_cut_bound(rows, [(20, 1), (65, 1)], 15), 3)
        adverse = [(max(u for u, _ in row), min(v for _, v in row)) for row in rows]
        self.assertEqual(independent_harm(adverse, 15), 5)

    def test_reject_invalid_support_or_mixture(self):
        for row in ((), ((0, 0),) * 3):
            with self.assertRaises(ValueError):
                cut_bounds([row])
            with self.assertRaises(ValueError):
                mixed_cut_bound([row], [(0, 1)])
        for weights in ([], [(1, 0)], [(1, -2)], [(1, 0.5)]):
            with self.assertRaises(ValueError):
                mixed_cut_bound([((0, 0),)], weights)

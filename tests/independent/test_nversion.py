"""Cross-check four public routines against an independently written box oracle."""
from fractions import Fraction
from itertools import permutations
import random
import unittest

from prism import gamma_certificate_cost, max_harm, sweep_cost
from prism.certificate import refutation_cost
from .finite_panel import matched_count, verification_costs


class IndependentPanels(unittest.TestCase):
    def test_2500_seeded_panels(self):
        rng = random.Random(20261201)
        for k in range(2500):
            n = k % 5 + 1
            bounds = [tuple(sorted(rng.choices(range(-2, 4), k=2))) for _ in range(2 * n)]
            x = [rng.randint(lo, hi) for lo, hi in bounds]
            prices = rng.choices((0, 0, 1, 2, 4, 9), k=2 * n)
            margin, h = rng.randrange(3), rng.randrange(n + 1)
            g = Fraction(rng.randrange(9), 8)
            limit = Fraction(rng.randrange(4 * n + 1), 4)
            damage = matched_count(x[:n], x[n:], margin)
            case = (k, bounds, x, prices, margin, h, g, limit)
            direct = max(sum(a - margin > b for a, b in zip(x[:n], perm))
                         for perm in permutations(x[n:]))
            self.assertEqual(damage, direct, case)
            self.assertEqual(max_harm(x[:n], x[n:], margin), damage, case)
            expected = verification_costs(bounds, x, prices, margin, h, g, limit)
            actual = (sweep_cost(bounds, x, margin, h, prices),
                      refutation_cost(bounds, x, margin, h, prices),
                      gamma_certificate_cost(bounds, x, margin, g, limit, prices))
            self.assertEqual(actual, expected, case)

"""Proposition 10f: one rule with 2(h+1)C* when authorizing and 2nR* when refuting."""

from fractions import Fraction
from itertools import combinations
from math import inf
from random import Random
import unittest

from prism import run_policy, sweep_cost
from prism import bruteforce as brute
from prism.certificate import cheapest_witness, favourable, refutation_cost, unfavourable


def brute_witness(bounds, eps, h, prices, limit=None):
    """Cheapest pending set that forces rejection at its adverse endpoints."""
    n = len(bounds) // 2
    fav, adv = favourable(bounds), unfavourable(bounds)
    pending = [i for i, (lo, hi) in enumerate(bounds) if lo != hi]
    best = inf
    for size in range(len(pending) + 1 if limit is None else min(limit, len(pending)) + 1):
        for group in combinations(pending, size):
            point = [adv[i] if i in group else fav[i] for i in range(2 * n)]
            if brute.max_harm_perm(point[:n], point[n:], eps) > h:
                best = min(best, sum(prices[i] for i in group))
    return best


def panel(rng, n):
    bounds = [tuple(sorted((rng.randint(-2, 4), rng.randint(-2, 4)))) for _ in range(2 * n)]
    values = [rng.randint(lo, hi) for lo, hi in bounds]
    prices = rng.choices((0, 1, 2, 7, 61), k=2 * n)
    return bounds, values, prices


class TestWitness(unittest.TestCase):
    def test_fractional_prices_with_zero_cost_alternating_cycle(self):
        bounds = [(0, 2), (0, 3), (1, 3), (0, 0), (1, 3), (0, 2)]
        prices = [0.2, 1.0, 1.0, 0.3, 1.7, 0.1]
        exact_prices = list(map(Fraction, prices))
        optimum = brute_witness(bounds, 0, 2, exact_prices)
        cost, vertices = cheapest_witness(bounds, 0, 2, prices)
        self.assertEqual(sum(exact_prices[v] for v in vertices), optimum)
        self.assertEqual(cost, sum(prices[v] for v in vertices))
        values = unfavourable(bounds)
        self.assertEqual(refutation_cost(bounds, values, 0, 2, prices), cost)
        out = run_policy(bounds, values.__getitem__, h=2, prices=prices, rule="balance")
        self.assertEqual(out["reason"], "impossible")

    def test_matching_witness_against_enumeration(self):
        rng = Random(1204)
        found = 0
        for _ in range(400):
            n = rng.randint(1, 3)
            bounds, _, prices = panel(rng, n)
            eps, h = rng.randint(0, 2), rng.randrange(n)
            w = cheapest_witness(bounds, eps, h, prices)
            limited = brute_witness(bounds, eps, h, prices, limit=2 * (h + 1))
            self.assertEqual(inf if w is None else w[0], limited)
            # The size limit costs nothing: some cheapest witness is that small.
            self.assertEqual(limited, brute_witness(bounds, eps, h, prices))
            if w is not None:
                found += 1
                self.assertLessEqual(len(w[1]), 2 * (h + 1))
                self.assertEqual(sum(prices[i] for i in w[1]), w[0])
                self.assertTrue(all(bounds[i][0] != bounds[i][1] for i in w[1]))
        self.assertGreater(found, 150)


class TestBalanceRule(unittest.TestCase):
    def test_budget_checked_before_revealing_the_selected_vertex(self):
        bounds = [(0, 2), (2, 3), (0, 3), (0, 2)]
        values, prices = [0, 2, 1, 2], [4, 2, 2, 2]
        queried = []

        def reveal(i):
            queried.append(i)
            return values[i]

        limited = run_policy(bounds, reveal, h=1, prices=prices, budget=6, rule="balance")
        self.assertEqual((limited["accept"], limited["reason"], limited["spent"]),
                         (False, "budget", 4))
        self.assertEqual(queried, [2, 3])
        self.assertEqual([step["vertex"] for step in limited["trace"]], queried)
        fits = run_policy(bounds, values.__getitem__, h=1, prices=prices, budget=8, rule="balance")
        self.assertEqual((fits["accept"], fits["spent"]), (True, 8))

    def test_both_bounds_against_oracles(self):
        rng = Random(20261204)
        sides = {"accept": 0, "reject": 0}
        for _ in range(900):
            n = rng.randint(1, 3)
            bounds, values, prices = panel(rng, n)
            eps, h = rng.randint(0, 2), rng.randrange(n)
            out = run_policy(bounds, values.__getitem__, eps, h, prices, rule="balance")
            c_star = sweep_cost(bounds, values, eps, h, prices)
            if c_star < inf:
                self.assertTrue(out["accept"])
                self.assertLessEqual(out["spent"], 2 * (h + 1) * c_star)
                sides["accept"] += 1
            else:
                r_star = refutation_cost(bounds, values, eps, h, prices)
                self.assertEqual(out["reason"], "impossible")
                self.assertLessEqual(out["spent"], 2 * n * r_star)
                sides["reject"] += 1
        self.assertGreater(min(sides.values()), 200)

    def test_uses_of_price(self):
        from experiments.bilateral import audit

        # Revealing the cheapest vertex of the witness forgets the half-paid
        # local row and breaks the authorize bound 2(h+1)C* = 2.
        bounds, values = [(0, 1), (0, 1), (0, 1), (1, 1)], [0, 1, 1, 1]
        self.assertEqual(sweep_cost(bounds, values, 0, 0), 1)
        self.assertEqual(audit(bounds, values, 0, 0, [1] * 4, "cheapest_in_witness"), (True, 3))
        self.assertEqual(audit(bounds, values, 0, 0, [1] * 4, "balance"), (True, 2))
        # Choosing the witness by residual balance keeps both bounds.
        rng = Random(77)
        for _ in range(400):
            n = rng.randint(1, 3)
            bounds, values, prices = panel(rng, n)
            eps, h = rng.randint(0, 2), rng.randrange(n)
            accept, spent = audit(bounds, values, eps, h, prices, "residual_witness")
            c_star = sweep_cost(bounds, values, eps, h, prices)
            self.assertEqual(accept, c_star < inf)
            bound = (2 * (h + 1) * c_star if accept
                     else 2 * n * refutation_cost(bounds, values, eps, h, prices))
            self.assertLessEqual(spent, bound)

    def test_sealed_pilot_panels(self):
        # Typical-case price of the worst-case guarantee: 5 optional replays vs 3.
        import json
        from pathlib import Path
        from pilot.common import EPS, H

        root = Path(__file__).resolve().parents[1]
        for seq in ("01", "08"):
            decisions = json.loads((root / f"results/decisions-{seq}.json").read_text())
            panels = json.loads((root / f"results/panels-{seq}.json").read_text())["panels"]
            for name, d in decisions.items():
                if d["status"] == "coincidence":
                    continue
                bounds = [(sum(v), sum(v) + 1000) for v in d["initial"]]
                totals = panels[name]["totals"]
                spent = {r: run_policy(bounds, totals.__getitem__, EPS, H, rule=r)["spent"]
                         for r in ("cuts", "balance")}
                self.assertEqual(spent, {"cuts": 3, "balance": 5})

    def test_proposition_10e_example(self):
        bounds, values = [(1, 2), (0, 1)], [1, 0]
        for M in (2, 10, 1000):
            out = run_policy(bounds, values.__getitem__, 0, 0, [M, 1], rule="balance")
            self.assertEqual((out["reason"], out["spent"]), ("impossible", 1))

    def test_adversaries_of_both_lower_bounds(self):
        for n in range(1, 6):
            for h in range(n):
                useful = h + 1
                bounds = ([(0, 1)] * useful + [(0, 0)] * (n - useful)
                          + [(0, 1)] * useful + [(1, 1)] * (n - useful))
                asked = []

                def positive_or(i):
                    asked.append(i)
                    last = len(asked) == 2 * useful
                    return (0 if i < n else 1) if last else (1 if i < n else 0)

                out = run_policy(bounds, positive_or, 0, h, rule="balance")
                self.assertTrue(out["accept"])
                self.assertEqual(out["spent"], 2 * (h + 1))  # Theorem 9: tight

                bounds = [(4, 4)] * h + [(1, 3)] * (n - h) + [(0, 2)] * n
                values = [4] * h + [1] * (n - h) + [2] * n
                asked = []

                def negative_or(i):
                    asked.append(i)
                    if len(asked) == 2 * n - h:
                        values[i] = 3 if i < n else 0
                    return values[i]

                out = run_policy(bounds, negative_or, 0, h, rule="balance")
                self.assertEqual((out["reason"], out["spent"]), ("impossible", 2 * n - h))


if __name__ == "__main__":
    unittest.main()


class TestVariants(unittest.TestCase):
    """Paper, Proposition balance-variants: the balance is essential, the residual witness is safe."""

    def test_cheapest_vertex_of_the_witness_breaks_the_authorize_bound(self):
        from experiments.bilateral import audit

        bounds, values, prices = [(0, 1), (0, 1), (0, 1), (1, 1)], [0, 1, 1, 1], [4, 5, 6, 0]
        c_star = sweep_cost(bounds, values, 0, 0, prices)
        self.assertEqual(c_star, 6)
        self.assertEqual(audit(bounds, values, 0, 0, prices, "cheapest_in_witness"), (True, 15))
        self.assertGreater(15, 2 * (0 + 1) * c_star)
        self.assertEqual(audit(bounds, values, 0, 0, prices, "balance"), (True, 10))
        self.assertEqual(audit(bounds, values, 0, 0, prices, "residual_witness"), (True, 10))

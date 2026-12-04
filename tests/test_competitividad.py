"""Regression tests for the competitive guarantees in section 9 of the theory."""

import unittest
from itertools import product
from math import inf
from random import Random

from prism import certificate, favourable, run_policy
from prism import bruteforce as brute


class TestCompetitiveGuarantees(unittest.TestCase):
    def test_h_zero_prices_ties_and_mandatory_neighbours(self):
        bounds = [(0, 3), (0, 2), (1, 3), (0, 2)]
        for prices in ((1, 1, 1, 1), (29, 1, 29, 0), (0, 1, 0, 127)):
            for values in product(*(range(lo, hi + 1) for lo, hi in bounds)):
                eps = 1
                if max(values[:2]) - eps > min(values[2:]):
                    continue
                optimum = brute.certificate_cost(bounds, values, eps, 0, prices)
                out = run_policy(bounds, values.__getitem__, eps, 0, prices)
                self.assertTrue(out["accept"])
                self.assertLessEqual(out["spent"], 2 * optimum)

                state = list(bounds)
                charged = set()
                for step in out["trace"]:
                    v = step["vertex"]
                    before, selected, _ = certificate(state, favourable(state), eps, 0, prices)
                    point = [hi if i < 2 else lo for i, (lo, hi) in enumerate(state)]
                    fav = favourable(state)
                    for i in selected:
                        point[i] = fav[i]
                    self.assertLessEqual(max(point[:2]) - eps, min(point[2:]))
                    point[v] = values[v]
                    if v < 2:
                        neighbours = {j for j in (2, 3) if point[v] - eps > point[j]}
                    else:
                        neighbours = {i for i in (0, 1) if point[i] - eps > point[v]}
                    self.assertTrue(neighbours.isdisjoint(selected))
                    self.assertTrue(charged.isdisjoint(neighbours))
                    charged.update(neighbours)
                    state[v] = (values[v], values[v])
                    after, next_set, _ = certificate(state, favourable(state), eps, 0, prices)
                    self.assertTrue(neighbours.issubset(next_set))
                    self.assertLessEqual(after, before - prices[v] + sum(prices[u] for u in neighbours))
                self.assertLessEqual(sum(prices[u] for u in charged), optimum)

    def test_purchases_within_optimal_cut_can_exceed_oracle(self):
        bounds = [(0, 1), (0, 1), (0, 0), (0, 0)]
        values = [1, 0, 0, 0]
        self.assertEqual(certificate(bounds, values, 0, 1), (1, (1,), 0))
        out = run_policy(bounds, values.__getitem__, h=1)
        self.assertEqual([s["vertex"] for s in out["trace"]], [0, 1])
        self.assertEqual(out["spent"], 2)

    def test_rounds_commit_to_all_chosen_vertices_and_respect_budget(self):
        bounds = [(0, 2), (0, 1), (0, 3), (0, 1)]
        values = [1, 0, 2, 1]
        cuts = run_policy(bounds, values.__getitem__)
        rounds = run_policy(bounds, values.__getitem__, rule="rounds")
        self.assertEqual([s["vertex"] for s in cuts["trace"]], [0, 2, 3])
        self.assertEqual([s["vertex"] for s in rounds["trace"]], [0, 1, 2, 3])
        self.assertTrue(cuts["accept"] and rounds["accept"])
        limited = run_policy(bounds, values.__getitem__, budget=3, rule="rounds")
        self.assertEqual((limited["reason"], limited["spent"]), ("budget", 2))

    def test_rounds_on_positive_or_and_cuts_on_negative_or(self):
        for n in range(1, 7):
            for h in range(n):
                useful = h + 1
                bounds = (
                    [(0, 1)] * useful + [(0, 0)] * (n - useful)
                    + [(0, 1)] * useful + [(1, 1)] * (n - useful)
                )
                queries = []

                def positive_or(i):
                    queries.append(i)
                    last = len(queries) == 2 * useful
                    return (0 if i < n else 1) if last else (1 if i < n else 0)

                positive = run_policy(bounds, positive_or, h=h, rule="rounds")
                self.assertTrue(positive["accept"])
                self.assertEqual(positive["spent"], 2 * useful)
                queries.clear()
                sequential = run_policy(bounds, positive_or, h=h)
                self.assertEqual(sequential, positive)

                bounds = [(4, 4)] * h + [(1, 3)] * (n - h) + [(0, 2)] * n
                values = [4] * h + [1] * (n - h) + [2] * n
                queries.clear()

                def negative_or(i):
                    queries.append(i)
                    if len(queries) == 2 * n - h:
                        values[i] = 3 if i < n else 0
                    return values[i]

                negative = run_policy(bounds, negative_or, h=h)
                self.assertEqual((negative["reason"], negative["spent"]), ("impossible", 2 * n - h))
                self.assertEqual(brute.refutation_cost(bounds, values, 0, h), 1)

    def test_rounds_is_not_competitive_when_refuting(self):
        # Proposition 10e: the optimistic certificate needs both vertices, but the
        # cheap local row alone refutes. Rounds pays M + 1, cuts pays R* = 1.
        from prism.certificate import refutation_cost

        bounds, values = [(1, 2), (0, 1)], [1, 0]
        for M in (1, 10, 1000):
            prices = [M, 1]
            self.assertEqual(refutation_cost(bounds, values, 0, 0, prices), 1)
            self.assertEqual(set(certificate(bounds, favourable(bounds), 0, 0, prices)[1]), {0, 1})
            rounds = run_policy(bounds, values.__getitem__, 0, 0, prices, rule="rounds")
            cuts = run_policy(bounds, values.__getitem__, 0, 0, prices)
            self.assertEqual((rounds["reason"], rounds["spent"]), ("impossible", M + 1))
            # With M = 1 the tie by index sends cuts to the row first as well.
            self.assertEqual((cuts["reason"], cuts["spent"]), ("impossible", 1 if M > 1 else 2))

    def test_weighted_rounds_and_refutation_against_oracles(self):
        rng = Random(606)
        for _ in range(150):
            n = rng.randint(1, 3)
            bounds = [tuple(sorted(rng.choices(range(5), k=2))) for _ in range(2 * n)]
            values = [rng.randint(lo, hi) for lo, hi in bounds]
            prices = rng.choices((0, 1, 3, 31, 1021), k=2 * n)
            eps = rng.randrange(2)
            for h in range(n):
                optimum = brute.certificate_cost(bounds, values, eps, h, prices)
                rounded = run_policy(bounds, values.__getitem__, eps, h, prices, rule="rounds")
                self.assertEqual(rounded["accept"], optimum < inf)
                cuts = run_policy(bounds, values.__getitem__, eps, h, prices)
                if optimum < inf:
                    self.assertLessEqual(rounded["spent"], 2 * (h + 1) * optimum)
                    self.assertLessEqual(cuts["spent"], (n + h + 1) * optimum)
                    if all(p == 0 or 2 * p > optimum for p in prices):
                        self.assertLessEqual(cuts["spent"], 2 * (h + 1) * optimum)
                else:
                    refutation = brute.refutation_cost(bounds, values, eps, h, prices)
                    self.assertEqual(cuts["reason"], "impossible")
                    self.assertLessEqual(cuts["spent"], 2 * n * refutation)


if __name__ == "__main__":
    unittest.main()

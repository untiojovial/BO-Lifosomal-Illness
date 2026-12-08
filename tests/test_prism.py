"""Exhaustive checks of the PRISM core against brute-force enumeration."""

from fractions import Fraction
from itertools import combinations, product
from math import floor, inf
from pathlib import Path
from random import Random
import json
import unittest

from prism import (
    breaking_gamma,
    certificate,
    diagonal_harm,
    favourable,
    gamma_certificate_cost,
    max_harm,
    max_harm_order,
    mixture_harm,
    refutation,
    run_policy,
    stratified_cost,
    sweep_cost,
)
from prism import bruteforce as brute

ROOT = Path(__file__).resolve().parents[1]


def random_panel(rng, n, top=4, price_top=4, points=True, lift=None):
    """Random panel; ``lift`` shifts transferred rows up so harm is plausible."""
    lift = rng.randint(0, top // 2) if lift is None else lift
    bounds, values = [], []
    for v in range(2 * n):
        lo, hi = sorted((rng.randint(0, top), rng.randint(0, top)))
        if points and rng.random() < 0.15:
            hi = lo
        if v < n:
            lo, hi = lo + lift, hi + lift
        bounds.append((lo, hi))
        values.append(rng.randint(lo, hi))
    prices = [rng.randint(1, price_top) for _ in range(2 * n)]
    return bounds, values, prices


def paired_panel(rng, n):
    """Rows of both arms close to a shared base: small diagonal harm, larger free harm."""
    rows, cols = [], []
    for _ in range(n):
        base = rng.randint(0, 8)
        a, b = base + rng.randint(-1, 1), base + rng.randint(-1, 1)
        rows.append((a - rng.randint(0, 2), a + rng.randint(0, 2), a))
        cols.append((b - rng.randint(0, 2), b + rng.randint(0, 2), b))
    bounds = [(lo, hi) for lo, hi, _ in rows + cols]
    values = [x for *_, x in rows + cols]
    return bounds, values, [rng.randint(1, 3) for _ in range(2 * n)]


class TestHarm(unittest.TestCase):
    def test_three_formulas_agree_exhaustively(self):
        for a in product(range(3), repeat=3):
            for b in product(range(3), repeat=3):
                for eps in (0, 1):
                    expected = brute.max_harm_perm(a, b, eps)
                    self.assertEqual(max_harm(a, b, eps), expected)
                    self.assertEqual(max_harm_order(a, b, eps), expected)

    def test_random_rationals(self):
        rng = Random(11)
        for _ in range(300):
            n = rng.randint(1, 5)
            a = [Fraction(rng.randint(0, 12), rng.randint(1, 3)) for _ in range(n)]
            b = [Fraction(rng.randint(0, 12), rng.randint(1, 3)) for _ in range(n)]
            eps = Fraction(rng.randint(0, 3), 2)
            expected = brute.max_harm_perm(a, b, eps)
            self.assertEqual(max_harm(a, b, eps), expected)
            self.assertEqual(max_harm_order(a, b, eps), expected)
            self.assertLessEqual(diagonal_harm(a, b, eps), expected)

    def test_mixture_and_breaking_point(self):
        rng = Random(5)
        for _ in range(300):
            n = rng.randint(1, 5)
            a = [rng.randint(0, 6) for _ in range(n)]
            b = [rng.randint(0, 6) for _ in range(n)]
            budget = rng.randint(0, n)
            g = breaking_gamma(a, b, 0, budget)
            d, nu = diagonal_harm(a, b), max_harm(a, b)
            if g is None:
                self.assertGreater(d, budget)
                continue
            self.assertLessEqual(mixture_harm(a, b, 0, g), budget)
            if g < 1:
                self.assertGreater(mixture_harm(a, b, 0, min(1, g + Fraction(1, 1000))), budget)
            self.assertLessEqual(d, nu)


class TestCertificate(unittest.TestCase):
    def test_direct_sweep_and_enumeration_agree(self):
        rng = Random(2026)
        kinds, positive = set(), 0
        for trial in range(600):
            n = rng.randint(1, 3)
            bounds, values, prices = random_panel(rng, n)
            prices = prices if trial % 2 else None
            eps, h = rng.randint(0, 2), rng.randint(0, n)
            for dest in (values, favourable(bounds)):
                expected = brute.certificate_cost(bounds, dest, eps, h, prices)
                direct = certificate(bounds, dest, eps, h, prices)
                self.assertEqual(inf if direct is None else direct[0], expected)
                self.assertEqual(sweep_cost(bounds, dest, eps, h, prices), expected)
                kinds.add("inf" if expected == inf else "zero" if expected == 0 else "pos")
                positive += 0 < expected < inf
            low = sweep_cost(bounds, favourable(bounds), eps, h, prices)
            self.assertLessEqual(low, sweep_cost(bounds, values, eps, h, prices))
        self.assertEqual(kinds, {"inf", "zero", "pos"})
        self.assertGreater(positive, 200)

    def test_sweep_on_larger_panels(self):
        rng = Random(9)
        for _ in range(200):
            n = rng.randint(4, 12)
            bounds, values, prices = random_panel(rng, n, top=30, price_top=6)
            eps, h = rng.randint(0, 5), rng.randint(0, n)
            w = certificate(bounds, values, eps, h, prices)
            self.assertEqual(inf if w is None else w[0], sweep_cost(bounds, values, eps, h, prices))

    def test_stratified_dynamic_programme(self):
        rng = Random(77)
        for _ in range(120):
            strata = []
            for _ in range(2):
                bounds, values, prices = random_panel(rng, rng.randint(1, 2), top=3, price_top=3)
                strata.append((bounds, values, rng.randint(0, 1), prices))
            total_h = rng.randint(0, 4)
            self.assertEqual(stratified_cost(strata, total_h), brute.stratified_cost(strata, total_h))

    def test_gamma_certificate(self):
        rng = Random(314)
        gammas = [Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(1)]
        varying = 0
        for _ in range(250):
            n = rng.randint(2, 3)
            bounds, values, prices = paired_panel(rng, n)
            eps = rng.randint(0, 1)
            budget = Fraction(rng.randint(0, n), 2)
            costs = []
            for g in gammas:
                fast = gamma_certificate_cost(bounds, values, eps, g, budget, prices)
                self.assertEqual(fast, brute.gamma_cost(bounds, values, eps, g, budget, prices))
                costs.append(fast)
            self.assertEqual(costs, sorted(costs))  # nondecreasing in gamma
            free = certificate(bounds, values, eps, floor(budget), prices)
            self.assertEqual(costs[-1], inf if free is None else free[0])
            varying += len(set(costs)) > 1
        self.assertGreater(varying, 60)


class TestRefutation(unittest.TestCase):
    def test_matching_formula_against_enumeration(self):
        from prism.certificate import refutation_cost

        rng = Random(99)
        finite = 0
        for trial in range(500):
            n = rng.randint(1, 4)
            bounds, values, prices = random_panel(rng, n, lift=rng.randint(0, 3))
            prices = prices if trial % 2 else None
            eps, h = rng.randint(0, 2), rng.randint(0, n - 1)
            fast = refutation_cost(bounds, values, eps, h, prices)
            self.assertEqual(fast, brute.refutation_cost(bounds, values, eps, h, prices))
            # Exactly one of certification and refutation is reachable.
            self.assertNotEqual(fast < inf, sweep_cost(bounds, values, eps, h, prices) < inf)
            finite += fast < inf
        self.assertGreater(finite, 100)

    def test_refutation_set_refutes_at_its_cost(self):
        from prism import refutation
        from prism.certificate import favourable, refutation_cost

        rng = Random(7)
        found = 0
        for trial in range(400):
            n = rng.randint(1, 4)
            bounds, values, prices = random_panel(rng, n, lift=rng.randint(0, 3))
            prices = prices if trial % 2 else None
            eps, h = rng.randint(0, 2), rng.randint(0, n - 1)
            result = refutation(bounds, values, eps, h, prices)
            cost = refutation_cost(bounds, values, eps, h, prices)
            if result is None:
                self.assertEqual(cost, inf)
                continue
            found += 1
            self.assertEqual(result[0], cost)
            unit = [1] * (2 * n) if prices is None else prices
            self.assertEqual(sum(unit[v] for v in result[1]), cost)
            # Revealed vertices at their values, the rest favourable: more than h harmful pairs.
            point = favourable(bounds)
            for v in result[1]:
                point[v] = values[v]
            self.assertGreater(max_harm(point[:n], point[n:], eps), h)
        self.assertGreater(found, 80)

    def test_refuting_is_not_competitive(self):
        # Proposition 14: with h = 0 and all intervals [0, 1], an adversary makes
        # every rule reveal all 2n vertices while a refutation costs 2.
        from prism.certificate import refutation_cost

        for n in range(1, 7):
            bounds = [(0, 1)] * (2 * n)
            for rule in ("cuts", "cheapest"):
                seen = {"row": 0, "col": 0}

                def reveal(i):
                    side = "row" if i < n else "col"
                    seen[side] += 1
                    last = seen[side] == n
                    return (1 if last else 0) if side == "row" else (0 if last else 1)

                out = run_policy(bounds, reveal, 0, 0, rule=rule)
                self.assertFalse(out["accept"])
                self.assertEqual(out["spent"], 2 * n)
                final = [s["value"] for s in sorted(out["trace"], key=lambda s: s["vertex"])]
                self.assertEqual(refutation_cost(bounds, final, 0, 0), 2)


class TestPolicy(unittest.TestCase):
    def test_decisions_are_valid_and_never_beat_the_oracle(self):
        rng = Random(4)
        for _ in range(400):
            n = rng.randint(1, 3)
            bounds, values, prices = random_panel(rng, n)
            eps, h = rng.randint(0, 2), rng.randint(0, n)
            oracle = sweep_cost(bounds, values, eps, h, prices)
            for rule in ("cuts", "cheapest"):
                out = run_policy(bounds, values.__getitem__, eps, h, prices, rule=rule)
                self.assertEqual(out["accept"], oracle < inf)
                if out["accept"]:
                    self.assertGreaterEqual(out["spent"], oracle)

    def test_batched_cuts_keep_the_full_panel_decision(self):
        rng = Random(11)
        for _ in range(600):
            n = rng.randint(1, 4)
            bounds, values, prices = random_panel(rng, n)
            eps, h = rng.randint(0, 2), rng.randint(0, n)
            full = max_harm(values[:n], values[n:], eps) <= h
            sequential = run_policy(bounds, values.__getitem__, eps, h, prices, rule="cuts")
            for batch in (1, 2, 3, 5):
                out = run_policy(bounds, values.__getitem__, eps, h, prices, rule="cuts", batch=batch)
                self.assertEqual(out["accept"], full)
                rounds = [s["round"] for s in out["trace"]]
                self.assertEqual(rounds, sorted(rounds))
                self.assertTrue(all(rounds.count(r) <= batch for r in set(rounds)))
                if batch == 1:
                    self.assertEqual(out["trace"], sequential["trace"])
                calls = []
                many = run_policy(bounds, None, eps, h, prices, rule="cuts", batch=batch,
                                  reveal_many=lambda vs: calls.append(list(vs)) or [values[v] for v in vs])
                self.assertEqual(many["trace"], out["trace"])
                self.assertEqual(len(calls), len({s["round"] for s in out["trace"]}))
        with self.assertRaises(ValueError):
            run_policy([(0, 1)], lambda i: 0, rule="cuts", batch=0)

    def test_free_vertices_are_revealed_not_assumed(self):
        # The optimistic certificate costs 0 but still needs the free row; its
        # true value makes certification impossible, so the audit must decline.
        bounds, values = [(0, 1), (0, 0)], [1, 0]
        out = run_policy(bounds, values.__getitem__, 0, 0, prices=[0, 1])
        self.assertFalse(out["accept"])
        self.assertEqual(out["reason"], "impossible")
        self.assertEqual([s["vertex"] for s in out["trace"]], [0])

    def test_or_lower_bound_instance(self):
        # Proposition 3: one zero hidden among h+1 unknown transferred rows.
        for h in range(4):
            n = h + 2
            bounds = [(0, 1)] * (h + 1) + [(0, 0)] * (n - h - 1) + [(0, 0)] * n
            values = [1] * h + [0] + [0] * (n - h - 1) + [0] * n
            self.assertEqual(sweep_cost(bounds, values, 0, h), 1)
            out = run_policy(bounds, values.__getitem__, 0, h)
            self.assertTrue(out["accept"])
            self.assertEqual(out["spent"], h + 1)


    def test_two_sided_or_adversary(self):
        # Theorem 9 (lower bound): n = h+1, every interval [0, 1], eps = 0. The
        # adversary answers "useless" (row 1, local 0) until one vertex is left.
        for h in range(5):
            n = h + 1
            bounds = [(0, 1)] * (2 * n)
            for rule in ("cuts", "cheapest"):
                asked = []

                def reveal(i):
                    asked.append(i)
                    last = len(asked) == 2 * n
                    return (0 if i < n else 1) if last else (1 if i < n else 0)

                out = run_policy(bounds, reveal, 0, h, rule=rule)
                self.assertTrue(out["accept"])
                self.assertEqual(out["spent"], 2 * (h + 1))
                final = [s["value"] for s in sorted(out["trace"], key=lambda s: s["vertex"])]
                self.assertEqual(sweep_cost(bounds, final, 0, h), 1)

    def test_cut_rule_can_buy_the_whole_panel_to_refute(self):
        # Proposition cuts-refute-tight (n = 3, h = 1): a single local vertex
        # refutes, yet every optimistic certificate passes through other
        # vertices first, so the cut rule buys all 2n = 6 > 2n - h vertices.
        bounds = [(3, 5), (1, 3), (1, 3), (1, 5), (1, 2), (0, 4)]
        values = [4, 2, 1, 2, 2, 0]
        self.assertEqual(refutation(bounds, values, 0, 1), (1, (5,)))
        out = run_policy(bounds, values.__getitem__, 0, 1, rule="cuts")
        self.assertEqual((out["accept"], out["reason"]), (False, "impossible"))
        self.assertEqual(out["spent"], 6)
        balance = run_policy(bounds, values.__getitem__, 0, 1, rule="balance")
        self.assertEqual(balance["spent"], 1)
        # The same holds for every choice among cheapest optimistic certificates
        # (ties inside a certificate broken by index, as in the rule).
        n, h = 3, 1

        def worst(state):
            hi = [s[1] for s in state[:n]] + [s[0] for s in state[n:]]
            return max_harm(hi[:n], hi[n:], 0)

        def cheapest_certificates(state):
            fav = favourable(state)
            pending = [v for v, (lo, hi) in enumerate(state) if lo != hi]
            for size in range(len(pending) + 1):
                found = [A for A in combinations(pending, size)
                         if worst([(fav[v], fav[v]) if v in A else state[v] for v in range(2 * n)]) <= h]
                if found:
                    return found
            return []

        spent = set()

        def explore(state, paid):
            fav = favourable(state)
            if worst(state) <= h or max_harm(fav[:n], fav[n:], 0) > h:
                spent.add((worst(state) <= h, paid))
                return
            for chosen in cheapest_certificates(state):
                v = min(chosen)
                explore([(values[v], values[v]) if u == v else state[u] for u in range(2 * n)], paid + 1)

        explore(bounds, 0)
        self.assertEqual(spent, {(False, 6)})

    def test_balance_can_reveal_more_than_two_n_minus_h(self):
        # Why Conjecture balance-refute needs more than counting steps: with
        # n = 2, h = 1 the balance rule reveals 2n = 4 > 2n - h vertices, yet it
        # spends R* = 4, within the conjectured ratio 2n - h = 3.
        bounds, values = [(0, 5), (0, 5), (2, 6), (0, 4)], [4, 2, 2, 1]
        self.assertEqual(refutation(bounds, values, 0, 1)[0], 4)
        out = run_policy(bounds, values.__getitem__, 0, 1, rule="balance")
        self.assertFalse(out["accept"])
        self.assertEqual((len(out["trace"]), out["spent"]), (4, 4))

    def test_fixed_order_pays_whole_panel(self):
        # Irrelevant uncertain vertices come first in index order: the cheapest
        # rule buys all 2n of them, the cut-guided rule buys only the witness.
        # (n = 1 is the tie of the h = 0 lower bound, where both rules pay 2.)
        for n in range(2, 7):
            bounds = [(0, 1)] * n + [(2, 3)] * (n - 1) + [(0, 3)]
            values = [1] * n + [2] * (n - 1) + [3]
            self.assertEqual(sweep_cost(bounds, values, 0, 0), 1)
            cheap = run_policy(bounds, values.__getitem__, 0, 0, rule="cheapest")
            guided = run_policy(bounds, values.__getitem__, 0, 0, rule="cuts")
            self.assertEqual((cheap["spent"], guided["spent"]), (2 * n, 1))


class TestPilotEquivalence(unittest.TestCase):
    """The new core reproduces the sealed pilot gate exactly."""

    def test_random_pilot_like_panels(self):
        from pilot.common import EPS, H, N
        from pilot.cuts import run_gate, witness

        rng = Random(1)
        for _ in range(300):
            initial = [rng.randint(0, 400) for _ in range(2 * N)]
            bounds = [(v, v + 1000) for v in initial]
            totals = [v + rng.choice([rng.randint(0, 120), rng.randint(0, 1000)]) for v in initial]
            old = witness(bounds)
            new = certificate(bounds, favourable(bounds), EPS, H)
            self.assertEqual(None if old is None else old[:2], None if new is None else new[:2])
            gate = run_gate(bounds, totals.__getitem__)
            out = run_policy(bounds, totals.__getitem__, EPS, H)
            self.assertEqual(gate["accept"], out["accept"])
            self.assertEqual(
                [s["row"] for s in gate["trace"] if "row" in s], [s["vertex"] for s in out["trace"]]
            )

    def test_sealed_decisions(self):
        from pilot.common import EPS, H, TARGETS

        for seq in TARGETS:
            decisions = json.loads((ROOT / f"results/decisions-{seq}.json").read_text())
            panels = json.loads((ROOT / f"results/panels-{seq}.json").read_text())["panels"]
            for name, d in decisions.items():
                if d["status"] == "coincidence":
                    continue
                bounds = [(sum(v), sum(v) + 1000) for v in d["initial"]]
                totals = panels[name]["totals"]
                out = run_policy(bounds, totals.__getitem__, EPS, H)
                self.assertEqual(out["accept"], d["gate"]["accept"])
                self.assertEqual(out["cut"], d["gate"]["cut"])
                self.assertEqual(
                    [s["vertex"] for s in out["trace"]],
                    [s["row"] for s in d["gate"]["trace"] if "row" in s],
                )


if __name__ == "__main__":
    unittest.main()

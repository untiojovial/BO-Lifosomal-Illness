"""Why the two-sided rule needs both uses of price (Proposition 10f).

The balance rule chooses the witness by *original* price and the vertex to
reveal by *residual balance*. This search swaps one use at a time and reports
the worst ratio found on each side against the bounds 2(h+1)C* (authorize)
and 2nR* (refute):

* ``balance``: the proposed rule;
* ``residual_witness``: witness chosen by residual balances instead;
* ``cheapest_in_witness``: original-price witness, but reveal its cheapest vertex.

    python -m experiments.bilateral --out results/fase1/bilateral-variants.json
"""

import argparse
import json
from math import inf
from pathlib import Path
from random import Random

from prism import certificate, favourable, sweep_cost
from prism.certificate import cheapest_witness, refutation_cost

VARIANTS = ("balance", "residual_witness", "cheapest_in_witness")


def audit(bounds, values, eps, h, prices, variant):
    bounds, residual, spent = list(bounds), list(prices), 0
    while True:
        best = certificate(bounds, favourable(bounds), eps, h, prices)
        if best is None:
            return False, spent
        if not best[1]:
            return True, spent
        key = residual if variant == "residual_witness" else prices
        witness = cheapest_witness(bounds, eps, h, key)[1]
        if variant == "cheapest_in_witness":
            v = min(witness, key=lambda i: (prices[i], i))
        else:
            delta = min(residual[i] for i in witness)
            for i in witness:
                residual[i] -= delta
            v = min(i for i in witness if residual[i] == 0)
        bounds[v] = (values[v], values[v])
        spent += prices[v]


def ratios(bounds, values, eps, h, prices):
    n = len(bounds) // 2
    c_star = sweep_cost(bounds, values, eps, h, prices)
    if c_star < inf:
        side, oracle, factor = "authorize", c_star, 2 * (h + 1)
    else:
        side, oracle, factor = "refute", refutation_cost(bounds, values, eps, h, prices), 2 * n
    if oracle == 0:
        return side, None
    return side, {v: audit(bounds, values, eps, h, prices, v)[1] / (factor * oracle) for v in VARIANTS}


def random_panel(rng, n, prices):
    bounds = [tuple(sorted((rng.randint(0, 5), rng.randint(0, 5)))) for _ in range(2 * n)]
    values = [rng.randint(lo, hi) for lo, hi in bounds]
    return bounds, values, [rng.choice(prices) for _ in range(2 * n)]


def search(seed, restarts, steps):
    rng = Random(seed)
    price_set = (0, 1, 2, 3, 10, 100)
    worst = {(side, v): dict(normalized=0, example=None) for side in ("authorize", "refute") for v in VARIANTS}
    for _ in range(restarts):
        n, h, eps = rng.randint(1, 4), None, rng.randint(0, 1)
        h = rng.randrange(n)
        target_side = rng.choice(("authorize", "refute"))
        target_variant = rng.choice(VARIANTS)
        bounds, values, prices = random_panel(rng, n, price_set)
        score = -1
        for _ in range(steps):
            cand_b, cand_v, cand_p = list(bounds), list(values), list(prices)
            k = rng.randrange(2 * n)
            lo, hi = sorted((rng.randint(0, 5), rng.randint(0, 5)))
            cand_b[k], cand_v[k] = (lo, hi), rng.randint(lo, hi)
            if rng.random() < 0.5:
                cand_p[rng.randrange(2 * n)] = rng.choice(price_set)
            side, r = ratios(cand_b, cand_v, eps, h, cand_p)
            if r is None:
                continue
            for v, value in r.items():
                cell = worst[(side, v)]
                if value > cell["normalized"]:
                    cell.update(normalized=value, example=dict(
                        n=n, h=h, eps=eps, bounds=cand_b, values=cand_v, prices=cand_p))
            s = r[target_variant] if side == target_side else -1
            if s >= score:
                bounds, values, prices, score = cand_b, cand_v, cand_p, s
    return worst


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=1204)
    p.add_argument("--restarts", type=int, default=300)
    p.add_argument("--steps", type=int, default=200)
    a = p.parse_args()
    worst = search(a.seed, a.restarts, a.steps)
    rows = [dict(side=s, variant=v, **cell) for (s, v), cell in sorted(worst.items())]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(seed=a.seed, restarts=a.restarts, steps=a.steps, rows=rows),
                                indent=1) + "\n")
    for r in rows:
        print(f"{r['side']:9} {r['variant']:20} worst spent / bound = {r['normalized']:.3f}")


if __name__ == "__main__":
    main()

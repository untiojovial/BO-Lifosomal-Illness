"""Worst-case spending of audit rules relative to the cheapest certificate.

For every certifiable panel the oracle cost C*(x, h) of Theorem 2 is compared
with what a rule spends without seeing pending values. Small panels are
enumerated exhaustively; larger ones are searched by random restarts with
hill climbing on the ratio. Output: results/fase1/competitive.json.

    python -m experiments.competitive --out results/fase1/competitive.json
    python -m experiments.competitive --large --out results/fase1/competitive-large.json
    python -m experiments.competitive --refute --out results/fase1/competitive-refute.json
    python -m experiments.competitive --refute --rules balance \
        --out results/fase1/competitive-refute-balance.json

With ``--refute`` the panels are the non-certifiable ones and the oracle is the
cheapest refutation R*(x, h) of Proposition 13.
"""

import argparse
from collections import defaultdict
from itertools import product
import json
from math import inf
from pathlib import Path
from random import Random

from prism import run_policy, sweep_cost
from prism.certificate import refutation_cost

RULES = ("cuts", "cheapest")


def vertex_options(top):
    return [(lo, hi, x) for lo in range(top + 1) for hi in range(lo, top + 1) for x in range(lo, hi + 1)]


def evaluate(vertices, eps, h, prices, rules=RULES, side="certify"):
    """Oracle and spending on one panel; ``side="refute"`` compares declines with R*."""
    bounds = [(lo, hi) for lo, hi, _ in vertices]
    values = [x for *_, x in vertices]
    if side == "certify":
        oracle = sweep_cost(bounds, values, eps, h, prices)
    else:
        oracle = refutation_cost(bounds, values, eps, h, prices)
    if oracle in (0, inf):
        return None
    spent = {r: run_policy(bounds, values.__getitem__, eps, h, prices, rule=r)["spent"] for r in rules}
    return oracle, spent


def record(table, key, oracle, spent, vertices, eps, prices):
    for rule, cost in spent.items():
        row = table[(rule,) + key]
        row["instances"] += 1
        ratio = cost / oracle
        if ratio > row["max_ratio"]:
            row.update(max_ratio=ratio, max_spent=cost, oracle=oracle,
                       example=dict(vertices=vertices, eps=eps, prices=prices))
        row["max_excess"] = max(row["max_excess"], cost - oracle)


def new_row():
    return dict(instances=0, max_ratio=0, max_spent=0, oracle=None, max_excess=0, example=None)


def exhaustive(n, top, hs, epss, table, side="certify", rules=RULES):
    options = vertex_options(top)
    method = "exhaustive" if side == "certify" else "exhaustive-refute"
    for vertices in product(options, repeat=2 * n):
        for eps in epss:
            for h in hs:
                out = evaluate(list(vertices), eps, h, None, rules, side=side)
                if out:
                    record(table, ("unit", n, h, method), *out, list(vertices), eps, None)


def climb(rng, n, top, h, weighted, restarts, steps, table, side="certify", rules=RULES):
    """Hill climbing on the ratio of the first rule of ``rules``."""
    options = vertex_options(top)
    tag = "weighted" if weighted else "unit"
    method = "search" if side == "certify" else "search-refute"
    for _ in range(restarts):
        vertices = [rng.choice(options) for _ in range(2 * n)]
        prices = [rng.randint(1, 5) for _ in range(2 * n)] if weighted else None
        eps = rng.randint(0, 2)
        out = evaluate(vertices, eps, h, prices, rules, side=side)
        score = -1 if out is None else out[1][rules[0]] / out[0]
        for _ in range(steps):
            cand, cprices = list(vertices), None if prices is None else list(prices)
            k = rng.randrange(2 * n)
            cand[k] = rng.choice(options)
            if cprices is not None and rng.random() < 0.3:
                cprices[rng.randrange(2 * n)] = rng.randint(1, 5)
            out_c = evaluate(cand, eps, h, cprices, rules, side=side)
            if out_c is None:
                continue
            s = out_c[1][rules[0]] / out_c[0]
            record(table, (tag, n, h, method), *out_c, cand, eps, cprices)
            if s >= score:
                vertices, prices, score = cand, cprices, s


def staircase(rng, trials):
    """h = 0 family where cheap failing rows could keep the rule away from costly columns."""
    worst = dict(ratio=0, example=None)
    certifiable = 0
    for _ in range(trials):
        k = rng.randint(2, 7)
        rows, values = [], []
        for _ in range(k):
            u = rng.randint(1, 3 * k)
            rows.append((0, u))
            values.append(rng.choice([u, rng.randint(0, u)]))
        cols = []
        for _ in range(k):
            lo, top = rng.randint(0, 3 * k), 4 * k
            cols.append((lo, top))
            values.append(rng.choice([top, rng.randint(lo, top)]))
        prices = [rng.choice([1, 2, 3, 5, 8, 13]) for _ in range(2 * k)]
        bounds = rows + cols
        oracle = sweep_cost(bounds, values, 0, 0, prices)
        if oracle in (0, inf):
            continue
        certifiable += 1
        spent = run_policy(bounds, values.__getitem__, 0, 0, prices)["spent"]
        if spent / oracle > worst["ratio"]:
            worst = dict(ratio=spent / oracle, example=dict(bounds=bounds, values=values, prices=prices,
                                                            oracle=oracle, spent=spent))
    return dict(trials=trials, certifiable=certifiable, **worst)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=20261201)
    p.add_argument("--restarts", type=int, default=60)
    p.add_argument("--steps", type=int, default=400)
    p.add_argument("--large", action="store_true", help="n = 6, 7 and h <= 3 only, values up to 8")
    p.add_argument("--staircase", type=int, metavar="TRIALS", help="only the h = 0 staircase family")
    p.add_argument("--refute", action="store_true", help="non-certifiable panels: spending vs R*")
    p.add_argument("--rules", default=",".join(RULES), help="comma-separated; the search climbs the first")
    a = p.parse_args()
    rules = tuple(a.rules.split(","))
    table = defaultdict(new_row)
    rng = Random(a.seed)
    if a.refute:
        exhaustive(n=2, top=3, hs=(0, 1), epss=(0, 1), table=table, side="refute", rules=rules)
        for n in (3, 4, 5):
            for h in range(n):
                for weighted in (False, True):
                    climb(rng, n, top=6, h=h, weighted=weighted, restarts=a.restarts,
                          steps=a.steps, table=table, side="refute", rules=rules)
    elif a.staircase:
        out = dict(seed=a.seed, **staircase(rng, a.staircase))
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(out, indent=1) + "\n")
        print(f"staircase h=0: {out['certifiable']} certifiable of {out['trials']}, worst ratio {out['ratio']}")
        return
    elif a.large:
        for n in (6, 7):
            for h in range(4):
                for weighted in (False, True):
                    climb(rng, n, top=8, h=h, weighted=weighted, restarts=a.restarts, steps=a.steps, table=table)
    else:
        exhaustive(n=2, top=3, hs=(0, 1), epss=(0, 1), table=table)
        for n in (3, 4, 5):
            for h in range(n):
                for weighted in (False, True):
                    climb(rng, n, top=6, h=h, weighted=weighted, restarts=a.restarts, steps=a.steps, table=table)
    rows = [dict(rule=k[0], prices=k[1], n=k[2], h=k[3], method=k[4], **v) for k, v in sorted(table.items())]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(seed=a.seed, restarts=a.restarts, steps=a.steps, rows=rows), indent=1) + "\n")
    for r in rows:
        print(f"{r['rule']:8} {r['prices']:8} n={r['n']} h={r['h']} {r['method']:10} "
              f"inst={r['instances']:7} max_ratio={r['max_ratio']:.3f} max_excess={r['max_excess']}")


if __name__ == "__main__":
    main()

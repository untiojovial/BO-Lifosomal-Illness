"""Reproduce the mathematical audit of joint binary atoms (synthetic panels only).

    python -m experiments.shared_atoms --out results/fase1/shared-atoms.json
"""
import argparse
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random

from prism.harm import max_harm
from prism.shared import cut_bounds, mixed_cut_bound

MARGIN = 15


def forecast_rows(pa, pb):
    # The source calls a B loss larger than an A loss harmful.
    return [((b, a), (100 - b, 100 - a)) for a, b in zip(pa, pb, strict=True)]


def by_permutations(point, eps):
    transferred, local = zip(*point)
    return max(sum(u - eps > v for u, v in zip(transferred, perm)) for perm in permutations(local))


def rectangle(rows, eps):
    return max_harm([max(u for u, _ in row) for row in rows],
                    [min(v for _, v in row) for row in rows], eps)


def inspect_panel(rows):
    harms = [by_permutations(point, MARGIN) for point in product(*rows)]
    low, common = cut_bounds(rows, MARGIN)
    box = rectangle(rows, MARGIN)
    assert low == min(harms) and max(harms) <= common <= box
    return dict(lower=low, joint=max(harms), common=common, rectangle=box)


def minimum_box_queries(rows, truth, h):
    for k in range(len(rows) + 1):
        for opened in combinations(range(len(rows)), k):
            state = [(row[bit],) if i in opened else row for i, (row, bit) in enumerate(zip(rows, truth))]
            if rectangle(state, MARGIN) <= h:
                return k
    return None


def strict_family(r):
    # Multiplicity suffices within each of the two exchangeable row types.
    wide, middle = 4 * r, r
    forecasts = [20] * wide + [49] * middle
    rows = forecast_rows(forecasts, forecasts)
    joint = 0
    for k in range(wide + 1):
        for j in range(middle + 1):
            scores = [20] * k + [80] * (wide - k) + [49] * j + [51] * (middle - j)
            joint = max(joint, max_harm(scores, scores, MARGIN))
    _, common = cut_bounds(rows, MARGIN)
    mixed = mixed_cut_bound(rows, [(20, 1), (65, 1)], MARGIN)
    box = rectangle(rows, MARGIN)
    assert (joint, mixed, common, box) == (3*r, 3*r, 4*r, 5*r)
    return dict(n=len(rows), joint=joint, mixed=str(mixed), common=common, rectangle=box)


def study():
    rng = Random(7)
    gaps = [0, 0, 0]
    for _ in range(5000):
        pa = [rng.randint(0, 100) for _ in range(3)]
        pb = [rng.randint(0, 100) for _ in range(3)]
        d = inspect_panel(forecast_rows(pa, pb))
        j, c, r = (d[key] for key in ("joint", "common", "rectangle"))
        gaps[0] += j < c
        gaps[1] += c < r
        gaps[2] += j < c < r

    rows = forecast_rows([100, 20, 40], [80, 0, 40])
    full = inspect_panel(rows)
    full["harms_in_bit_order"] = [by_permutations(p, MARGIN) for p in product(*rows)]
    full["box_leaving_row_unopened"] = [
        rectangle([row if j == i else (row[1],) for j, row in enumerate(rows)], MARGIN)
        for i in range(len(rows))]
    full["minimum_box_queries_at_111"] = minimum_box_queries(rows, [1]*3, 2)

    symmetric = []
    for h in range(5):
        n = 2*h + 1
        rows = forecast_rows([20]*n, [20]*n)
        joint = 0
        for k in range(n + 1):
            scores = [80] * k + [20] * (n - k)
            joint = max(joint, max_harm(scores, scores, MARGIN))
        _, common = cut_bounds(rows, MARGIN)
        mixed = mixed_cut_bound(rows, [(20, 1), (65, 1)], MARGIN)
        cost = minimum_box_queries(rows, [0]*n, h)
        assert (joint, common, int(mixed), cost) == (h, n, h, h+1)
        symmetric.append(dict(n=n, h=h, joint=joint, mixed=str(mixed), common=common,
                              rectangle=rectangle(rows, MARGIN), box_queries=cost))
    return dict(margin=MARGIN, seed=7, draws=5000, joint_below_common=gaps[0],
                common_below_box=gaps[1], both_strict=gaps[2],
                cited_minimax_example=inspect_panel(forecast_rows([41, 19, 50], [83, 6, 9])),
                full_panel_example=full, symmetric_family=symmetric,
                strict_family=[strict_family(r) for r in (1, 2, 4, 20)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(study(), indent=2) + "\n")

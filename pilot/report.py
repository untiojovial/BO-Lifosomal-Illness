"""Recompute certificate and cost accounting entirely from the archived pose records."""

import argparse
import csv
import json
from math import factorial
from pathlib import Path
from random import Random

from .audit import seed
from .common import N, K, EPS, TARGETS, digest, proxy
from .cuts import max_harm, run_gate, witness


def load(path):
    return json.loads(path.read_text())


def order_distribution(initial, totals):
    """Count all permutations by stopping cost via their queried row subsets."""
    n = len(initial)
    paths = {0: 1}
    histogram = [0] * (n + 1)
    for mask in range(1 << n):
        if mask not in paths:
            continue
        updated = [
            (value, value) if mask & (1 << i) else initial[i] for i, value in enumerate(totals)
        ]
        w = witness(updated)
        k = mask.bit_count()
        if w is None or w[0] == 0:
            histogram[k] += paths[mask] * factorial(n - k)
        else:
            for i in range(n):
                if not mask & (1 << i):
                    new = mask | (1 << i)
                    paths[new] = paths.get(new, 0) + paths[mask]
    assert sum(histogram) == factorial(n)
    return histogram


def verify(records, out):
    receipt = load(out / "reference-receipt.json")
    summaries = []
    for seq in TARGETS:
        decisions = load(out / f"decisions-{seq}.json")
        panels = load(out / f"panels-{seq}.json")
        assert (
            digest(out / f"decisions-{seq}.json")
            == panels["decisions_sha256"]
            == receipt["decisions_sha256"][seq]
        )
        for group, d in decisions.items():
            a, b = d["pair"]
            panel = panels["panels"][group]
            if a == b:
                assert d["status"] == panel["status"] == "coincidence" and d["selected"] == b
                continue

            def key(cfg, s):
                return f"{seq}-audit-c{cfg}-s{s}"

            sums, initial, paid = [], [], set()
            for cfg in [a, b]:
                nominal = records[key(cfg, -1)]
                paid.add(key(cfg, -1))
                for i in range(N):
                    values = [proxy(nominal, records[key(cfg, seed(i, k))]) for k in range(K)]
                    sums.append(sum(values))
                    initial.append(values[:-1])
                    paid.update(key(cfg, seed(i, k)) for k in range(K - 1))
            assert initial == d["initial"] and sums == panel["totals"]
            bound = [(sum(v), sum(v) + 1000) for v in initial]

            def audit_key(i):
                return key(a if i < N else b, seed(i % N, K - 1))

            all_replays = paid | {audit_key(i) for i in range(2 * N)}
            oracle = witness(bound, sums)
            assert (None if oracle is None else oracle[0]) == panel["oracle_optional"]
            adverse = max_harm(sums[:N], sums[N:])
            paired = sum(x > y + EPS for x, y in zip(sums[:N], sums[N:]))
            assert paired == panel["diagonal"] and paired <= adverse == panel["adverse"]
            assert panel["placebo_adverse"] == max_harm(sums[N:], sums[N:])
            random = list(range(2 * N))
            Random(137).shuffle(random)
            for method, order in [
                ("cuts", None),
                ("cheapest", list(range(2 * N))),
                ("random", random),
                ("full", None),
            ]:
                gate = run_gate(bound, lambda i: sums[i], order)
                assert gate["accept"] == (adverse <= 1)
                if method == "cuts":
                    assert gate == d["gate"]
                if method != "full":
                    assert gate == panel["gates"][method]
                bought = (
                    [audit_key(s["row"]) for s in gate["trace"] if "row" in s]
                    if method != "full"
                    else [audit_key(i) for i in range(2 * N)]
                )
                charged = paid | set(bought)

                def measure(keys):
                    return round(sum(records[x]["cold_wall_seconds"] for x in sorted(keys)), 3)

                summaries.append(
                    dict(
                        sequence=seq,
                        pair=group,
                        method=method,
                        accept=gate["accept"],
                        paired_harm_count=paired,
                        adverse_harm_count=adverse,
                        n=N,
                        mandatory_replays=len(paid),
                        optional_replays=len(bought),
                        total_replays=len(charged),
                        full_replays=len(all_replays),
                        replay_seconds=measure(charged),
                        full_seconds=measure(all_replays),
                    )
                )
    return summaries


def summarize(out):
    records = {p.stem: load(p) for p in (out / "replays").glob("*.json")}
    rows = verify(records, out)
    with (out / "panel-costs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    orders = []
    for seq in TARGETS:
        decisions = load(out / f"decisions-{seq}.json")
        panels = load(out / f"panels-{seq}.json")["panels"]
        for name, d in decisions.items():
            if d["status"] == "coincidence":
                continue
            bounds = [(sum(v), sum(v) + 1000) for v in d["initial"]]
            histogram = order_distribution(bounds, panels[name]["totals"])
            for k, count in enumerate(histogram):
                orders.append(dict(sequence=seq, pair=name, optional_replays=k, orders=count))
    with (out / "order-sensitivity.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(orders[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(orders)
    physical = []
    for s in ["00", *TARGETS]:
        for seg in ["search", "audit", "test"]:
            selected = [r for r in records.values() if r["seq"] == s and r["segment"] == seg]
            if selected:
                physical.append(
                    dict(
                        sequence=s,
                        segment=seg,
                        replays=len(selected),
                        requested_frames=sum(len(x["states"]) for x in selected),
                        cold_replay_seconds=round(
                            sum(x["cold_wall_seconds"] for x in selected), 3
                        ),
                        initialization_seconds=round(sum(x["init_seconds"] for x in selected), 3),
                        tracking_seconds=round(sum(sum(x["track_seconds"]) for x in selected), 3),
                    )
                )
    with (out / "physical-costs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(physical[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(physical)
    # Full search accounting if the two policies were deployed separately.
    search = []
    for s in TARGETS:
        arms = load(out / f"search-{s}.json")["arms"]
        for name, arm in arms.items():
            keys = set(arm["calls"])
            search.append(
                dict(
                    sequence=s,
                    arm=name,
                    queries=len(arm["indices"]),
                    replays=len(keys),
                    replay_seconds=round(
                        sum(records[k]["cold_wall_seconds"] for k in sorted(keys)), 3
                    ),
                    bo_seconds=arm["bo_seconds"],
                )
            )
    with (out / "search-costs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(search[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(search)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    summarize(p.parse_args().out)

"""Separate prospective decisions from subsequent full-panel and placebo analyses."""

import argparse
import json
from pathlib import Path
from random import Random

from .common import EPS, N, K, TARGETS, dump, digest
from .cuts import witness, run_gate, max_harm
from .replays import Replays


def seed(row, atom):
    return 5000 + 10 * row + atom


def pairs(out, seq):
    arms = json.loads((out / f"search-{seq}.json").read_text())["arms"]
    return {"bo": (arms["transfer"]["config"], arms["local"]["config"]), "control": (1, 4)}


def panel(seq, data, vocab, out, completion):
    runner = Replays(seq, data, vocab, out)
    sealed = out / f"decisions-{seq}.json"
    if completion:
        for target in TARGETS:
            if not (out / f"decisions-{target}.json").is_file():
                raise RuntimeError(
                    "Both targets must be decided before opening the complete panels"
                )
        decisions = json.loads(sealed.read_text())
    elif sealed.exists():
        raise FileExistsError(f"Refusing to replace sealed decisions: {sealed}")
    rows = {}
    for name, pair in pairs(out, seq).items():
        if pair[0] == pair[1]:
            rows[name] = dict(pair=pair, status="coincidence", selected=pair[1])
            continue
        cfgs = [pair[0]] * N + [pair[1]] * N
        observed = [
            [runner.loss("audit", cfg, seed(i % N, k)) for k in range(K - 1)]
            for i, cfg in enumerate(cfgs)
        ]
        bound = [(sum(obs), sum(obs) + 1000) for obs in observed]

        def exact(i):
            return sum(observed[i]) + runner.loss("audit", cfgs[i], seed(i % N, K - 1))

        if not completion:
            gate = run_gate(bound, exact)
            rows[name] = dict(
                pair=pair,
                status="certified" if gate["accept"] else "declined",
                selected=pair[0] if gate["accept"] else pair[1],
                initial=observed,
                gate=gate,
            )
            continue
        totals = [exact(i) for i in range(2 * N)]
        random = list(range(2 * N))
        Random(137).shuffle(random)
        gates = {
            method: run_gate(bound, lambda i: totals[i], order)
            for method, order in [("cuts", None), ("cheapest", range(2 * N)), ("random", random)]
        }
        if gates["cuts"] != decisions[name]["gate"]:
            raise RuntimeError("Full replay disagrees with prospective record")
        a, b = totals[:N], totals[N:]
        oracle = witness(bound, totals)
        rows[name] = dict(
            pair=pair,
            totals=totals,
            gates=gates,
            oracle_optional=None if oracle is None else oracle[0],
            diagonal=sum(x > y + EPS for x, y in zip(a, b)),
            adverse=max_harm(a, b),
            independent=sum(x > y + EPS for x in a for y in b) / (N * N),
            placebo_diagonal=sum(x > y + EPS for x, y in zip(b, b)),
            placebo_adverse=max_harm(b, b),
        )
    if completion:
        dump(out / f"panels-{seq}.json", dict(decisions_sha256=digest(sealed), panels=rows))
    else:
        dump(sealed, rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["decide", "complete"])
    p.add_argument("seq", choices=TARGETS)
    for key in ("data", "vocab", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    panel(a.seq, a.data, a.vocab, a.out, a.mode == "complete")

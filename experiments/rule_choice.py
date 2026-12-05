"""Phase 3 (local part): which audit rule to preregister, judged by typical cost.

All rules are exact, so they always reach the same decision; they differ only
in how many replays they buy. Panels are built from archived atom losses
(no reference trajectories are used):

* ``pilot-01``, ``pilot-08``: the sealed audit replays of the pilot (rows of
  three perturbation atoms per configuration, each atom a stability loss
  against the configuration's nominal run);
* ``fase2-00``: the phase 2 repeats on the source sequence (four seeds per
  configuration; three repeats of a seed stand in for its three atoms).

Each panel draws four rows per arm with replacement from a source, scales the
candidate's losses by a stress factor to reach the harm boundary, reveals two
atoms per row as in the pilot and leaves the third in [0, W]. Prices are one
credit per replay or the mean measured replay seconds of the configuration.

    python -m experiments.rule_choice results --out results/fase3/rule-choice.json
"""

import argparse
from collections import defaultdict
import json
from math import inf
from pathlib import Path
from random import Random
from statistics import mean

from pilot.common import proxy
from prism import run_policy, sweep_cost
from prism.certificate import refutation_cost

RULES = ("cuts", "balance", "rounds", "cheapest")
N, H, K = 4, 1, 3
FACTORS = (1.0, 2.0, 3.0, 5.0)
MARGINS = (0.02, 0.05, 0.10)  # per-atom loss units; sum units are 3000 * margin
WIDTHS = (1000, 300)


def seed(row, atom):
    return 5000 + 10 * row + atom


def load(path):
    return json.loads(Path(path).read_text())


def pilot_pool(results, seq):
    """{config: (rows of three atom losses, mean replay seconds)} from sealed replays."""
    pool = {}
    for cfg in range(6):
        nominal = results / "replays" / f"{seq}-audit-c{cfg}-s-1.json"
        if not nominal.exists():
            continue
        nom = load(nominal)
        rows, seconds = [], [nom["cold_wall_seconds"]]
        for i in range(N):
            atoms = []
            for k in range(K):
                rec = load(results / "replays" / f"{seq}-audit-c{cfg}-s{seed(i, k)}.json")
                atoms.append(proxy(nom, rec))
                seconds.append(rec["cold_wall_seconds"])
            rows.append(tuple(atoms))
        pool[cfg] = (rows, mean(seconds))
    return pool


def phase2_pool(results):
    """Rows from the phase 2 summary: three repeats of each seed as atoms."""
    summary = load(results / "fase2" / "determinism.json")
    pool = {}
    for cfg, v in summary.items():
        rows = []
        for losses in v["loss_by_seed"]:
            for start in range(0, len(losses) - K + 1, K):
                rows.append(tuple(losses[start:start + K]))
        pool[int(cfg)] = (rows, None)
    return pool


def make_panel(rng, pool, cand, local, factor, width):
    rows_c, rows_l = pool[cand][0], pool[local][0]
    a = [tuple(min(1000, round(x * factor)) for x in rng.choice(rows_c)) for _ in range(N)]
    b = [rng.choice(rows_l) for _ in range(N)]
    partial = [sum(r[:K - 1]) for r in a + b]
    pending = [r[K - 1] for r in a + b]
    if any(x > width for x in pending):
        return None  # the narrow interval would not cover this atom
    bounds = [(p, p + width) for p in partial]
    values = [p + x for p, x in zip(partial, pending)]
    return bounds, values


def study(results, panels, seed_value):
    """Both price models are evaluated on the same panels (paired comparison)."""
    rng = Random(seed_value)
    sources = {"pilot-01": pilot_pool(results, "01"), "pilot-08": pilot_pool(results, "08"),
               "fase2-00": phase2_pool(results)}
    seconds = {}
    for source in ("pilot-01", "pilot-08"):
        for cfg, (_, s) in sources[source].items():
            seconds[(source, cfg)] = s
    for cfg in sources["fase2-00"]:  # phase 2 has no audit timings: mean of the pilot ones
        known = [s for (src, c), s in seconds.items() if c == cfg]
        seconds[("fase2-00", cfg)] = mean(known)
    models = ("unit", "seconds")
    cells = defaultdict(lambda: dict(panels=0, authorized=0, skipped=0,
                                     spent={r: 0.0 for r in RULES}, oracle=0.0,
                                     balance_above_cuts=0, cuts_above_balance=0,
                                     worst_ratio={r: 0.0 for r in RULES}))
    for source, pool in sources.items():
        configs = sorted(pool)
        pairs = [(c, l) for c in configs for l in configs if c != l]
        for factor in FACTORS:
            for margin in MARGINS:
                eps = round(3000 * margin)
                for width in WIDTHS:
                    for _ in range(panels):
                        cand, local = rng.choice(pairs)
                        made = make_panel(rng, pool, cand, local, factor, width)
                        if made is None:
                            for model in models:
                                cells[(source, factor, margin, width, model)]["skipped"] += 1
                            continue
                        bounds, values = made
                        for model in models:
                            cell = cells[(source, factor, margin, width, model)]
                            if model == "unit":
                                prices = [1] * (2 * N)
                            else:
                                prices = ([seconds[(source, cand)]] * N
                                          + [seconds[(source, local)]] * N)
                            oracle = sweep_cost(bounds, values, eps, H, prices)
                            certified = oracle < inf
                            if not certified:
                                oracle = refutation_cost(bounds, values, eps, H, prices)
                            cell["panels"] += 1
                            cell["authorized"] += certified
                            cell["oracle"] += oracle
                            spent = {}
                            for rule in RULES:
                                out = run_policy(bounds, values.__getitem__, eps, H, prices, rule=rule)
                                assert out["accept"] == certified
                                spent[rule] = out["spent"]
                                cell["spent"][rule] += out["spent"]
                                if oracle > 0:
                                    cell["worst_ratio"][rule] = max(cell["worst_ratio"][rule],
                                                                    out["spent"] / oracle)
                            cell["balance_above_cuts"] += spent["balance"] > spent["cuts"] + 1e-9
                            cell["cuts_above_balance"] += spent["cuts"] > spent["balance"] + 1e-9
    rows = []
    for (source, factor, margin, width, price_model), c in sorted(cells.items()):
        m = c["panels"]
        rows.append(dict(
            source=source, stress=factor, margin=margin, width=width, prices=price_model,
            panels=m, skipped=c["skipped"], authorized_share=c["authorized"] / m if m else None,
            mean_oracle=c["oracle"] / m if m else None,
            mean_spent={r: c["spent"][r] / m for r in RULES} if m else None,
            balance_above_cuts=c["balance_above_cuts"], cuts_above_balance=c["cuts_above_balance"],
            worst_ratio=c["worst_ratio"]))
    return rows, {f"{src}/c{cfg}": s for (src, cfg), s in sorted(seconds.items())}


def aggregate(rows, by=None):
    """Means weighted by panels, per price model, optionally split by a cell field."""
    out = {}
    for model in ("unit", "seconds"):
        groups = defaultdict(list)
        for r in rows:
            if r["prices"] == model:
                groups[None if by is None else r[by]].append(r)
        out[model] = {}
        for key, rs in sorted(groups.items(), key=lambda kv: (kv[0] is None, kv[0])):
            sel = [r for r in rs if r["panels"]]
            total = sum(r["panels"] for r in sel)
            out[model][str(key)] = dict(
                panels=total, skipped=sum(r["skipped"] for r in rs),
                authorized_share=sum(r["authorized_share"] * r["panels"] for r in sel) / total,
                mean_spent={rule: sum(r["mean_spent"][rule] * r["panels"] for r in sel) / total
                            for rule in RULES},
                mean_oracle=sum(r["mean_oracle"] * r["panels"] for r in sel) / total,
                balance_above_cuts=sum(r["balance_above_cuts"] for r in sel),
                cuts_above_balance=sum(r["cuts_above_balance"] for r in sel),
                worst_ratio={rule: max(r["worst_ratio"][rule] for r in sel) for rule in RULES},
            )
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--panels", type=int, default=150, help="panels per cell")
    p.add_argument("--seed", type=int, default=20261205)
    a = p.parse_args()
    rows, seconds = study(a.results, a.panels, a.seed)
    summary = {"overall": aggregate(rows), "by_stress": aggregate(rows, "stress"),
               "by_margin": aggregate(rows, "margin"), "by_source": aggregate(rows, "source"),
               "by_width": aggregate(rows, "width")}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(seed=a.seed, panels_per_cell=a.panels, replay_seconds=seconds,
                                     summary=summary, cells=rows), indent=1) + "\n")
    for split, table in summary.items():
        for model, groups in table.items():
            for key, s in groups.items():
                print(f"{split:9} {model:7} {key:8} n={s['panels']:5} skipped={s['skipped']:4} "
                      f"auth={s['authorized_share']:.2f} "
                      + " ".join(f"{r}={v:.2f}" for r, v in s["mean_spent"].items())
                      + f" oracle={s['mean_oracle']:.2f}")


if __name__ == "__main__":
    main()

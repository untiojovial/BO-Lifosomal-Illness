"""Phase 2: how much of ORB-SLAM3's randomness does a perturbation seed fix?

The PRISM argument needs the coupling between arms to be genuinely unknown: if
repeating the same configuration, segment and photometric seed reproduces the
same trajectory, the physical pairing by seed is defensible and the free
coupling is only a stress test. This script repeats identical cold replays and
measures three things on the source sequence 00 only (no target data is used):

1. ``identical``: whether repeated runs with the same inputs return identical
   pose records (multithreaded tracking may change them);
2. ``icc``: the one-way intraclass correlation of the stability loss across
   seeds, i.e. the share of its variance that the seed explains;
3. ``nominal_floor``: aligned translation RMSE between repeated nominal runs,
   the backend noise floor in metres.

Requires the pilot inputs (``python -m pilot.prepare images|vocabulary``) and a
working ``pyorbslam3`` (GL/EGL libraries present, e.g. ``apt install libopengl0
libegl1``). Each replay is a fresh ``pilot.worker`` process, as in the pilot.

    python -m experiments.determinism run --data work/inputs/kitti --vocab work/inputs/ORBvoc.txt \
        --out work/determinism --repeats 10
    python -m experiments.determinism summarize work/determinism --out results/fase2/determinism.json
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from pilot.common import aligned_rmse, poses, proxy

CONFIGS = (1, 2, 4)  # (900,28), (1500,12), (2100,12): the pilot's candidates and local
SEEDS = (5000, 5010, 5020, 5030)
SEGMENT = "search"
SEQ = "00"


def run_one(data, vocab, out, cfg, seed, rep):
    path = out / f"{SEQ}-{SEGMENT}-c{cfg}-s{seed}-r{rep}.json"
    if path.exists():
        return path
    cmd = [sys.executable, "-m", "pilot.worker", "--data", str(data), "--vocab", str(vocab),
           "--seq", SEQ, "--segment", SEGMENT, "--config", str(cfg), "--seed", str(seed),
           "--out", str(path)]
    with path.with_suffix(".log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
    return path


def run(data, vocab, out, repeats, workers):
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, s, r) for r in range(repeats) for c in CONFIGS for s in (-1, *SEEDS)]
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda j: run_one(data, vocab, out, *j), jobs))


def icc_oneway(groups):
    """ICC(1) from equal-size groups (rows: seeds, columns: repeats)."""
    x = np.asarray(groups, dtype=float)
    g, k = x.shape
    if g < 2 or k < 2:
        return None
    grand = x.mean()
    msb = k * ((x.mean(1) - grand) ** 2).sum() / (g - 1)
    msw = ((x - x.mean(1, keepdims=True)) ** 2).sum() / (g * (k - 1))
    if msb + (k - 1) * msw == 0:
        return 1.0  # no variation at all: the seed fixes everything
    return float((msb - msw) / (msb + (k - 1) * msw))


def two_way_shares(groups):
    """Additive seed x repeat decomposition with one observation per cell.

    Losses at the same repeat index share one nominal trajectory, so a one-way
    ICC counts the nominal's variation as within-seed noise. This separates the
    seed, repeat (shared nominal) and residual variance components (method of
    moments, truncated at zero) and returns their shares together with the seed
    ICC once the repeat effect is removed.
    """
    x = np.asarray(groups, dtype=float)
    g, k = x.shape
    if g < 2 or k < 2:
        return None
    grand = x.mean()
    ms_seed = k * ((x.mean(1) - grand) ** 2).sum() / (g - 1)
    ms_rep = g * ((x.mean(0) - grand) ** 2).sum() / (k - 1)
    resid = x - x.mean(1, keepdims=True) - x.mean(0, keepdims=True) + grand
    ms_res = (resid ** 2).sum() / ((g - 1) * (k - 1))
    seed = max(0.0, (ms_seed - ms_res) / k)
    repeat = max(0.0, (ms_rep - ms_res) / g)
    total = seed + repeat + ms_res
    if total == 0:
        return dict(seed=1.0, repeat=0.0, residual=0.0, icc_without_repeat=1.0)
    return dict(
        seed=float(seed / total),
        repeat=float(repeat / total),
        residual=float(ms_res / total),
        icc_without_repeat=float(seed / (seed + ms_res)) if seed + ms_res > 0 else 1.0,
    )


def nominal_floor(records):
    """Aligned translation RMSE between every pair of repeated nominal runs."""
    out = []
    for x, y in combinations(records, 2):
        a, b = poses(x), poses(y)
        ids = sorted(a.keys() & b.keys())
        if len(ids) >= 6:
            out.append(aligned_rmse(np.array([a[i][:, 3] for i in ids]),
                                    np.array([b[i][:, 3] for i in ids]))[0])
    return out


def summarize_records(records):
    """``records``: {(cfg, seed): [record per repeat]} with seed -1 the nominal run."""
    summary = {}
    for cfg in sorted({c for c, _ in records}):
        nominal = records[(cfg, -1)]
        seeds = sorted(s for c, s in records if c == cfg and s >= 0)
        reps = min(len(records[(cfg, s)]) for s in seeds) if seeds else 0
        reps = min(reps, len(nominal))
        # Loss of each perturbed repeat against the nominal run of the same repeat index.
        losses = [[proxy(nominal[r], records[(cfg, s)][r]) for r in range(reps)] for s in seeds]
        # Same perturbed runs against every nominal run: removes the shared index.
        against_all = [
            [float(np.mean([proxy(nominal[q], records[(cfg, s)][r]) for q in range(reps)]))
             for r in range(reps)]
            for s in seeds
        ]
        identical = {
            str(s): all(rec["poses_wc"] == records[(cfg, s)][0]["poses_wc"] for rec in records[(cfg, s)])
            for s in (-1, *seeds)
        }
        floor = nominal_floor(nominal)
        summary[str(cfg)] = dict(
            repeats=reps,
            identical_repeats=identical,
            loss_by_seed=losses,
            icc=icc_oneway(losses) if reps >= 2 else None,
            variance_shares=two_way_shares(losses) if reps >= 2 else None,
            icc_against_all_nominals=icc_oneway(against_all) if reps >= 2 else None,
            nominal_floor_m=dict(
                pairs=len(floor),
                median=float(np.median(floor)) if floor else None,
                max=float(np.max(floor)) if floor else None,
            ),
        )
    return summary


def load(folder):
    records = {}
    for path in sorted(folder.glob(f"{SEQ}-{SEGMENT}-c*-s*-r*.json")):
        match = re.fullmatch(rf"{SEQ}-{SEGMENT}-c(\d+)-s(-?\d+)-r(\d+)", path.stem)
        if match is None:
            raise ValueError(f"Unrecognized replay name: {path.name}")
        cfg, seed, rep = map(int, match.groups())
        group = records.setdefault((cfg, seed), {})
        if rep in group:
            raise ValueError(f"Duplicate repeat: {path.name}")
        group[rep] = json.loads(path.read_text())
    expected_groups = {(c, s) for c in CONFIGS for s in (-1, *SEEDS)}
    if set(records) != expected_groups:
        raise ValueError("Incomplete or unexpected configuration/seed grid")
    repeats = range(1 + max(max(group) for group in records.values()))
    if any(set(group) != set(repeats) for group in records.values()):
        raise ValueError("Missing repeats: every group must have the same indices from zero")
    return {key: [group[r] for r in repeats] for key, group in records.items()}


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--data", type=Path, required=True)
    r.add_argument("--vocab", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--repeats", type=int, default=10)
    r.add_argument("--workers", type=int, default=2)
    s = sub.add_parser("summarize")
    s.add_argument("folder", type=Path)
    s.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.cmd == "run":
        run(a.data, a.vocab, a.out, a.repeats, a.workers)
    else:
        summary = summarize_records(load(a.folder))
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(summary, indent=1) + "\n")
        for cfg, v in summary.items():
            print(cfg, "icc", v["icc"], "identical", v["identical_repeats"], "floor", v["nominal_floor_m"])


if __name__ == "__main__":
    main()

"""Exploratory checks on the phase 4 (test) results, written after the confirmatory analysis.

None of this is preregistered and none of it changes the registered decision,
which is ``results/fase4/analysis.json``. It answers three questions the test
raised:

1. How close is the P2 decision to the Monte Carlo error of the bootstrap?
   The registered BCa bound uses one seed; here the same bound is recomputed
   with other seeds, next to a t bound and a one-sided Wilcoxon test.
2. How many hours did the cuts rule save in total, over all panels?
3. Were the test replays slower than the development replays on the same
   machine type? Median cold seconds, initialization seconds (vocabulary
   loading, which does not depend on the sequence) and tracking time per frame.

    python -m experiments.phase4_exploratory --out results/fase4/exploratory.json
"""

import argparse
import gzip
import json
from pathlib import Path
from statistics import median

import numpy as np
from scipy import stats

from pilot.common import dump

from .phase3_analysis import BOOT_RESAMPLES, THRESHOLD

SEEDS = range(1, 201)


def bound_seeds(values, seeds=SEEDS):
    values = np.asarray(values, dtype=float)
    lows = []
    for seed in seeds:
        res = stats.bootstrap(
            (values,),
            np.mean,
            n_resamples=BOOT_RESAMPLES,
            confidence_level=0.95,
            method="BCa",
            alternative="greater",
            random_state=np.random.default_rng(seed),
        )
        lows.append(float(res.confidence_interval.low))
    lows = np.array(lows)
    return dict(
        seeds=len(lows),
        min=float(lows.min()),
        median=float(np.median(lows)),
        max=float(lows.max()),
        above_threshold=int((lows > THRESHOLD).sum()),
    )


def p2_checks(analysis):
    values = np.array(list(analysis["per_unit"].values()), dtype=float)
    n = len(values)
    t_lower = values.mean() - stats.t.ppf(0.95, n - 1) * values.std(ddof=1) / np.sqrt(n)
    wilcoxon = stats.wilcoxon(values - THRESHOLD, alternative="greater")
    return dict(
        units=n,
        registered_lower95=analysis["p2"]["lower95"],
        bca_other_seeds=bound_seeds(values),
        t_lower95=float(t_lower),
        wilcoxon_greater=dict(statistic=float(wilcoxon.statistic), p_value=float(wilcoxon.pvalue)),
        units_below_threshold=int((values < THRESHOLD).sum()),
    )


def timing(root, dataset):
    cold, init, track = [], [], []
    for path in sorted(Path(root, "replays", dataset).glob("*/*audit*.json.gz")):
        record = json.loads(gzip.open(path).read())
        cold.append(record["cold_wall_seconds"])
        init.append(record["init_seconds"])
        track.append(1000 * float(np.mean(record["track_seconds"])))
    if not cold:
        return None
    return dict(
        replays=len(cold),
        median_cold_seconds=median(cold),
        median_init_seconds=median(init),
        median_track_ms_per_frame=median(track),
    )


def pooled(root):
    """Hours of the full panels and of the cuts rule summed over units (not the mean of D)."""
    full = cuts = 0.0
    for path in sorted(Path(root, "decisions").glob("*.json")):
        panel = json.loads(path.read_text())["panel"]
        full += panel["full"]["seconds"]
        cuts += panel["rules"]["cuts"]["seconds"]
    return dict(full_hours=full / 3600, cuts_hours=cuts / 3600, saved_hours=(full - cuts) / 3600,
                pooled_saving=(full - cuts) / full if full else None)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--test", type=Path, default=Path("results/fase4"))
    p.add_argument("--dev", type=Path, default=Path("results/fase3"))
    p.add_argument("--out", type=Path, default=Path("results/fase4/exploratory.json"))
    a = p.parse_args()
    analysis = json.loads((a.test / "analysis.json").read_text())
    backends = {"orb": ("", ("kitti", "tum")), "open3d": ("open3d", ("tum",))}
    result = dict(
        note="Exploratory, not preregistered; the registered decision is analysis.json",
        p2=p2_checks(analysis),
        pooled={name: pooled(a.test / sub) for name, (sub, _) in backends.items()},
        timing={
            name: {
                ds: dict(dev=timing(a.dev / sub, ds), test=timing(a.test / sub, ds)) for ds in datasets
            }
            for name, (sub, datasets) in backends.items()
        },
    )
    dump(a.out, result)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()

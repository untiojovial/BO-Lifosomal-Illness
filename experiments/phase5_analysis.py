"""Protocol v3 analysis: primary hypotheses P1 to P3 and the secondary endpoints.

Unit of analysis: the ordered pair (candidate, incumbent) of the test units,
EuRoC and TUM together. Intervals: percentile bootstrap over clusters (one
cluster per sequence), 10 000 resamples, seed 20261209. Each primary test is
one-sided at level 0.05 / 3 (Bonferroni).

* **P1.** Upper bound of P(harmful | authorized) on the audit window below
  10%, with at least half of the harmless pairs authorized.
* **P2.** Lower bound of the mean of (cut saving - mean saving of 512 random
  orders) above 0.
* **P3.** Lower bound of the mean cut saving, guard included, above 10%.

    python -m experiments.phase5_analysis --phase dev [--partial]
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import stats

from pilot.common import dump

from . import phase5 as v3

ALPHA = 0.05 / 3
RESAMPLES = 10_000
SEED = 20261209
P1_LIMIT, P1_POWER, P3_LIMIT = 0.10, 0.50, 0.10
ETA_FACTORS = (0.5, 1.5)  # sensitivity of the harm threshold


# ---------------------------------------------------------------- loading
def completeness(phase, root=None):
    """Eligible units, and the decisions, outcomes and latency files missing or unexpected."""
    units = v3.eligible(phase)
    report = {}
    for kind in ("decisions", "outcomes", "latency"):
        found = set()
        for ds in ("euroc", "tum"):
            base = (Path(root) if root else v3.records(phase, ds)) / kind
            found |= {p.stem for p in base.glob(f"{ds}-*.json")} if base.exists() else set()
        expected = {f"{ds}-{u}" for ds, u in units}
        report[kind] = dict(missing=sorted(expected - found), unexpected=sorted(found - expected))
    return units, report


def load(phase, partial=False, latency=True):
    units, report = completeness(phase)
    kinds = ("decisions", "outcomes", "latency") if latency else ("decisions", "outcomes")
    problems = {k: v for k, v in report.items() if k in kinds and (v["missing"] or v["unexpected"])}
    if problems and not partial:
        raise RuntimeError(f"Incomplete {phase} records: {problems}; use --partial for a provisional analysis")
    out = []
    for ds, unit in units:
        root = v3.records(phase, ds)
        key = f"{ds}-{unit}"
        paths = {k: (root if k != "latency" else v3.OUT[phase]) / k / f"{key}.json" for k in kinds}
        if not all(p.exists() for k, p in paths.items() if k != "latency"):
            continue
        out.append(dict(dataset=ds, unit=unit, decision=v3.read(paths["decisions"]),
                        outcome=v3.read(paths["outcomes"]),
                        latency=v3.read(paths["latency"]) if "latency" in paths and paths["latency"].exists()
                        else None))
    return out, problems


# ---------------------------------------------------------------- per pair
def pair_rows(record):
    """One row per ordered pair of a unit: decision, costs and outcome on each window."""
    dec, out = record["decision"], record["outcome"]
    rows = []
    for key, pair in dec["pairs"].items():
        windows = {}
        for segment in (v3.SEGMENT, v3.LATER):
            w = out["windows"].get(segment)
            windows[segment] = w["pairs"][key] if w else None
        rows.append(dict(
            dataset=record["dataset"], unit=record["unit"], pair=key,
            certified=pair["certified"], authorized=pair["authorized"],
            guard_fires=pair["cuts"]["guard_fires"], guard_extra=len(pair["cuts"]["guard_extra"]),
            difference=pair["difference"],
            saving=pair["cuts"]["saving"], saving_with_guard=pair["cuts"]["saving_with_guard"],
            batch_rounds=pair["batch"]["rounds"], cut_rounds=pair["cuts"]["rounds"],
            random_saving=pair["random_saving"],
            proxy_certified=dec["proxy"][key]["certified"],
            eta=dec["eta"],
            harm=windows[v3.SEGMENT]["harmful"] if windows[v3.SEGMENT] else None,
            delta_ate=windows[v3.SEGMENT]["delta_ate"] if windows[v3.SEGMENT] else None,
            delta_coverage=windows[v3.SEGMENT]["delta_coverage"] if windows[v3.SEGMENT] else None,
            harm_later=windows[v3.LATER]["harmful"] if windows[v3.LATER] else None,
        ))
    return rows


# ---------------------------------------------------------------- bootstrap
def cluster_bootstrap(clusters, statistic, resamples=RESAMPLES, seed=SEED):
    """Statistic on ``resamples`` resamples of the clusters with replacement; ``None`` values dropped."""
    rng = np.random.default_rng(seed)
    m = len(clusters)
    values = []
    for _ in range(resamples):
        pick = rng.integers(0, m, m)
        value = statistic([clusters[j] for j in pick])
        if value is not None:
            values.append(value)
    return np.array(values), resamples - len(values)


def ratio(numerator, denominator):
    def statistic(clusters):
        den = sum(denominator(c) for c in clusters)
        return None if den == 0 else sum(numerator(c) for c in clusters) / den
    return statistic


def mean_of(field):
    return ratio(lambda c: sum(r[field] for r in c), len)


def clusters_of(rows):
    out = {}
    for r in rows:
        out.setdefault((r["dataset"], r["unit"]), []).append(r)
    return [out[k] for k in sorted(out)]


# ---------------------------------------------------------------- primaries
def p1(rows, field="harm"):
    clusters = clusters_of(rows)
    harmful = lambda c: sum(r["authorized"] and r[field] is True for r in c)
    authorized = lambda c: sum(r["authorized"] and r[field] is not None for r in c)
    estimate = ratio(harmful, authorized)(clusters)
    boots, dropped = cluster_bootstrap(clusters, ratio(harmful, authorized))
    upper = float(np.quantile(boots, 1 - ALPHA)) if len(boots) else None
    harmless = [r for r in rows if r[field] is False]
    power = sum(r["authorized"] for r in harmless) / len(harmless) if harmless else None
    return dict(
        authorized=sum(map(authorized, clusters)), harmful=sum(map(harmful, clusters)),
        undetermined_authorized=sum(r["authorized"] and r[field] is None for r in rows),
        estimate=estimate, upper=upper, resamples_without_authorization=dropped,
        harmless=len(harmless), harmless_authorized=sum(r["authorized"] for r in harmless), power=power,
        success=bool(upper is not None and upper < P1_LIMIT and power is not None and power >= P1_POWER),
    )


def p2(rows):
    for r in rows:
        r["cuts_minus_random"] = r["saving"] - r["random_saving"]
    clusters = clusters_of(rows)
    boots, _ = cluster_bootstrap(clusters, mean_of("cuts_minus_random"))
    lower = float(np.quantile(boots, ALPHA))
    return dict(pairs=len(rows), estimate=mean_of("cuts_minus_random")(clusters), lower=lower, success=lower > 0)


def p3(rows):
    clusters = clusters_of(rows)
    boots, _ = cluster_bootstrap(clusters, mean_of("saving_with_guard"))
    lower = float(np.quantile(boots, ALPHA))
    return dict(pairs=len(rows), estimate=mean_of("saving_with_guard")(clusters),
                without_guard=mean_of("saving")(clusters), lower=lower, success=lower > P3_LIMIT)


# ---------------------------------------------------------------- secondaries
def harm_at(row, factor):
    """Harm on the audit window with the threshold eta * factor; cases without an ATE keep their outcome."""
    if row["delta_ate"] is None:
        return row["harm"]
    return bool(row["delta_ate"] > factor * row["eta"] or row["delta_coverage"] < -v3.COVERAGE_DROP)


def eta_sensitivity(rows):
    out = {}
    for f in ETA_FACTORS:
        shifted = [dict(r, harm_f=harm_at(r, f)) for r in rows]
        res = p1(shifted, field="harm_f")
        out[str(f)] = {k: res[k] for k in ("authorized", "harmful", "estimate", "upper", "power")}
    return out


def units_with_harm(rows):
    """Conservative view: units with at least one harmful authorization, with a Clopper-Pearson bound."""
    clusters = clusters_of(rows)
    k = sum(any(r["authorized"] and r["harm"] is True for r in c) for c in clusters)
    m = len(clusters)
    upper = None if m == 0 else (1.0 if k == m else float(stats.beta.ppf(0.95, k + 1, m - k)))
    return dict(units=m, with_harmful_authorization=k, upper=upper)


def interval(rows, statistic):
    clusters = clusters_of(rows)
    boots, _ = cluster_bootstrap(clusters, statistic)
    if not len(boots):
        return None
    return [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))]


def proxy_secondary(rows):
    auth = [r for r in rows if r["proxy_certified"] and r["harm"] is not None]
    harmless = [r for r in rows if r["harm"] is False]
    return dict(authorized=len(auth), harmful=sum(r["harm"] for r in auth),
                harmless_authorized=sum(r["proxy_certified"] for r in harmless),
                agreement_with_geometric=sum(r["proxy_certified"] == r["certified"] for r in rows) / len(rows))


def guard_secondary(rows, records):
    certified = [r for r in rows if r["certified"]]
    causes = {}
    for rec in records:
        for cfg in rec["decision"]["atoms"].values():
            for row in cfg["cause"]:
                for cause in row:
                    causes[cause] = causes.get(cause, 0) + 1
    return dict(certified=len(certified), fires=sum(r["guard_fires"] for r in certified),
                withheld_harmful=sum(r["guard_fires"] and r["harm"] is True for r in certified),
                withheld_harmless=sum(r["guard_fires"] and r["harm"] is False for r in certified),
                extra_atoms=sum(r["guard_extra"] for r in rows), atom_causes=causes)


def latency_secondary(records):
    units = [rec for rec in records if rec["latency"]]
    if not units:
        return None
    out = dict(units=len(units), elapsed={}, ratio_to_full={}, agreement={})
    for schedule in v3.SCHEDULES:
        elapsed = [rec["latency"]["schedules"][schedule]["elapsed"] for rec in units]
        out["elapsed"][schedule] = dict(mean=float(np.mean(elapsed)), median=float(np.median(elapsed)))
        ratios = [rec["latency"]["schedules"][schedule]["elapsed"] / rec["latency"]["schedules"]["full"]["elapsed"]
                  for rec in units]
        out["ratio_to_full"][schedule] = dict(mean=float(np.mean(ratios)), median=float(np.median(ratios)))
        out["agreement"][schedule] = sum(
            rec["latency"]["schedules"][schedule]["authorized"]
            == rec["decision"]["pairs"]["-".join(map(str, rec["latency"]["pair"]))]["authorized"]
            for rec in units)
    return out


def spearman(rows):
    xs = [(r["difference"], r["delta_ate"]) for r in rows if r["delta_ate"] is not None]
    if len(xs) < 3:
        return None
    rho = stats.spearmanr([x for x, _ in xs], [y for _, y in xs]).statistic
    return dict(pairs=len(xs), rho=float(rho))


def by_unit(rows):
    """Descriptive counts per unit (no inference): authorizations, harm on both windows, savings."""
    out = {}
    for key in dict.fromkeys(f"{r['dataset']}-{r['unit']}" for r in rows):
        sub = [r for r in rows if f"{r['dataset']}-{r['unit']}" == key]
        out[key] = dict(
            pairs=len(sub), authorized=sum(r["authorized"] for r in sub),
            harmful=sum(r["harm"] is True for r in sub),
            harmful_authorized=sum(r["authorized"] and r["harm"] is True for r in sub),
            harmless=sum(r["harm"] is False for r in sub),
            harmless_authorized=sum(r["authorized"] and r["harm"] is False for r in sub),
            undetermined=sum(r["harm"] is None for r in sub),
            later_harmful_authorized=sum(r["authorized"] and r["harm_later"] is True for r in sub),
            proxy_authorized=sum(r["proxy_certified"] for r in sub),
            proxy_harmful_authorized=sum(r["proxy_certified"] and r["harm"] is True for r in sub),
            saving_with_guard=float(np.mean([r["saving_with_guard"] for r in sub])),
            random_saving=float(np.mean([r["random_saving"] for r in sub])),
        )
    return out


def analyse(records):
    rows = [r for rec in records for r in pair_rows(rec)]
    out = dict(
        units=len(records), pairs=len(rows), alpha=ALPHA, resamples=RESAMPLES, seed=SEED,
        p1=p1(rows), p2=p2(rows), p3=p3(rows),
        secondary=dict(
            later_window=p1([r for r in rows if r["harm_later"] is not None], field="harm_later"),
            proxy=proxy_secondary(rows),
            guard=guard_secondary(rows, records),
            latency=latency_secondary(records),
            spearman=spearman(rows),
            eta_sensitivity=eta_sensitivity(rows),
            units_with_harm=units_with_harm(rows),
            rounds=dict(cuts=float(np.mean([r["cut_rounds"] for r in rows])),
                        batch=float(np.mean([r["batch_rounds"] for r in rows]))),
            harm_interval=interval(rows, ratio(lambda c: sum(r["authorized"] and r["harm"] is True for r in c),
                                               lambda c: sum(r["authorized"] and r["harm"] is not None for r in c))),
        ),
        by_dataset={},
        by_unit=by_unit(rows),
    )
    for ds in ("euroc", "tum"):
        sub = [r for r in rows if r["dataset"] == ds]
        if sub:
            out["by_dataset"][ds] = dict(pairs=len(sub), p1=p1(sub), p2=p2(sub), p3=p3(sub))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--phase", choices=v3.OUT, required=True)
    p.add_argument("--partial", action="store_true", help="analyse incomplete records (provisional output)")
    a = p.parse_args()
    provisional = a.phase == "dev" and v3.ETA["euroc"] is None
    records, problems = load(a.phase, a.partial, latency=not provisional)
    out = analyse(records)
    if problems:
        out["provisional"] = problems
    target = (v3.OUT[a.phase] / "provisional" if provisional else v3.OUT[a.phase]) / "analysis.json"
    dump(target, out)
    print(json.dumps({k: out[k] for k in ("units", "pairs", "p1", "p2", "p3")}, indent=1))


if __name__ == "__main__":
    main()

"""Preregistered analysis of protocol v2 (sections 1, 5 and 8 of docs/protocolo-v2.md).

Reads the sealed decisions and, when present, the geometry of one phase and
writes ``analysis.json``. Development also fixes the geometric tolerance for
test (the repeat-noise rule of section 5) in ``eta.json``.

    python -m experiments.phase3_analysis results/fase3 --phase dev
    python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3

The analysis refuses a folder whose decisions are not exactly the units that the
sealed lottery assigns to the phase and backend, or whose units with a public
reference lack their geometry. ``--partial`` runs it anyway and marks the output
as provisional, with the missing units listed.
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from random import Random

import numpy as np
from scipy import stats

from pilot.common import dump
from prism import diagonal_harm, max_harm, run_policy
from prism.calibration import calibrate_margin

from .phase3_study import COVERAGE_DROP, EPS, ETA, H, K, N, ORDER_SEED, RULES, UNITS

THRESHOLD = 0.10  # H0: E[D] <= 0.10
RELATIVE = 0.10  # section 5: relative criterion, reported alongside
BOOT_SEED, BOOT_RESAMPLES = 20261206, 10_000
EPS_GRID = (0.01, 0.02, 0.03, 0.05, 0.10)  # per atom; 0.03 is the protocol margin
H_GRID, N_SENS = (1, 3), 4
ETA_FACTORS = (0.5, 1.0, 1.5)


def read(path):
    return json.loads(Path(path).read_text())


def load(out):
    units = []
    for path in sorted((Path(out) / "decisions").glob("*.json")):
        record = read(path)
        geo = Path(out) / "geometry" / path.name
        record["geometry"] = read(geo) if geo.exists() else None
        units.append(record)
    return units


def completeness(units, plan, phase):
    """Differences between the loaded decisions and the sealed plan of the phase.

    Expected units: the lottery's units of the phase (KITTI and TUM for ORB-SLAM3,
    TUM only for Open3D); those with a public reference must carry geometry.
    Returns an empty dict when the folder is complete."""
    backends = {u.get("backend", "orb") for u in units}
    if len(backends) != 1:
        return dict(backends=sorted(backends))
    backend = backends.pop()
    datasets = ("tum",) if backend == "open3d" else ("kitti", "tum")
    expected = {f"{ds}-{u}" for ds in datasets for u in plan[ds][phase]}
    referenced = {k for k in expected if k.split("-", 1)[1] in plan[k.split("-", 1)[0]]["reference"]}
    loaded = {f'{u["dataset"]}-{u["unit"]}' for u in units}
    gaps = dict(
        missing=sorted(expected - loaded),
        unexpected=sorted(loaded - expected),
        wrong_phase=sorted(f'{u["dataset"]}-{u["unit"]}' for u in units if u.get("phase") != phase),
        missing_geometry=sorted(f'{u["dataset"]}-{u["unit"]}' for u in units
                                if f'{u["dataset"]}-{u["unit"]}' in referenced and u["geometry"] is None),
    )
    return {k: v for k, v in gaps.items() if v}


def replay_panel(panel, eps=EPS, h=H, n=N, rules=RULES):
    """Recompute every rule on stored atoms with another margin, tolerance or panel size."""
    rows = list(range(n)) + list(range(N, N + n))
    atoms = [panel["atoms"][r] for r in rows]
    secs = [panel["atom_seconds"][r] for r in rows]
    cfgs = [panel["pair"][0]] * n + [panel["pair"][1]] * n
    bounds = [(sum(a[: K - 1]), sum(a[: K - 1]) + 1000) for a in atoms]
    totals = [sum(a) for a in atoms]
    nominal = sum(panel["nominal_seconds"].values())
    mandatory = nominal + sum(sum(s[: K - 1]) for s in secs)
    full = mandatory + sum(s[K - 1] for s in secs)
    by_cfg = {
        c: np.mean([s[k] for s, cc in zip(secs, cfgs) if cc == c for k in range(K - 1)])
        for c in set(cfgs)
    }
    prices = [float(by_cfg[c]) for c in cfgs]
    order = list(range(2 * n))
    Random(ORDER_SEED).shuffle(order)
    out = {}
    for rule in rules:
        kwargs = dict(rule="order", order=order) if rule == "random" else dict(rule=rule)
        res = run_policy(bounds, lambda i: totals[i], eps=eps, h=h, prices=prices, **kwargs)
        bought = [t["vertex"] for t in res["trace"]]
        out[rule] = dict(
            accept=res["accept"],
            bought=len(bought),
            seconds=mandatory + sum(secs[v][K - 1] for v in bought),
            price=sum(prices[v] for v in bought),
        )
    runs_full = 2 + 2 * n * K
    runs_cuts = 2 + 2 * n * (K - 1) + out["cuts"]["bought"]
    a, b = totals[:n], totals[n:]
    return dict(
        rules=out,
        accept=out["cuts"]["accept"],
        full_seconds=full,
        saving=(full - out["cuts"]["seconds"]) / full,
        saving_runs=(runs_full - runs_cuts) / runs_full,
        max_harm=max_harm(a, b, eps),
        diagonal_harm=diagonal_harm(a, b, eps),
        proxy_difference=(sum(a) - sum(b)) / (n * K),
    )


def bca(values, alternative):
    """BCa interval of the mean over units (scipy implementation, fixed seed)."""
    values = np.asarray(values, dtype=float)
    if len(values) < 3 or np.ptp(values) == 0:
        return None
    res = stats.bootstrap(
        (values,),
        np.mean,
        n_resamples=BOOT_RESAMPLES,
        confidence_level=0.95,
        method="BCa",
        alternative=alternative,
        random_state=np.random.default_rng(BOOT_SEED),
    )
    return [float(res.confidence_interval.low), float(res.confidence_interval.high)]


def p2(values):
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return None
    lower = bca(values, "greater")
    sd = float(values.std(ddof=1)) if len(values) > 1 else None
    return dict(
        units=len(values),
        mean=float(values.mean()),
        sd=sd,
        ci95=bca(values, "two-sided"),
        lower95=None if lower is None else lower[0],
        reject_h0=None if lower is None else bool(lower[0] > THRESHOLD),
        effect_size=None if not sd else (float(values.mean()) - THRESHOLD) / sd,
    )


def clopper_pearson_upper(k, m, level=0.95):
    if m == 0:
        return None
    return 1.0 if k == m else float(stats.beta.ppf(level, k + 1, m - k))


def harmful(geometry, dataset, eta):
    cmp = geometry["transfer_vs_local"]
    if cmp["delta_ate"] is None:
        return cmp["harmful"]
    return bool(cmp["delta_ate"] > eta or cmp["delta_coverage"] < -COVERAGE_DROP)


def relative_harm(geometry):
    """Protocol section 5, reported alongside: Delta ATE / local ATE > 10 %."""
    rel = geometry["transfer_vs_local"]["relative"]
    return None if rel is None else bool(rel > RELATIVE)


def p1(units, etas, factor=1.0):
    rows = [u for u in units if u["geometry"] is not None]
    events = []
    for u in rows:
        hurt = harmful(u["geometry"], u["dataset"], factor * etas[u["dataset"]])
        events.append(dict(unit=f'{u["dataset"]}-{u["unit"]}', accept=u["panel"]["accept"], harmful=hurt,
                           relative_harmful=relative_harm(u["geometry"])))
    m = len(events)
    k = sum(1 for e in events if e["accept"] and e["harmful"] is True)
    defined = sum(e["harmful"] is not None for e in events)
    k_rel = sum(1 for e in events if e["accept"] and e["relative_harmful"] is True)
    defined_rel = sum(e["relative_harmful"] is not None for e in events)
    authorized = [e for e in events if e["accept"]]
    declined = [e for e in events if not e["accept"]]
    return dict(
        units=m,
        authorize_and_harm=k,
        rate=k / m if m else None,
        upper95=clopper_pearson_upper(k, m),
        # Reported alongside: the same bound over units whose geometry is defined,
        # and the relative criterion of section 5 over units where it is defined.
        upper95_defined=clopper_pearson_upper(k, defined),
        authorize_and_relative_harm=k_rel,
        relative_units=defined_rel,
        relative_upper95=clopper_pearson_upper(k_rel, defined_rel),
        authorization_rate=len(authorized) / m if m else None,
        harm_given_authorize=(
            sum(e["harmful"] is True for e in authorized) / len(authorized) if authorized else None
        ),
        good_rejected=(
            sum(e["harmful"] is False for e in declined) / len(declined) if declined else None
        ),
        undefined_geometry=sum(e["harmful"] is None for e in events),
        events=events,
    )


def noise_check(units):
    """Section 5: double eta when the dev 90th percentile of |repeat Delta ATE| exceeds eta/2."""
    out = {}
    for dataset in ETA:
        noise = [
            abs(u["geometry"]["local_repeat"]["delta_ate"])
            for u in units
            if u["dataset"] == dataset and u["geometry"] and u["geometry"]["local_repeat"]["delta_ate"] is not None
        ]
        p90 = float(np.percentile(noise, 90)) if noise else None
        double = p90 is not None and p90 > ETA[dataset] / 2
        out[dataset] = dict(
            repeats=len(noise),
            p90_abs_delta_ate=p90,
            eta_sealed=ETA[dataset],
            eta=ETA[dataset] * (2 if double else 1),
            doubled=double,
        )
    return out


def calibration(units, etas):
    """Descriptive fixed-sequence calibration of the margin (theory, section 10)."""
    scenes = []
    for u in units:
        if u["geometry"] is None:
            continue
        declined = [e for e in EPS_GRID if not replay_panel(u["panel"], eps=round(3000 * e))["accept"]]
        scenes.append((max(declined) if declined else None, harmful(u["geometry"], u["dataset"], etas[u["dataset"]])))
    chosen, evidence = calibrate_margin(list(EPS_GRID), [(d, bool(h)) for d, h in scenes], 0.15, 0.05)
    return dict(
        scenes=len(scenes),
        chosen=chosen,
        evidence=[dict(e, p_value=float(e["p_value"])) for e in evidence],
    )


def analyse(units, etas, groups):
    base = {f'{u["dataset"]}-{u["unit"]}': replay_panel(u["panel"]) for u in units}
    for u in units:  # stored decisions must match the recomputation
        key = f'{u["dataset"]}-{u["unit"]}'
        if abs(base[key]["saving"] - u["panel"]["saving"]) > 1e-12 or base[key]["accept"] != u["panel"]["accept"]:
            raise RuntimeError(f"Stored panel of {key} does not reproduce")
    savings = {k: v["saving"] for k, v in base.items()}
    result = dict(p2=p2(list(savings.values())), per_unit=savings)
    by_group = defaultdict(list)
    for key, value in savings.items():
        by_group[groups.get(key, key)].append(value)
    sens = dict(
        place_groups=p2([float(np.mean(v)) for v in by_group.values()]),
        runs=p2([v["saving_runs"] for v in base.values()]),
        leave_out={
            ds: p2([s for k, s in savings.items() if not k.startswith(ds + "-")]) for ds in ETA
        },
    )
    for h in H_GRID:
        sens[f"h={h}"] = p2([replay_panel(u["panel"], h=h)["saving"] for u in units])
    sens[f"n={N_SENS}"] = p2([replay_panel(u["panel"], n=N_SENS, h=N_SENS // 4)["saving"] for u in units])
    for e in EPS_GRID:
        sens[f"eps={e}"] = p2([replay_panel(u["panel"], eps=round(3000 * e))["saving"] for u in units])
    result["p2_sensitivity"] = sens
    result["p1"] = {f"eta x{f}": p1(units, etas, f) for f in ETA_FACTORS}
    geo = [(base[f'{u["dataset"]}-{u["unit"]}']["proxy_difference"], u["geometry"]["transfer_vs_local"]["delta_ate"])
           for u in units if u["geometry"] and u["geometry"]["transfer_vs_local"]["delta_ate"] is not None]
    result["spearman_proxy_vs_delta_ate"] = (
        dict(units=len(geo), rho=float(stats.spearmanr(*zip(*geo)).statistic)) if len(geo) >= 3 else None
    )
    rules = {}
    for rule in RULES:
        ratio = []
        for u in units:
            spent = sum(u["panel"]["prices"][v] for v in u["panel"]["rules"][rule]["bought"])
            best = u["panel"]["hindsight_price"]
            ratio.append(spent / best if best else (1.0 if spent == 0 else None))
        seconds = [u["panel"]["rules"][rule]["seconds"] / u["panel"]["full"]["seconds"] for u in units]
        finite = [r for r in ratio if r is not None]
        rules[rule] = dict(
            mean_fraction_of_full=float(np.mean(seconds)) if seconds else None,
            mean_ratio_to_hindsight=float(np.mean(finite)) if finite else None,
            max_ratio_to_hindsight=float(np.max(finite)) if finite else None,
        )
    result["rules"] = rules
    result["coupling"] = dict(
        free=sum(u["panel"]["max_harm"] <= H for u in units),
        physical=sum(u["panel"]["diagonal_harm"] <= H for u in units),
        independent_mean=float(np.mean([u["panel"]["independent_harm"] for u in units])) if units else None,
        breaking_gamma=[u["panel"]["breaking_gamma"] for u in units],
        units=len(units),
    )
    result["coincidences"] = sum(u["coincidence"] for u in units)
    result["wall_seconds"] = dict(
        panel=sum(u["panel"]["full"]["seconds"] for u in units),
        search=sum(u["search"]["seconds"] for u in units),
    )
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("out", type=Path)
    p.add_argument("--phase", choices=("dev", "test"), required=True)
    p.add_argument("--dev", type=Path, default=Path("results/fase3"))
    p.add_argument("--partial", action="store_true",
                   help="analyse an incomplete folder; the output is marked provisional")
    a = p.parse_args()
    units = load(a.out)
    plan = read(UNITS)  # the sealed lottery, whatever the backend
    gaps = completeness(units, plan, a.phase) if units else dict(missing=["every unit"])
    if gaps and not a.partial:
        raise SystemExit(f"{a.out} does not match the sealed plan of the {a.phase} phase: {gaps}. "
                         "Use --partial for a provisional analysis.")
    groups = {f"kitti-{k}": f"kitti-{v}" for k, v in plan["kitti"]["groups"].items()}
    groups.update({f"tum-{k}": f"tum-{v}" for k, v in plan["tum"]["groups"].items()})
    if a.phase == "dev":
        noise = noise_check(units)
        etas = {ds: v["eta"] for ds, v in noise.items()}
        dump(a.out / "eta.json", noise)
    else:
        etas = {ds: v["eta"] for ds, v in read(a.dev / "eta.json").items()}
    result = analyse(units, etas, groups)
    result["eta"] = etas
    if a.phase == "dev":
        result["calibration"] = calibration(units, etas)
    if gaps:
        result["provisional"] = gaps
        print(f"PROVISIONAL: {gaps}")
    dump(a.out / "analysis.json", result)
    print(json.dumps(result["p2"], indent=1))


if __name__ == "__main__":
    main()

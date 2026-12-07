"""Exploratory diagnostics on the sealed panels of protocol v2 (no new replays).

Not preregistered. Written after the confirmatory analysis to answer the
internal referee reports of 7 December 2026. Every number is recomputed from the
sealed decisions and the stored replays; the optional ``--refs`` folder holds the
reference trajectories that the study already downloaded after sealing, and
their hashes are checked against the sealed receipts. Nothing here can change a
registered result.

1. **Saturation.** The stability loss of an atom is
   ``0.7 min(1, RMSE/d0) + 0.3 (1 - coverage)`` against the nominal replay of the
   same configuration. Once the aligned RMSE reaches ``d0`` the first term is at
   its cap and the loss no longer separates configurations by RMSE. For each
   panel we count, per arm, the atoms at that cap.
2. **Audit-window geometry** (with ``--refs``). The nominal replays of the audit
   window are compared with the reference, as the evaluation window is in the
   study, so that "the proxy does not predict trajectory error" can be told apart
   from "a certificate does not carry over to another window".
3. **Practical significance of the confirmatory saving.** Paired differences
   between the cut rule and the other exact rules, the saving by stratum
   (transfer or control pair), a bootstrap over place groups, other bootstrap
   intervals, and the hindsight optimum priced in measured seconds.
4. **Designs with more pending replays.** The stored atoms let us replay the
   cut rule on panels that replay only ``m`` atoms of each row before deciding.

    python -m experiments.phase4_diagnostics --data DATA --refs REFS
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from random import Random

import numpy as np
from scipy import stats

from pilot.common import aligned_rmse, dump
from prism import certificate, refutation, run_policy

from .phase3 import D0, Replays, poses
from .phase3_analysis import BOOT_RESAMPLES, BOOT_SEED, THRESHOLD
from .phase3_study import COVERAGE_DROP, EPS, H, K, N, ORDER_SEED, UNITS, atom_seed, compare
from .phase4_baselines import _costs

FOLDERS = dict(
    dev=dict(orb=Path("results/fase3"), open3d=Path("results/fase3/open3d")),
    test=dict(orb=Path("results/fase4"), open3d=Path("results/fase4/open3d")),
)
RULE_NAMES = ("cuts", "balance", "rounds", "cheapest", "random")
ATOM = 1000  # one atom in thousandths, the width of a pending interval


def read(path):
    return json.loads(Path(path).read_text())


def decisions(folder):
    return [read(p) for p in sorted(Path(folder, "decisions").glob("*.json"))]


def key(decision):
    return f'{decision["dataset"]}-{decision["unit"]}'


# ---------------------------------------------------------------- 1. saturation
def atom_parts(nominal, disturbed, d0):
    """``(loss, capped)`` for one atom, as ``experiments.phase3.proxy`` computes it.

    ``capped`` is true when the RMSE term is at its cap (RMSE >= d0) or the
    replay has no usable common support (the loss is then 1000)."""
    if nominal.get("failed") or disturbed.get("failed"):
        return 1000, True
    a, b = poses(nominal), poses(disturbed)
    ids = sorted(a.keys() & b.keys())
    q = len(ids) / len(nominal["poses_wc"])
    if len(ids) < 6:
        return 1000, True
    x, y = (np.array([d[i][:, 3] for i in ids]) for d in (a, b))
    rmse, _ = aligned_rmse(x, y)
    return round(1000 * (0.7 * min(1, rmse / d0) + 0.3 * (1 - q))), bool(rmse >= d0)


def saturation(decision, folder, backend):
    """Atoms at the RMSE cap per arm (out of N*K); checks every recomputed loss."""
    panel, dataset = decision["panel"], decision["dataset"]
    runner = Replays(dataset, Path(decision["unit"]), "unused", folder, backend=backend)
    cfgs = [panel["pair"][0]] * N + [panel["pair"][1]] * N
    nominal = {c: runner.stored("audit", c, -1) for c in panel["pair"]}
    capped = [0, 0]
    for r, c in enumerate(cfgs):
        for k in range(K):
            loss, cap = atom_parts(nominal[c], runner.stored("audit", c, atom_seed(r % N, k)), D0[dataset])
            if loss != panel["atoms"][r][k]:
                raise RuntimeError(f"{key(decision)}: atom {r},{k} does not reproduce ({loss} != {panel['atoms'][r][k]})")
            capped[r // N] += cap
    return dict(candidate=capped[0], incumbent=capped[1], atoms_per_arm=N * K)


# ---------------------------------------------------------------- 2. audit-window geometry
def audit_geometry(decision, folder, backend, refs, eta):
    """Nominal-vs-nominal comparison with the reference on the audit window."""
    panel, dataset, unit = decision["panel"], decision["dataset"], decision["unit"]
    receipt = read(Path(folder, "reference-receipt.json"))
    reference = Path(refs) / dataset / f"{unit}.txt"
    import hashlib

    if hashlib.sha256(reference.read_bytes()).hexdigest() != receipt["references_sha256"][key(decision)]:
        raise ValueError(f"{key(decision)}: reference hash mismatch")
    runner = Replays(dataset, Path(unit), "unused", folder, backend=backend)
    t, l = (runner.stored("audit", c, -1) for c in panel["pair"])
    out = compare(dataset, t, l, reference)
    d = out["delta_ate"]
    out["harmful"] = (
        (True if out["delta_coverage"] < -COVERAGE_DROP else None)
        if d is None
        else bool(d > eta[dataset] or out["delta_coverage"] < -COVERAGE_DROP)
    )
    return out


def spearman(pairs):
    """Spearman correlation with an approximate 95% interval (Fisher z, 1.06/sqrt(n-3))."""
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 4:
        return None
    rho = float(stats.spearmanr(*zip(*pairs)).statistic)
    z, se = np.arctanh(np.clip(rho, -0.999999, 0.999999)), 1.06 / np.sqrt(len(pairs) - 3)
    return dict(units=len(pairs), rho=rho, ci95=[float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))])


# ---------------------------------------------------------------- 3. practical significance
def bootstrap_mean(values, method="BCa", alternative="two-sided"):
    values = np.asarray(values, dtype=float)
    if len(values) < 3 or np.ptp(values) == 0:
        return None
    res = stats.bootstrap((values,), np.mean, n_resamples=BOOT_RESAMPLES, confidence_level=0.95,
                          method=method, alternative=alternative,
                          random_state=np.random.default_rng(BOOT_SEED))
    return [float(res.confidence_interval.low), float(res.confidence_interval.high)]


def rule_savings(decision):
    panel = decision["panel"]
    full = _costs(panel)[2]
    out = {rule: (full - panel["rules"][rule]["seconds"]) / full for rule in RULE_NAMES}
    if abs(out["cuts"] - panel["saving"]) > 1e-9:
        raise RuntimeError(f"{key(decision)}: saving does not reproduce")
    return out


def practical(units):
    """Exact rules against each other, by stratum, by place group and by bootstrap method."""
    savings = [rule_savings(d) for d in units]
    cuts = np.array([s["cuts"] for s in savings])
    rules = {}
    for rule in RULE_NAMES:
        values = np.array([s[rule] for s in savings])
        rules[rule] = dict(mean=float(values.mean()), lower95=bootstrap_mean(values, alternative="greater")[0])
        if rule != "cuts":
            diff = cuts - values
            rules[rule]["cuts_minus_rule"] = dict(mean=float(diff.mean()), ci95=bootstrap_mean(diff))
    control = np.array([bool(d["coincidence"]) for d in units])
    strata = {}
    for name, mask in (("transfer", ~control), ("control", control)):
        values = cuts[mask]
        lower = bootstrap_mean(values, alternative="greater")
        strata[name] = dict(units=int(mask.sum()), mean=float(values.mean()), lower95=None if lower is None else lower[0])
    strata["mann_whitney_p"] = float(stats.mannwhitneyu(cuts[~control], cuts[control]).pvalue)
    seconds = [_costs(d["panel"])[2] for d in units]
    return dict(
        units=len(units),
        rules=rules,
        strata=strata,
        cluster=cluster_bootstrap(units, cuts),
        methods={m: bootstrap_mean(cuts, method=m, alternative="greater")[0] for m in ("BCa", "percentile", "basic")},
        seconds=dict(
            full_mean=float(np.mean(seconds)),
            saved_mean=float(np.mean(cuts * np.array(seconds))),
            search_mean=float(np.mean([search_seconds(d) for d in units])),
        ),
    )


def search_seconds(decision):
    """Cold seconds of the BO search replays stored in the decision (both arms)."""
    return float(decision["search"]["seconds"])


def cluster_bootstrap(units, values):
    """Percentile lower bound of the unit-weighted mean, resampling place groups."""
    plan = read(UNITS)
    group_of = {f"{ds}-{k}": f"{ds}-{v}" for ds in ("kitti", "tum") for k, v in plan[ds]["groups"].items()}
    groups = defaultdict(list)
    for d, v in zip(units, values):
        groups[group_of.get(key(d), key(d))].append(v)
    members = list(groups.values())
    rng = np.random.default_rng(BOOT_SEED)
    means = []
    for _ in range(BOOT_RESAMPLES):
        pick = rng.integers(0, len(members), len(members))
        sample = [x for i in pick for x in members[i]]
        means.append(np.mean(sample))
    return dict(groups=len(members), lower95=float(np.quantile(means, 0.05)))


def hindsight_seconds(decision):
    """Hindsight optimum priced by the measured seconds of each pending replay."""
    panel = decision["panel"]
    secs = [s[K - 1] for s in panel["atom_seconds"]]
    find = certificate if panel["accept"] else refutation
    found = find(panel["bounds"], panel["totals"], EPS, H, secs)
    _, mandatory, full = _costs(panel)
    return (full - mandatory - sum(secs[v] for v in found[1])) / full


# ---------------------------------------------------------------- 4. other designs
def design(decision, mandatory_atoms):
    """Cut rule on the same rows when only ``mandatory_atoms`` atoms are replayed first.

    The pending atoms of a row are bought together, at the visible price of
    their mean mandatory seconds. Returns the saving over the full panel and the
    share of the full cost that the pending replays represent (the ceiling)."""
    panel = decision["panel"]
    m = mandatory_atoms
    atoms, secs = panel["atoms"], panel["atom_seconds"]
    cfgs = [panel["pair"][0]] * N + [panel["pair"][1]] * N
    nominal = sum(panel["nominal_seconds"].values())
    known = [sum(a[:m]) for a in atoms]
    bounds = [(k, k + (K - m) * ATOM) for k in known]
    totals = [sum(a) for a in atoms]
    if m:
        by_cfg = {c: np.mean([s[j] for s, cc in zip(secs, cfgs) if cc == c for j in range(m)]) for c in set(cfgs)}
        prices = [float((K - m) * by_cfg[c]) for c in cfgs]
    else:
        prices = [1.0] * len(cfgs)
    order = list(range(2 * N))
    Random(ORDER_SEED).shuffle(order)
    full = nominal + sum(map(sum, secs))
    mandatory = nominal + sum(sum(s[:m]) for s in secs)
    out = {}
    for rule, kwargs in (("cuts", dict(rule="cuts")), ("random", dict(rule="order", order=order))):
        res = run_policy(bounds, lambda i: totals[i], eps=EPS, h=H, prices=prices, **kwargs)
        if res["accept"] != panel["accept"]:
            raise RuntimeError(f"{key(decision)}: design m={m} changes the decision")
        bought = [t["vertex"] for t in res["trace"]]
        out[rule] = (full - mandatory - sum(sum(secs[v][m:]) for v in bought)) / full
    out["ceiling"] = (full - mandatory) / full
    return out


# ---------------------------------------------------------------- driver
def analyse(phase, backend, folder, refs=None, with_saturation=True):
    units = decisions(folder)
    analysis = read(Path(folder, "analysis.json"))
    eta = analysis["eta"]
    events = {e["unit"]: e for e in analysis["p1"]["eta x1.0"]["events"]}
    rows = []
    for d in units:
        k, panel = key(d), d["panel"]
        row = dict(
            unit=k,
            accept=panel["accept"],
            control=bool(d["coincidence"]),
            saving=panel["saving"],
            proxy_difference=(sum(panel["totals"][:N]) - sum(panel["totals"][N:])) / (N * K * 1000),
            hindsight_seconds=hindsight_seconds(d),
            designs={str(m): design(d, m) for m in range(K)},
        )
        if with_saturation:
            row["saturation"] = saturation(d, folder, backend)
        if k in events:
            ev = events[k]
            geometry = read(Path(folder, "geometry", f"{k}.json"))["transfer_vs_local"]
            row["evaluation"] = dict(harmful=ev["harmful"], delta_ate=geometry["delta_ate"])
            if refs is not None:
                row["audit_window"] = audit_geometry(d, folder, backend, refs, eta)
        rows.append(row)
    result = dict(units=rows, summary=summarize(rows, eta), eta=eta)
    if phase == "test":
        result["practical"] = practical(units)
    return result


def summarize(rows, eta):
    out = dict(units=len(rows))
    out["hindsight_seconds_mean"] = float(np.mean([r["hindsight_seconds"] for r in rows]))
    out["designs"] = {
        m: {k: float(np.mean([r["designs"][m][k] for r in rows])) for k in ("cuts", "random", "ceiling")}
        for m in rows[0]["designs"]
    }
    if "saturation" in rows[0]:
        sat = [r["saturation"] for r in rows]
        full = N * K
        out["saturation"] = dict(
            any_arm_full=sum(max(s["candidate"], s["incumbent"]) == full for s in sat),
            any_arm_half=sum(max(s["candidate"], s["incumbent"]) >= full / 2 for s in sat),
            authorized_any_arm_half=sum(max(s["candidate"], s["incumbent"]) >= full / 2
                                        for s, r in zip(sat, rows) if r["accept"]),
            authorized=sum(r["accept"] for r in rows),
            authorized_harmful=[r["unit"] for r in rows if r["accept"] and r.get("evaluation", {}).get("harmful")],
            authorized_harmful_saturated=sum(
                max(r["saturation"]["candidate"], r["saturation"]["incumbent"]) >= full / 2
                for r in rows if r["accept"] and r.get("evaluation", {}).get("harmful")
            ),
        )
    defined = [r for r in rows if r.get("evaluation", {}).get("delta_ate") is not None]
    if defined:
        out["evaluation_defined"] = len(defined)
        out["evaluation_within_eta"] = sum(
            abs(r["evaluation"]["delta_ate"]) <= eta[r["unit"].split("-", 1)[0]] for r in defined)
    geo = [r for r in rows if "audit_window" in r]
    if geo:
        audit = [r["audit_window"]["delta_ate"] for r in geo]
        evaluation = [r["evaluation"]["delta_ate"] for r in geo]
        out["audit_window"] = dict(
            units=len(geo),
            harmful=sum(bool(r["audit_window"]["harmful"]) for r in geo),
            authorized_harmful=sum(bool(r["audit_window"]["harmful"]) for r in geo if r["accept"]),
            spearman_proxy_audit=spearman(zip([r["proxy_difference"] for r in geo], audit)),
            spearman_proxy_evaluation=spearman(zip([r["proxy_difference"] for r in geo], evaluation)),
            spearman_audit_evaluation=spearman(zip(audit, evaluation)),
        )
    return out


def tex_macros(result):
    """Letters-only LaTeX macros (prefix ``diag``)."""
    t, p = result["test"]["orb"], result["test"]["orb"]["practical"]
    so, sd = result["test"]["orb"]["summary"], result["test"]["open3d"]["summary"]

    def pct(x, digits=1):
        return f"{100 * x:.{digits}f}"

    def rho(s):
        return f'{s["rho"]:.2f}'.replace("-", "\\ensuremath{-}")

    values = {}
    for rule in RULE_NAMES:
        r, name = p["rules"][rule], rule.capitalize()
        values[f"{name}Mean"] = pct(r["mean"])
        values[f"{name}Lower"] = pct(r["lower95"], 2)
        if rule != "cuts":
            values[f"{name}Diff"] = pct(r["cuts_minus_rule"]["mean"])
            values[f"{name}DiffLow"] = pct(r["cuts_minus_rule"]["ci95"][0]).replace("-", "\\ensuremath{-}")
            values[f"{name}DiffHigh"] = pct(r["cuts_minus_rule"]["ci95"][1])
    dense = result["test"]["open3d"]["practical"]["rules"]["random"]["cuts_minus_rule"]
    values.update(
        DenseRandomDiff=pct(dense["mean"]).replace("-", "\\ensuremath{-}"),
        DenseRandomDiffLow=pct(dense["ci95"][0]).replace("-", "\\ensuremath{-}"),
        DenseRandomDiffHigh=pct(dense["ci95"][1]).replace("-", "\\ensuremath{-}"),
        TransferUnits=str(p["strata"]["transfer"]["units"]),
        TransferMean=pct(p["strata"]["transfer"]["mean"]),
        TransferLower=pct(p["strata"]["transfer"]["lower95"], 2),
        ControlUnits=str(p["strata"]["control"]["units"]),
        ControlMean=pct(p["strata"]["control"]["mean"]),
        ControlLower=pct(p["strata"]["control"]["lower95"], 2),
        StrataP=f'{p["strata"]["mann_whitney_p"]:.2f}',
        ClusterGroups=str(p["cluster"]["groups"]),
        ClusterLower=pct(p["cluster"]["lower95"], 2),
        PercentileLower=pct(p["methods"]["percentile"], 2),
        BasicLower=pct(p["methods"]["basic"], 2),
        FullMinutes=f'{p["seconds"]["full_mean"] / 60:.1f}',
        SavedSeconds=f'{p["seconds"]["saved_mean"]:.0f}',
        HindSeconds=pct(so["hindsight_seconds_mean"]),
        DesignOneCuts=pct(so["designs"]["1"]["cuts"]),
        DesignOneRandom=pct(so["designs"]["1"]["random"]),
        DesignOneCeiling=pct(so["designs"]["1"]["ceiling"]),
        DesignZeroCuts=pct(so["designs"]["0"]["cuts"]),
        DesignZeroRandom=pct(so["designs"]["0"]["random"]),
        DesignZeroCeiling=pct(so["designs"]["0"]["ceiling"]),
        EvalDefined=str(so["evaluation_defined"]),
        EvalWithinEta=str(so["evaluation_within_eta"]),
        SatAuthorized=str(so["saturation"]["authorized"]),
        SatAuthorizedHalf=str(so["saturation"]["authorized_any_arm_half"]),
        SatPanelsHalf=str(so["saturation"]["any_arm_half"]),
        DenseSatAuthorized=str(sd["saturation"]["authorized"]),
        DenseSatAuthorizedHalf=str(sd["saturation"]["authorized_any_arm_half"]),
    )
    values["SearchSeconds"] = f'{p["seconds"]["search_mean"]:.0f}'
    aw = so.get("audit_window")
    if aw:
        values.update(
            AuditUnits=str(aw["units"]),
            AuditHarmful=str(aw["harmful"]),
            AuditAuthHarmful=str(aw["authorized_harmful"]),
            AuditRhoProxy=rho(aw["spearman_proxy_audit"]),
            AuditRhoProxyLow=rho(dict(rho=aw["spearman_proxy_audit"]["ci95"][0])),
            AuditRhoProxyHigh=rho(dict(rho=aw["spearman_proxy_audit"]["ci95"][1])),
            AuditRhoWindows=rho(aw["spearman_audit_evaluation"]),
            EvalRhoUnits=str(aw["spearman_proxy_evaluation"]["units"]),
            EvalRhoLow=rho(dict(rho=aw["spearman_proxy_evaluation"]["ci95"][0])),
            EvalRhoHigh=rho(dict(rho=aw["spearman_proxy_evaluation"]["ci95"][1])),
        )
    dw = sd.get("audit_window")
    if dw:
        values.update(
            DenseAuditUnits=str(dw["units"]),
            DenseAuditHarmful=str(dw["harmful"]),
            DenseAuditAuthHarmful=str(dw["authorized_harmful"]),
        )
    vw = result["dev"]["open3d"]["summary"].get("audit_window")
    if vw:
        s = vw["spearman_proxy_audit"]
        values.update(
            DevDenseAuditUnits=str(s["units"]),
            DevDenseAuditRho=rho(s),
            DevDenseAuditRhoLow=rho(dict(rho=s["ci95"][0])),
            DevDenseAuditRhoHigh=rho(dict(rho=s["ci95"][1])),
        )
    header = "% Generated by experiments.phase4_diagnostics from the sealed panels; do not edit.\n"
    return header + "".join(f"\\newcommand{{\\diag{k}}}{{{v}}}\n" for k, v in sorted(values.items()))


SCATTER_CLIP = 3.0  # |dATE| / eta beyond this is drawn on the frame and labelled


def scatter_tex(result):
    """pgfplots body of Figure fig:proxy: proxy difference vs dATE / eta (ORB-SLAM3 test).

    Defines one macro per window (\\proxypointsAudit, \\proxypointsEvaluation) to be
    used inside an axis. A panel is "saturated" when at least half of the atoms of
    one arm sit at the RMSE cap. Values beyond SCATTER_CLIP are drawn on the frame
    and labelled; a unit harmful through coverage, whose ATE is undefined, too.
    """
    t = result["test"]["orb"]
    half = N * K / 2
    lines = ["% Generated by experiments.phase4_diagnostics from the sealed panels; do not edit."]
    for window, field in (("audit", "audit_window"), ("evaluation", "evaluation")):
        groups = dict(authorized=[], declined=[], saturated=[])
        labels = []
        for r in t["units"]:
            geo = r.get(field)
            if geo is None:
                continue
            x = r["proxy_difference"]
            if geo["delta_ate"] is None:
                if not geo["harmful"]:
                    continue
                y, label = SCATTER_CLIP, "lost tracking"
            else:
                y = geo["delta_ate"] / t["eta"][r["unit"].split("-", 1)[0]]
                label = None
                if abs(y) > SCATTER_CLIP:
                    label = f"${y:+.0f}\\eta$".replace("-", "-")
                    y = SCATTER_CLIP if y > 0 else -SCATTER_CLIP
            point = f"({x:.4f},{y:.3f})"
            groups["authorized" if r["accept"] else "declined"].append(point)
            s = r["saturation"]
            if max(s["candidate"], s["incumbent"]) >= half:
                groups["saturated"].append(point)
            if label:
                labels.append(f"\\node[anchor=west, font=\\scriptsize, inner sep=1pt, xshift=4pt] "
                              f"at (axis cs:{x:.4f},{y:.3f}) {{{label}}};")
        body = [f"\\addplot[{g}] coordinates {{{' '.join(pts)}}};" for g, pts in groups.items() if pts]
        lines.append(f"\\newcommand{{\\proxypoints{window.capitalize()}}}{{%")
        lines += ["  " + b for b in body + labels]
        lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--refs", type=Path, help="root with dev/ and test/ reference folders (optional)")
    p.add_argument("--out", type=Path, default=Path("results/fase4/diagnostics.json"))
    p.add_argument("--tex", type=Path, default=Path("paper/generated/diagnostics-macros.tex"))
    a = p.parse_args()
    result = dict(note="Exploratory, not preregistered; recomputed from the sealed panels and stored replays")
    for phase, backends in FOLDERS.items():
        refs = None if a.refs is None else a.refs / phase
        result[phase] = {name: analyse(phase, name, folder, refs) for name, folder in backends.items()}
    dump(a.out, result)
    a.tex.write_text(tex_macros(result))
    a.tex.with_name("diagnostics-scatter.tex").write_text(scatter_tex(result))
    print(json.dumps({ph: {b: v["summary"] for b, v in result[ph].items()} for ph in FOLDERS}, indent=1))
    print(json.dumps({b: v["practical"] for b, v in result["test"].items()}, indent=1))


if __name__ == "__main__":
    main()

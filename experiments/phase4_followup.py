"""Exploratory follow-ups to the external review of 8 December 2026 (no new replays).

Not preregistered. Computed after the confirmatory analysis, the diagnostics
(``phase4_diagnostics``) and decision D8 (``phase4_geometric``), from the sealed
panels, the stored replays and the references downloaded after sealing. Nothing
here can change a registered result.

1. **Saturation by cause.** An atom of the registered loss carries no
   information on the size of the drift either because its RMSE term is at the
   cap (RMSE >= d0) or because the replay has no usable support (failed, or fewer
   than six frames shared with the nominal replay). The diagnostics count both
   as "capped"; here they are counted apart.
2. **Online saturation guard.** The guard of the paper withholds an
   authorization when at least half of the atoms of either arm (12 of 24) are
   capped. An audit that stops early has not seen every atom. With ``s`` capped
   atoms seen and ``u`` atoms pending in an arm, the guard fires when ``s >= 12``
   and cannot fire when ``s + u < 12``; in between, the pending atoms of that arm
   are bought, cheapest visible price first, until one of the two holds. The
   decisions are therefore those of the guard on the full panel; what this
   measures is the extra cost. It is applied to the registered loss and to the
   geometric loss of D8 (scale D).
3. **Causes of the maximal geometric loss (D8).** An atom without an ATE gets
   loss 1000: the replay failed, tracked fewer than six frames, or tracked enough
   frames but fewer than six of them have a reference. Counted apart, with the
   atoms whose ATE reaches the cap D.
4. **Random order over many permutations.** The registered comparator is one
   fixed random order. Here each unit's random saving is the mean over 512
   seeded permutations, for the registered and the geometric loss, with a paired
   BCa interval of cuts minus random over units.
5. **Latency with p workers.** From the measured seconds of every replay, with
   longest-first list scheduling and no contention: the full panel runs all 50
   replays on p workers; the cut rule runs the 34 mandatory replays on p
   workers and then buys its optional replays one after another, because each
   choice depends on the last answer. With p = 1 this is the registered saving.

    python -m experiments.phase4_followup --refs REFS
"""

import argparse
import json
from pathlib import Path
from random import Random

import numpy as np

from pilot.common import aligned_rmse, dump
from prism import max_harm, run_policy

from .phase3 import D0, Replays, poses
from .phase3_study import EPS, H, K, N, WIDTH, _positions, atom_seed
from .phase4_diagnostics import FOLDERS, bootstrap_mean, decisions, key, read
from .phase4_geometric import geometric_loss, scale

PERMUTATIONS, PERMUTATION_SEED = 512, 20261208
WORKERS = (1, 2, 4, 8)
HALF = N * K // 2  # capped atoms in one arm that fire the guard
NAMES = {1: "One", 2: "Two", 4: "Four", 8: "Eight"}


# ---------------------------------------------------------------- atoms
def proxy_atom(nominal, disturbed, d0):
    """``(loss, cause)`` as ``experiments.phase3.proxy``; cause is ok, cap or support."""
    if nominal.get("failed") or disturbed.get("failed"):
        return 1000, "support"
    a, b = poses(nominal), poses(disturbed)
    ids = sorted(a.keys() & b.keys())
    if len(ids) < 6:
        return 1000, "support"
    q = len(ids) / len(nominal["poses_wc"])
    x, y = (np.array([d[i][:, 3] for i in ids]) for d in (a, b))
    rmse, _ = aligned_rmse(x, y)
    return round(1000 * (0.7 * min(1, rmse / d0) + 0.3 * (1 - q))), ("cap" if rmse >= d0 else "ok")


def geometric_atom(record, dataset, reference, d):
    """``(loss, cause)`` of the D8 loss; cause is ok, cap, failed, few_poses or no_reference."""
    if record.get("failed"):
        return 1000, "failed"
    tracked = poses(record)
    q = len(tracked) / (len(record["poses_wc"]) or 1)
    points = _positions(record, dataset, reference)
    if len(points) < 6:
        return 1000, ("few_poses" if len(tracked) < 6 else "no_reference")
    ids = sorted(points)
    ate, _ = aligned_rmse(np.array([points[i][0] for i in ids]), np.array([points[i][1] for i in ids]))
    return geometric_loss(ate, q, d), ("cap" if ate >= d else "ok")


def unit_atoms(decision, folder, backend, reference, d):
    """Losses and causes of both losses for the 2N x K audit atoms of a sealed panel."""
    panel, dataset = decision["panel"], decision["dataset"]
    runner = Replays(dataset, Path(decision["unit"]), "unused", folder, backend=backend)
    cfgs = [panel["pair"][0]] * N + [panel["pair"][1]] * N
    nominal = {c: runner.stored("audit", c, -1) for c in panel["pair"]}
    proxy, geo = [], []
    for r, c in enumerate(cfgs):
        prow, grow = [], []
        for k in range(K):
            record = runner.stored("audit", c, atom_seed(r % N, k))
            loss, cause = proxy_atom(nominal[c], record, D0[dataset])
            if loss != panel["atoms"][r][k]:
                raise RuntimeError(f"{key(decision)}: atom {r},{k} does not reproduce")
            prow.append((loss, cause))
            grow.append(geometric_atom(record, dataset, reference, d) if reference else None)
        proxy.append(prow)
        geo.append(grow)
    return proxy, (geo if reference else None)


# ---------------------------------------------------------------- panels
def cut_audit(panel, atoms):
    """Cut rule on the sealed panel with the given atom losses: decision and rows bought."""
    bounds = [(sum(a[: K - 1]), sum(a[: K - 1]) + WIDTH) for a in atoms]
    totals = [sum(a) for a in atoms]
    res = run_policy(bounds, lambda i: totals[i], eps=EPS, h=H, prices=panel["prices"], rule="cuts")
    if res["accept"] != (max_harm(totals[:N], totals[N:], EPS) <= H):
        raise RuntimeError("cut rule does not reproduce the full-panel decision")
    return res["accept"], [t["vertex"] for t in res["trace"]], bounds, totals


def costs(panel):
    secs = panel["atom_seconds"]
    mandatory = sum(panel["nominal_seconds"].values()) + sum(sum(s[: K - 1]) for s in secs)
    return mandatory, mandatory + sum(s[K - 1] for s in secs)


def saving(panel, bought):
    mandatory, full = costs(panel)
    return (full - mandatory - sum(panel["atom_seconds"][v][K - 1] for v in bought)) / full


def random_saving(panel, bounds, totals):
    """Mean saving of the order rule over the seeded permutations."""
    out = []
    for j in range(PERMUTATIONS):
        order = list(range(2 * N))
        Random(PERMUTATION_SEED + j).shuffle(order)
        res = run_policy(bounds, lambda i: totals[i], eps=EPS, h=H, prices=panel["prices"], rule="order", order=order)
        out.append(saving(panel, [t["vertex"] for t in res["trace"]]))
    return float(np.mean(out))


def guard(panel, capped, bought):
    """Online saturation guard on an authorized panel: ``(fires, extra rows bought)``."""
    bought = set(bought)
    state = []
    for arm in (0, 1):
        rows = range(arm * N, (arm + 1) * N)
        seen = sum(capped[r][k] for r in rows for k in range(K - 1)) + sum(capped[r][K - 1] for r in rows if r in bought)
        pending = sorted((r for r in rows if r not in bought), key=lambda r: (panel["prices"][r], r))
        state.append([seen, pending])
    if any(seen >= HALF for seen, _ in state):
        return True, []
    extra = []
    for seen, pending in state:
        while seen < HALF <= seen + len(pending):
            r = pending.pop(0)
            extra.append(r)
            seen += capped[r][K - 1]
        if seen >= HALF:
            return True, extra
    return False, extra


def offline_guard(capped):
    return any(sum(capped[r][k] for r in range(a * N, (a + 1) * N) for k in range(K)) >= HALF for a in (0, 1))


def makespan(durations, workers):
    loads = [0.0] * workers
    for d in sorted(durations, reverse=True):
        i = loads.index(min(loads))
        loads[i] += d
    return max(loads)


def latency(panel, bought):
    """Latency saving of the sequential cut rule over the full panel, per number of workers."""
    secs = panel["atom_seconds"]
    nominal = list(panel["nominal_seconds"].values())
    mandatory = nominal + [s[k] for s in secs for k in range(K - 1)]
    full = mandatory + [s[K - 1] for s in secs]
    sequential = sum(secs[v][K - 1] for v in bought)
    return {str(p): 1 - (makespan(mandatory, p) + sequential) / makespan(full, p) for p in WORKERS}


# ---------------------------------------------------------------- driver
def unit_row(decision, folder, backend, refs, eta, events, audit_harm):
    k, panel, dataset = key(decision), decision["panel"], decision["dataset"]
    reference = Path(refs) / dataset / f'{decision["unit"]}.txt' if k in events else None
    d = scale(eta[dataset])
    proxy, geo = unit_atoms(decision, folder, backend, reference, d)
    accept, bought, bounds, totals = cut_audit(panel, [[loss for loss, _ in row] for row in proxy])
    if accept != panel["accept"] or bought != panel["rules"]["cuts"]["bought"]:
        raise RuntimeError(f"{k}: the sealed cut audit does not reproduce")
    capped = [[cause != "ok" for _, cause in row] for row in proxy]
    row = dict(
        unit=k,
        evaluation_harmful=events[k]["harmful"] if k in events else None,
        audit_harmful=audit_harm.get(k),
        proxy=dict(
            accept=accept,
            cuts_saving=saving(panel, bought),
            random_saving=random_saving(panel, bounds, totals),
            causes={c: sum(cause == c for row in proxy for _, cause in row) for c in ("cap", "support")},
            latency=latency(panel, bought),
        ),
    )
    if accept:
        fires, extra = guard(panel, capped, bought)
        if fires != offline_guard(capped):
            raise RuntimeError(f"{k}: online and offline guards disagree")
        row["proxy"]["guard"] = dict(fires=fires, extra=len(extra),
                                     extra_seconds=sum(panel["atom_seconds"][r][K - 1] for r in extra),
                                     saving=saving(panel, bought + extra))
    if geo is not None:
        gaccept, gbought, gbounds, gtotals = cut_audit(panel, [[loss for loss, _ in row] for row in geo])
        gcapped = [[cause != "ok" for _, cause in row] for row in geo]
        row["geometric"] = dict(
            accept=gaccept,
            cuts_saving=saving(panel, gbought),
            random_saving=random_saving(panel, gbounds, gtotals),
            causes={c: sum(cause == c for row in geo for _, cause in row)
                    for c in ("cap", "failed", "few_poses", "no_reference")},
            # Every atom of both arms at loss 1000: the panel compares two ceilings.
            all_maximal=all(loss == 1000 for row in geo for loss, _ in row),
        )
        if gaccept:
            fires, extra = guard(panel, gcapped, gbought)
            if fires != offline_guard(gcapped):
                raise RuntimeError(f"{k}: online and offline guards disagree (geometric)")
            row["geometric"]["guard"] = dict(fires=fires, extra=len(extra),
                                             saving=saving(panel, gbought + extra))
    return row


def summarize(rows, loss, harm_field):
    rows = [r for r in rows if loss in r]
    if not rows:
        return None
    x = [r[loss] for r in rows]
    cuts = np.array([v["cuts_saving"] for v in x])
    rand = np.array([v["random_saving"] for v in x])
    authorized = [r for r in rows if r[loss]["accept"]]
    fired = [r for r in authorized if r[loss]["guard"]["fires"]]
    guarded = np.array([v["guard"]["saving"] if v["accept"] else v["cuts_saving"] for v in x])
    out = dict(
        units=len(rows),
        cuts_saving=float(cuts.mean()),
        random_saving_mean_order=float(rand.mean()),
        cuts_minus_random=float((cuts - rand).mean()),
        cuts_minus_random_ci95=bootstrap_mean(cuts - rand),
        causes={c: int(sum(v["causes"][c] for v in x)) for c in x[0]["causes"]},
        atoms=2 * N * K * len(rows),
        authorized=len(authorized),
        guard=dict(
            withheld=[r["unit"] for r in fired],
            withheld_harmful=[r["unit"] for r in fired if r[harm_field]],
            authorized_harmful_left=[r["unit"] for r in authorized if r[harm_field] and not r[loss]["guard"]["fires"]],
            panels_with_extra=sum(r[loss]["guard"]["extra"] > 0 for r in authorized),
            extra_atoms=int(sum(r[loss]["guard"]["extra"] for r in authorized)),
            saving=float(guarded.mean()),
        ),
    )
    if "all_maximal" in x[0]:
        out["all_maximal"] = [r["unit"] for r in rows if r[loss]["all_maximal"]]
    if "latency" in x[0]:
        out["latency"] = {p: float(np.mean([v["latency"][p] for v in x])) for p in x[0]["latency"]}
    return out


def analyse(folder, backend, refs, diagnostics):
    analysis = read(Path(folder, "analysis.json"))
    eta = analysis["eta"]
    events = {e["unit"]: e for e in analysis["p1"]["eta x1.0"]["events"]}
    audit_harm = {r["unit"]: r["audit_window"]["harmful"] for r in diagnostics["units"] if "audit_window" in r}
    rows = [unit_row(d, folder, backend, refs, eta, events, audit_harm) for d in decisions(folder)]
    return dict(
        units=rows,
        proxy=summarize(rows, "proxy", "evaluation_harmful"),
        proxy_audit_window=summarize([r for r in rows if r["audit_harmful"] is not None], "proxy", "audit_harmful"),
        proxy_geometric_units=summarize([r for r in rows if "geometric" in r], "proxy", "evaluation_harmful"),
        geometric=summarize(rows, "geometric", "audit_harmful"),
        geometric_evaluation_window=summarize(rows, "geometric", "evaluation_harmful"),
    )


# ---------------------------------------------------------------- paper
def tex_macros(result):
    """Letters-only LaTeX macros (prefix ``fu``)."""
    def pct(x):
        return f"{100 * x:.1f}".replace("-", "\\ensuremath{-}")

    def ci(pair):
        return ", ".join(pct(v) for v in pair)

    values = dict(Permutations=str(result["permutations"]))
    for backend, tag in (("orb", "Orb"), ("open3d", "Dense")):
        t = result["test"][backend]
        p, g = t["proxy"], t["geometric"]
        values.update({
            f"{tag}CapAtoms": str(p["causes"]["cap"]),
            f"{tag}SupportAtoms": str(p["causes"]["support"]),
            f"{tag}Atoms": str(p["atoms"]),
            f"{tag}RandomMean": pct(p["random_saving_mean_order"]),
            f"{tag}CutsMinusRandom": pct(p["cuts_minus_random"]),
            f"{tag}CutsMinusRandomCi": ci(p["cuts_minus_random_ci95"]),
            f"{tag}GuardAuthorized": str(p["authorized"]),
            f"{tag}GuardWithheld": str(len(p["guard"]["withheld"])),
            f"{tag}GuardWithheldHarmful": str(len(p["guard"]["withheld_harmful"])),
            f"{tag}GuardExtraPanels": str(p["guard"]["panels_with_extra"]),
            f"{tag}GuardExtraAtoms": str(p["guard"]["extra_atoms"]),
            f"{tag}GuardSaving": pct(p["guard"]["saving"]),
            f"{tag}GeoRandomMean": pct(g["random_saving_mean_order"]),
            f"{tag}SameProxyCutsMinusRandom": pct(t["proxy_geometric_units"]["cuts_minus_random"]),
            f"{tag}SameProxyCutsMinusRandomCi": ci(t["proxy_geometric_units"]["cuts_minus_random_ci95"]),
            f"{tag}GeoCutsMinusRandom": pct(g["cuts_minus_random"]),
            f"{tag}GeoCutsMinusRandomCi": ci(g["cuts_minus_random_ci95"]),
            f"{tag}GeoAtoms": str(g["atoms"]),
            f"{tag}GeoCapAtoms": str(g["causes"]["cap"]),
            f"{tag}GeoFailedAtoms": str(g["causes"]["failed"]),
            f"{tag}GeoFewPosesAtoms": str(g["causes"]["few_poses"]),
            f"{tag}GeoNoReferenceAtoms": str(g["causes"]["no_reference"]),
            f"{tag}GeoGuardWithheld": str(len(g["guard"]["withheld"])),
            f"{tag}GeoGuardWithheldHarmful": str(len(g["guard"]["withheld_harmful"])),
            f"{tag}GeoGuardHarmfulLeft": str(len(g["guard"]["authorized_harmful_left"])),
            f"{tag}GeoGuardExtraAtoms": str(g["guard"]["extra_atoms"]),
            f"{tag}GeoEvalGuardHarmfulLeft": str(len(t["geometric_evaluation_window"]["guard"]["authorized_harmful_left"])),
            f"{tag}GeoGuardSaving": pct(g["guard"]["saving"]),
        })
        for workers, value in p["latency"].items():
            values[f"{tag}Latency{NAMES[int(workers)]}"] = pct(value)
    d = result["dev"]["orb"]["geometric"]
    values.update(DevOrbGeoCutsMinusRandom=pct(d["cuts_minus_random"]),
                  DevOrbGeoCutsMinusRandomCi=ci(d["cuts_minus_random_ci95"]),
                  DevOrbGeoAllMaximal=str(len(d["all_maximal"])),
                  DevOrbCapAtoms=str(result["dev"]["orb"]["proxy"]["causes"]["cap"]),
                  DevOrbSupportAtoms=str(result["dev"]["orb"]["proxy"]["causes"]["support"]),
                  DevOrbAtoms=str(result["dev"]["orb"]["proxy"]["atoms"]))
    header = "% Generated by experiments.phase4_followup from the sealed panels; do not edit.\n"
    return header + "".join(f"\\newcommand{{\\fu{k}}}{{{v}}}\n" for k, v in sorted(values.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--refs", type=Path, required=True, help="root with dev/ and test/ reference folders")
    p.add_argument("--diagnostics", type=Path, default=Path("results/fase4/diagnostics.json"))
    p.add_argument("--out", type=Path, default=Path("results/fase4/followup.json"))
    p.add_argument("--tex", type=Path, default=Path("paper/generated/followup-macros.tex"))
    a = p.parse_args()
    diagnostics = read(a.diagnostics)
    result = dict(
        note="Exploratory, not preregistered; follow-ups to the external review of 8 December 2026, "
             "recomputed from the sealed panels, the stored replays and the references",
        permutations=PERMUTATIONS, permutation_seed=PERMUTATION_SEED, workers=list(WORKERS),
    )
    for phase, backends in FOLDERS.items():
        result[phase] = {name: analyse(folder, name, a.refs / phase, diagnostics[phase][name])
                         for name, folder in backends.items()}
    dump(a.out, result)
    a.tex.write_text(tex_macros(result))
    keep = ("proxy", "proxy_audit_window", "geometric", "geometric_evaluation_window")
    print(json.dumps({ph: {b: {k: v[k] for k in keep} for b, v in result[ph].items()} for ph in FOLDERS}, indent=1))


if __name__ == "__main__":
    main()

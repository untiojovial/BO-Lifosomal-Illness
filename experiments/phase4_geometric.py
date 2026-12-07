"""Exploratory reanalysis of the sealed panels with a geometric loss (decision D8).

Not preregistered. The analysis was specified in docs/decisiones.md (D8, commit
84925fb) after the confirmatory analysis but before any per-atom ATE was
computed. No new replay is run and no registered result can change.

The registered loss of an atom compares a perturbed replay with the nominal
replay of the same configuration. Here the same perturbed replay is compared
with the reference trajectory instead:

    loss = 0.7 min(1, ATE / D) + 0.3 (1 - q),   D = 0.7 eta / 0.03,

with the ATE computed as in ``phase3_study.compare`` (rigid alignment without
scale on the frames with a pose and a reference) and ``q`` the fraction of the
window's frames with a pose. The scale makes the registered margin of 0.03 per
atom worth ``eta`` of ATE while the ATE term is below its cap. D/2 and 2D are
the sensitivity scales fixed in D8. The panel, the rules, the visible prices
and the measured seconds are those of the sealed decision; only the atom losses
change. Each panel is first re-audited with its sealed atoms, which must
reproduce the sealed decision and saving.

    python -m experiments.phase4_geometric --refs REFS
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import stats

from pilot.common import aligned_rmse, dump
from prism import max_harm, run_policy

from .phase3 import Replays, poses
from .phase3_study import EPS, H, K, N, WIDTH, _positions, atom_seed
from .phase4_diagnostics import FOLDERS, audit_geometry, bootstrap_mean, decisions, key, read, spearman

MARGIN = 0.03  # registered epsilon per atom, in loss units
SCALES = (0.5, 1.0, 2.0)  # multiples of D fixed in D8; 1.0 is the main analysis


def scale(eta):
    """D such that the margin of one atom is worth ``eta`` metres of ATE."""
    return 0.7 * eta / MARGIN


def atom_error(record, dataset, reference):
    """``(ate, coverage)`` of one replay against the reference; ``ate`` is None
    when the replay failed or has fewer than six frames with a reference."""
    if record.get("failed"):
        return None, 0.0
    q = len(poses(record)) / (len(record["poses_wc"]) or 1)
    points = _positions(record, dataset, reference)
    if len(points) < 6:
        return None, q
    ids = sorted(points)
    ate, _ = aligned_rmse(np.array([points[i][0] for i in ids]), np.array([points[i][1] for i in ids]))
    return ate, q


def geometric_loss(ate, q, d):
    """Atom loss in thousandths, with the registered weights and rounding."""
    if ate is None:
        return 1000
    return round(1000 * (0.7 * min(1.0, ate / d) + 0.3 * (1 - q)))


def audit_panel(panel, atoms):
    """The sealed panel with other atom losses: full-panel decision and savings.

    Uses the registered bounds (two mandatory atoms known, the third pending in
    a width of one atom), margin, h, visible prices, random order and measured
    seconds."""
    secs = panel["atom_seconds"]
    bounds = [(sum(a[: K - 1]), sum(a[: K - 1]) + WIDTH) for a in atoms]
    totals = [sum(a) for a in atoms]
    mandatory = sum(panel["nominal_seconds"].values()) + sum(sum(s[: K - 1]) for s in secs)
    full = mandatory + sum(s[K - 1] for s in secs)
    accept = max_harm(totals[:N], totals[N:], EPS) <= H
    out = dict(accept=accept, difference=(sum(totals[:N]) - sum(totals[N:])) / (N * K * 1000))
    for rule, kwargs in (("cuts", dict(rule="cuts")), ("random", dict(rule="order", order=panel["random_order"]))):
        res = run_policy(bounds, lambda i: totals[i], eps=EPS, h=H, prices=panel["prices"], **kwargs)
        if res["accept"] != accept:
            raise RuntimeError(f"{rule} does not reproduce the full-panel decision")
        bought = [t["vertex"] for t in res["trace"]]
        out[f"{rule}_saving"] = (full - mandatory - sum(secs[v][K - 1] for v in bought)) / full
    return out


def panel_errors(decision, folder, backend, reference):
    """``[[(ate, q)] * K] * 2N`` for the audit atoms of a sealed panel."""
    panel, dataset = decision["panel"], decision["dataset"]
    runner = Replays(dataset, Path(decision["unit"]), "unused", folder, backend=backend)
    cfgs = [panel["pair"][0]] * N + [panel["pair"][1]] * N
    return [
        [atom_error(runner.stored("audit", c, atom_seed(r % N, k)), dataset, reference) for k in range(K)]
        for r, c in enumerate(cfgs)
    ]


def unit_row(decision, folder, backend, refs, eta, events):
    k, panel, dataset = key(decision), decision["panel"], decision["dataset"]
    sealed = audit_panel(panel, panel["atoms"])
    if sealed["accept"] != panel["accept"] or abs(sealed["cuts_saving"] - panel["saving"]) > 1e-9:
        raise RuntimeError(f"{k}: the sealed panel does not reproduce")
    audit = audit_geometry(decision, folder, backend, refs, eta)  # checks the reference hash
    reference = Path(refs) / dataset / f'{decision["unit"]}.txt'
    errors = panel_errors(decision, folder, backend, reference)
    d = scale(eta[dataset])
    geo = {}
    for m in SCALES:
        atoms = [[geometric_loss(ate, q, m * d) for ate, q in row] for row in errors]
        capped = [sum(ate is None or ate >= m * d for row in errors[a * N:(a + 1) * N] for ate, _ in row)
                  for a in (0, 1)]
        geo[str(m)] = dict(audit_panel(panel, atoms), capped=capped)
    geometry = read(Path(folder, "geometry", f"{k}.json"))["transfer_vs_local"]
    return dict(
        unit=k,
        control=bool(decision["coincidence"]),
        scale=d,
        proxy=dict(accept=panel["accept"], difference=sealed["difference"], cuts_saving=panel["saving"],
                   random_saving=sealed["random_saving"]),
        geometric=geo,
        audit_window=dict(harmful=audit["harmful"], delta_ate=audit["delta_ate"],
                          delta_coverage=audit["delta_coverage"]),
        evaluation=dict(harmful=events[k]["harmful"], delta_ate=geometry["delta_ate"]),
        atoms=[[[None if ate is None else round(ate, 5), round(q, 4)] for ate, q in row] for row in errors],
    )


def tally(rows, pick, window):
    """Decision against harm in one window (harm None = undefined, left out)."""
    defined = [r for r in rows if r[window]["harmful"] is not None]
    acc = [pick(r)["accept"] for r in defined]
    harm = [bool(r[window]["harmful"]) for r in defined]
    return dict(
        defined=len(defined),
        harmful=sum(harm),
        authorized=sum(acc),
        authorized_harmful=sum(a and h for a, h in zip(acc, harm)),
        authorized_harmless=sum(a and not h for a, h in zip(acc, harm)),
        declined_harmful=sum(not a and h for a, h in zip(acc, harm)),
        declined_harmless=sum(not a and not h for a, h in zip(acc, harm)),
        # One-sided exact 95% Clopper-Pearson upper bound on P(harmful | authorized).
        authorized_harmful_upper95=upper95(sum(a and h for a, h in zip(acc, harm)), sum(acc)),
    )


def upper95(x, n):
    if n == 0:
        return None
    return 1.0 if x == n else float(stats.beta.ppf(0.95, x + 1, n - x))


def summary(rows, pick):
    half = N * K / 2
    return dict(
        units=len(rows),
        authorized=sum(pick(r)["accept"] for r in rows),
        audit_window=tally(rows, pick, "audit_window"),
        evaluation=tally(rows, pick, "evaluation"),
        spearman_audit=spearman([(pick(r)["difference"], r["audit_window"]["delta_ate"]) for r in rows]),
        spearman_evaluation=spearman([(pick(r)["difference"], r["evaluation"]["delta_ate"]) for r in rows]),
        cuts_saving=float(np.mean([pick(r)["cuts_saving"] for r in rows])),
        random_saving=float(np.mean([pick(r)["random_saving"] for r in rows])),
        cuts_minus_random_ci95=bootstrap_mean([pick(r)["cuts_saving"] - pick(r)["random_saving"] for r in rows]),
        **({} if "capped" not in pick(rows[0]) else dict(
            saturated_panels=sum(max(pick(r)["capped"]) >= half for r in rows),
            capped_atoms=sum(sum(pick(r)["capped"]) for r in rows) / (2 * N * K * len(rows)),
        )),
    )


def analyse(folder, backend, refs):
    analysis = read(Path(folder, "analysis.json"))
    eta = analysis["eta"]
    events = {e["unit"]: e for e in analysis["p1"]["eta x1.0"]["events"]}
    rows = [unit_row(d, folder, backend, refs, eta, events) for d in decisions(folder) if key(d) in events]
    out = dict(eta=eta, units=rows, proxy=summary(rows, lambda r: r["proxy"]))
    for m in SCALES:
        out[f"geometric {m}"] = summary(rows, lambda r, m=m: r["geometric"][str(m)])
        out[f"geometric {m}"]["agrees_with_proxy"] = sum(
            r["geometric"][str(m)]["accept"] == r["proxy"]["accept"] for r in rows)
    return out


# ---------------------------------------------------------------- paper
def tex_macros(result):
    """Letters-only LaTeX macros (prefix ``geo``) for the ORB-SLAM3 and Open3D test strata."""
    values = {}
    for backend, tag in (("orb", "Orb"), ("open3d", "Dense")):
        r = result["test"][backend]
        for name, label in (("proxy", "Proxy"), ("geometric 1.0", "Geo")):
            s = r[name]
            a = s["audit_window"]
            values.update({
                f"{tag}{label}Units": str(s["units"]),
                f"{tag}{label}Auth": str(s["authorized"]),
                f"{tag}{label}AuditHarmful": str(a["harmful"]),
                f"{tag}{label}AuditDefined": str(a["defined"]),
                f"{tag}{label}AuditAuthHarm": str(a["authorized_harmful"]),
                f"{tag}{label}AuditAuthHarmless": str(a["authorized_harmless"]),
                f"{tag}{label}AuditDeclHarm": str(a["declined_harmful"]),
                f"{tag}{label}AuditDeclHarmless": str(a["declined_harmless"]),
                f"{tag}{label}EvalAuthHarm": str(s["evaluation"]["authorized_harmful"]),
                f"{tag}{label}EvalHarmful": str(s["evaluation"]["harmful"]),
                f"{tag}{label}CutsSaving": f'{100 * s["cuts_saving"]:.1f}',
                f"{tag}{label}RandomSaving": f'{100 * s["random_saving"]:.1f}',
                f"{tag}{label}CutsMinusRandom": f'{100 * (s["cuts_saving"] - s["random_saving"]):.1f}',
                f"{tag}{label}CutsMinusRandomCi": ", ".join(
                    f"{100 * x:.1f}".replace("-", "\\ensuremath{-}") for x in s["cuts_minus_random_ci95"]),
            })
            if a["authorized_harmful_upper95"] is not None:
                values[f"{tag}{label}AuditAuthHarmUpper"] = f'{100 * a["authorized_harmful_upper95"]:.1f}'
            for window in ("audit", "evaluation"):
                rho = s[f"spearman_{window}"]
                w = window.capitalize()[:4]
                values[f"{tag}{label}Rho{w}"] = "--" if rho is None else f'{rho["rho"]:.2f}'.replace("-", "\\ensuremath{-}")
                if rho is not None:
                    lo, hi = (f"{x:.2f}".replace("-", "\\ensuremath{-}") for x in rho["ci95"])
                    values[f"{tag}{label}Rho{w}Ci"] = f"{lo}, {hi}"
        g = r["geometric 1.0"]
        values[f"{tag}GeoAgree"] = str(g["agrees_with_proxy"])
        values[f"{tag}GeoSaturated"] = str(g["saturated_panels"])
        values[f"{tag}GeoCapped"] = f'{100 * g["capped_atoms"]:.1f}'
        values[f"{tag}GeoCappedTwo"] = f'{100 * r["geometric 2.0"]["capped_atoms"]:.1f}'
    d = result["dev"]["orb"]["geometric 1.0"]
    values.update(
        DevOrbGeoUnits=str(d["units"]),
        DevOrbGeoAuth=str(d["authorized"]),
        DevOrbGeoAuditAuthHarm=str(d["audit_window"]["authorized_harmful"]),
        DevOrbGeoAuditHarmful=str(d["audit_window"]["harmful"]),
        DevOrbGeoAuditDeclHarm=str(d["audit_window"]["declined_harmful"]),
        DevOrbGeoRhoAudi=f'{d["spearman_audit"]["rho"]:.2f}'.replace("-", "\\ensuremath{-}"),
        DevOrbGeoCutsMinusRandom=f'{100 * (d["cuts_saving"] - d["random_saving"]):.1f}',
        DevOrbGeoCutsMinusRandomCi=", ".join(f"{100 * x:.1f}".replace("-", "\\ensuremath{-}") for x in d["cuts_minus_random_ci95"]),
        DevOrbProxyAuditAuthHarm=str(result["dev"]["orb"]["proxy"]["audit_window"]["authorized_harmful"]),
        DevOrbProxyRhoAudi=f'{result["dev"]["orb"]["proxy"]["spearman_audit"]["rho"]:.2f}'.replace("-", "\\ensuremath{-}"),
    )
    header = "% Generated by experiments.phase4_geometric from the sealed panels; do not edit.\n"
    return header + "".join(f"\\newcommand{{\\geo{k}}}{{{v}}}\n" for k, v in sorted(values.items()))


def table_rows(result):
    """Body of the table comparing the proxy with the geometric loss (test strata)."""
    lines = ["% Generated by experiments.phase4_geometric from the sealed panels; do not edit."]
    for backend, title in (("orb", "ORB-SLAM3"), ("open3d", "Open3D")):
        r = result["test"][backend]
        lines.append(f"\\multicolumn{{8}}{{@{{}}l}}{{\\emph{{{title}, {r['proxy']['units']} test units with a reference}}}} \\\\")
        for name, label in (("proxy", "Proxy (registered)"),
                            ("geometric 0.5", "Geometric, $D/2$"),
                            ("geometric 1.0", "Geometric, $D$"),
                            ("geometric 2.0", "Geometric, $2D$")):
            s = r[name]
            a = s["audit_window"]
            rho = s["spearman_audit"]
            rho = "--" if rho is None else f'{rho["rho"]:+.2f}'.replace("-", "\\ensuremath{-}").replace("+", "")
            lines.append(
                f'{label} & {s["authorized"]} & {a["authorized_harmful"]} & {a["authorized_harmless"]} & '
                f'{a["declined_harmless"]} & {rho} & {100 * s["cuts_saving"]:.1f} & {100 * s["random_saving"]:.1f} \\\\'
            )
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--refs", type=Path, required=True, help="root with dev/ and test/ reference folders")
    p.add_argument("--out", type=Path, default=Path("results/fase4/geometric.json"))
    p.add_argument("--tex", type=Path, default=Path("paper/generated/geometric-macros.tex"))
    a = p.parse_args()
    result = dict(
        note="Exploratory, not preregistered; specified in docs/decisiones.md (D8) before any per-atom ATE "
             "was computed; recomputed from the sealed panels and stored replays",
        scales=list(SCALES),
        margin=MARGIN,
    )
    for phase, backends in FOLDERS.items():
        result[phase] = {name: analyse(folder, name, a.refs / phase) for name, folder in backends.items()}
    dump(a.out, result)
    a.tex.write_text(tex_macros(result))
    a.tex.with_name("geometric-table.tex").write_text(table_rows(result))
    keep = ("proxy", *(f"geometric {m}" for m in SCALES))
    print(json.dumps({ph: {b: {k: v[k] for k in keep} for b, v in result[ph].items()} for ph in FOLDERS}, indent=1))


if __name__ == "__main__":
    main()

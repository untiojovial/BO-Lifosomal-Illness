"""LaTeX tables and macros for the manuscript, read from the protocol v2 results.

Every number that the paper quotes from phases 3 and 4 comes from here, so
the text never carries a hand-copied value:

    python -m experiments.phase3_report results/fase3 --prefix dev --tag Orb
    python -m experiments.phase3_report results/fase3/open3d --prefix dev --tag Dense

writes ``paper/generated/<prefix><tag>-macros.tex`` (``\\newcommand`` per
number) and ``paper/generated/<prefix><tag>-units.tex`` (one table row per
unit). Run ``phase3_analysis`` first: this script only formats its output and
the sealed decisions and geometry it read.
"""

import argparse
import json
from pathlib import Path

from .phase3_analysis import load, read
from .phase3_study import RULES

GENERATED = Path(__file__).resolve().parents[1] / "paper" / "generated"
DATASET_NAMES = dict(kitti="KITTI", tum="TUM")


def _pct(x, digits=1):
    return "--" if x is None else f"{100 * x:.{digits}f}"


def _num(x, digits=3):
    return "--" if x is None else f"{x:.{digits}f}"


def _signed(x, digits):
    if x is None:
        return "--"
    if round(x, digits) == 0:
        return f"${0:.{digits}f}$"
    return f"${x:+.{digits}f}$"


def _tex_unit(dataset, unit):
    name = unit.replace("freiburg", "fr").replace("_", r"\_")
    return f"{DATASET_NAMES[dataset]} {name}"


def macros(analysis, prefix, tag, units=()):
    """Flat ``name -> text`` map of the numbers the manuscript quotes."""
    out = {}

    def put(name, value):
        key = prefix + tag + name
        if not key.isalpha():
            raise ValueError(f"LaTeX macro names must be letters only: {key}")
        out[key] = value

    p2 = analysis["p2"]
    put("Units", str(p2["units"]))
    put("Mean", _pct(p2["mean"]))
    put("Sd", _pct(p2["sd"]))
    low, high = p2["ci95"] or (None, None)
    put("Low", _pct(low))
    put("High", _pct(high))
    put("Lower", _pct(p2["lower95"]))
    put("Effect", _num(p2["effect_size"], 2))
    put("Reject", "--" if p2["reject_h0"] is None else ("yes" if p2["reject_h0"] else "no"))
    put("RunsMean", _pct(analysis["p2_sensitivity"]["runs"]["mean"]))
    groups = analysis["p2_sensitivity"]["place_groups"]
    put("GroupsLower", _pct(groups["lower95"] if groups else None))
    p1 = analysis["p1"]["eta x1.0"]
    put("Geometry", str(p1["units"]))
    put("AuthorizedRef", str(sum(e["accept"] for e in p1["events"])))  # units with a reference
    if units:
        put("AuthorizedAll", str(sum(u["panel"]["accept"] for u in units)))
    put("AuthHarm", str(p1["authorize_and_harm"]))
    put("AuthHarmUpper", _pct(p1["upper95"]))
    put("AuthHarmUpperDefined", _pct(p1["upper95_defined"]))
    put("RelAuthHarm", str(p1["authorize_and_relative_harm"]))
    put("RelUnits", str(p1["relative_units"]))
    put("RelUpper", _pct(p1["relative_upper95"]))
    put("HarmGivenAuth", _pct(p1["harm_given_authorize"]))
    put("GoodRejected", _pct(p1["good_rejected"]))
    put("Undefined", str(p1["undefined_geometry"]))
    rho = analysis["spearman_proxy_vs_delta_ate"]
    put("Rho", _num(rho["rho"] if rho else None, 2))
    put("Coincidences", str(analysis["coincidences"]))
    names = dict(cuts="Cuts", balance="Balance", rounds="Rounds", cheapest="Cheapest", random="Random")
    for rule in RULES:
        r = analysis["rules"][rule]
        put("Frac" + names[rule], _pct(r["mean_fraction_of_full"]))
        put("Ratio" + names[rule], _num(r["mean_ratio_to_hindsight"], 2))
        put("MaxRatio" + names[rule], _num(r["max_ratio_to_hindsight"], 2))
    coupling = analysis["coupling"]
    put("FreeOk", str(coupling["free"]))
    put("PhysicalOk", str(coupling["physical"]))
    put("PanelHours", _num(analysis["wall_seconds"]["panel"] / 3600, 1))
    for dataset, eta in analysis["eta"].items():
        put("Eta" + DATASET_NAMES[dataset].capitalize(), f"{eta:g}")
    calib = analysis.get("calibration")
    if calib is not None:
        put("CalibScenes", str(calib["scenes"]))
        put("CalibMargin", "none" if calib["chosen"] is None else f"{calib['chosen']:g}")
    return out


def unit_rows(units):
    """One LaTeX table row per unit, in the order of the decisions folder."""
    rows = []
    for u in units:
        panel = u["panel"]
        pair = ",".join(str(c) for c in panel["pair"]) + (r"$^\dagger$" if u["coincidence"] else "")
        cuts = panel["rules"]["cuts"]["replays"]
        geo = (u["geometry"] or {}).get("transfer_vs_local") if u["geometry"] else None
        ate = None if geo is None else geo["delta_ate"]
        big = ate is not None and abs(ate) >= 1
        digits = 1 if ate is not None and abs(ate) >= 10 else (3 if u["dataset"] == "kitti" or big else 4)
        hurt = "--" if geo is None or geo["harmful"] is None else ("yes" if geo["harmful"] else "no")
        rows.append(
            " & ".join([
                _tex_unit(u["dataset"], u["unit"]),
                pair,
                "authorize" if panel["accept"] else "decline",
                str(panel["max_harm"]),
                str(panel["diagonal_harm"]),
                str(cuts),
                _pct(panel["saving"]),
                _signed(ate, digits),
                hurt,
            ])
            + r" \\"
        )
    return rows


SENSITIVITY_LABELS = [
    ("protocol", r"Protocol ($\varepsilon=0.03$, $h=2$, $n=8$)"),
    ("runs", "Saving in replay counts"),
    ("place_groups", "Mean per place group"),
    ("leave_out:kitti", "Without KITTI"),
    ("leave_out:tum", "Without TUM"),
    ("h=1", "$h=1$"),
    ("h=3", "$h=3$"),
    ("n=4", "$n=4$, $h=1$"),
    ("eps=0.01", r"$\varepsilon=0.01$"),
    ("eps=0.02", r"$\varepsilon=0.02$"),
    ("eps=0.05", r"$\varepsilon=0.05$"),
    ("eps=0.1", r"$\varepsilon=0.10$"),
]


def sensitivity_rows(analysis):
    """Units, mean, one-sided lower bound and verdict of every P2 variant."""
    rows = []
    for key, label in SENSITIVITY_LABELS:
        if key == "protocol":
            v = analysis["p2"]
        elif key.startswith("leave_out:"):
            v = analysis["p2_sensitivity"]["leave_out"][key.split(":")[1]]
        else:
            v = analysis["p2_sensitivity"][key]
        if v is None:
            continue
        verdict = "--" if v["reject_h0"] is None else ("yes" if v["reject_h0"] else "no")
        rows.append(f"{label} & {v['units']} & {_pct(v['mean'])} & {_pct(v['lower95'])} & {verdict} \\\\")
    return rows


# Figure rows (pgfplots y positions): ORB-SLAM3 KITTI, ORB-SLAM3 TUM, Open3D TUM.
ROWS = {("Orb", "kitti"): 3, ("Orb", "tum"): 2, ("Dense", "tum"): 1}


def dots(units, analysis, tag):
    """pgfplots commands: one marker per unit at its saving (%), shape and colour by decision,
    and the BCa interval and mean of the backend as a band over its rows."""
    placed = {True: [], False: []}
    seen = []
    for u in units:
        x = 100 * u["panel"]["saving"]
        y = ROWS[(tag, u["dataset"])]
        k = sum(1 for (sx, sy) in seen if sy == y and abs(sx - x) < 0.6)  # stack near-ties
        seen.append((x, y))
        placed[u["panel"]["accept"]].append(f"({x:.2f},{y + 0.16 * k:.2f})")
    rows = [r for (t, _), r in ROWS.items() if t == tag]
    lo, hi = min(rows) - 0.4, max(rows) + 0.4
    p2 = analysis["p2"]
    out = []
    if p2["ci95"]:
        a, b = (100 * v for v in p2["ci95"])
        out.append(f"\\fill[meanband] (axis cs:{a:.2f},{lo}) rectangle (axis cs:{b:.2f},{hi});")
    out.append(f"\\draw[meanline] (axis cs:{100 * p2['mean']:.2f},{lo}) -- (axis cs:{100 * p2['mean']:.2f},{hi});")
    for accept, style in ((True, "authorized"), (False, "declined")):
        if placed[accept]:
            out.append(f"\\addplot[{style}] coordinates {{{' '.join(placed[accept])}}};")
    return out


def write(out, prefix, tag, target=GENERATED):
    analysis = read(Path(out) / "analysis.json")
    units = load(out)
    target.mkdir(parents=True, exist_ok=True)
    header = f"% Generated by experiments.phase3_report from {Path(out).as_posix()}; do not edit.\n"
    lines = [header] + [f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(macros(analysis, prefix, tag, units).items())]
    (target / f"{prefix}{tag}-macros.tex").write_text("".join(lines))
    (target / f"{prefix}{tag}-units.tex").write_text(header + "\n".join(unit_rows(units)) + "\n")
    (target / f"{prefix}{tag}-sensitivity.tex").write_text(header + "\n".join(sensitivity_rows(analysis)) + "\n")
    (target / f"{prefix}{tag}-dots.tex").write_text(header + "\n".join(dots(units, analysis, tag)) + "\n")
    return target


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("out", type=Path)
    p.add_argument("--prefix", choices=("dev", "test"), required=True)
    p.add_argument("--tag", choices=("Orb", "Dense"), required=True)
    a = p.parse_args()
    print(json.dumps(str(write(a.out, a.prefix, a.tag))))


if __name__ == "__main__":
    main()

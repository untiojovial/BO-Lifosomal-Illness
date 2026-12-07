"""Exploratory baselines on the sealed panels of protocol v2 (no new replays).

Not preregistered. Every number is recomputed from the atoms and seconds stored
in the sealed decisions, so nothing here can change a registered result. It
answers two questions a reader of the confirmatory test will ask:

1. How much of the saving that is available at all does the cut rule obtain?
   The *hindsight* audit knows every pending atom and buys the cheapest set that
   decides the panel (a certificate when the full panel authorizes, a matching
   refutation when it declines). Its saving bounds every exact rule; skipping
   every optional replay bounds every rule.
2. What do cheaper shortcuts lose? Each shortcut decides without some of the
   replays, so it may disagree with the full panel:

   * ``impute``: only the mandatory replays; the pending atom of each row is the
     mean of its two replayed atoms;
   * ``conservative``: only the mandatory replays; authorize only if the panel
     is already certified (pending atoms at their unfavourable endpoints);
   * ``optimistic``: only the mandatory replays; authorize unless the panel is
     already refuted (pending atoms at their favourable endpoints);
   * ``half_panel``: the full panel of the first four rows per arm (n = 4,
     h = 1, every atom replayed).

    python -m experiments.phase4_baselines --out results/fase4/baselines.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from pilot.common import dump
from prism import certificate, max_harm, refutation

from .phase3_study import EPS, H, K, N

SHORTCUTS = ("impute", "conservative", "optimistic", "half_panel")


def _costs(panel):
    secs = panel["atom_seconds"]
    nominal = sum(panel["nominal_seconds"].values())
    mandatory = nominal + sum(sum(s[: K - 1]) for s in secs)
    return nominal, mandatory, mandatory + sum(s[K - 1] for s in secs)


def hindsight(panel):
    """Cheapest set that decides the panel with every pending atom known."""
    bounds, totals, prices = panel["bounds"], panel["totals"], panel["prices"]
    if panel["accept"]:
        found = certificate(bounds, totals, EPS, H, prices)
        vertices = found[1]
    else:
        found = refutation(bounds, totals, EPS, H, prices)
        vertices = found[1]
    _, mandatory, full = _costs(panel)
    seconds = mandatory + sum(panel["atom_seconds"][v][K - 1] for v in vertices)
    return dict(bought=len(vertices), seconds=seconds, saving=(full - seconds) / full,
                price=float(sum(prices[v] for v in vertices)))


def shortcuts(panel):
    """Decision and saving of each shortcut, against the full panel of n = 8."""
    atoms, bounds = panel["atoms"], panel["bounds"]
    nominal, mandatory, full = _costs(panel)
    known = [sum(a[: K - 1]) for a in atoms]
    imputed = [Fraction(k * K, K - 1) for k in known]
    high = [hi for _, hi in bounds]
    low = [lo for lo, _ in bounds]
    out = dict(
        impute=max_harm(imputed[:N], imputed[N:], EPS) <= H,
        conservative=max_harm(high[:N], low[N:], EPS) <= H,
        optimistic=max_harm(low[:N], high[N:], EPS) <= H,
    )
    result = {name: dict(accept=bool(accept), saving=(full - mandatory) / full) for name, accept in out.items()}
    half, h_half = N // 2, max(1, H // 2)
    rows = list(range(half)) + list(range(N, N + half))
    totals = panel["totals"]
    half_seconds = nominal + sum(sum(panel["atom_seconds"][r]) for r in rows)
    result["half_panel"] = dict(
        accept=bool(max_harm([totals[r] for r in rows[:half]], [totals[r] for r in rows[half:]], EPS) <= h_half),
        saving=(full - half_seconds) / full,
    )
    return result


def unit_record(decision):
    panel = decision["panel"]
    _, mandatory, full = _costs(panel)
    oracle = hindsight(panel)
    if abs(oracle["price"] - panel["hindsight_price"]) > 1e-6 * max(1.0, panel["hindsight_price"]):
        raise RuntimeError(f'{decision["dataset"]}-{decision["unit"]}: hindsight price does not reproduce')
    return dict(
        unit=f'{decision["dataset"]}-{decision["unit"]}',
        accept=panel["accept"],
        cuts_saving=panel["saving"],
        cuts_bought=len(panel["rules"]["cuts"]["bought"]),
        hindsight=oracle,
        ceiling=(full - mandatory) / full,
        shortcuts=shortcuts(panel),
    )


def summarize(records):
    def mean(values):
        values = list(values)
        return float(np.mean(values)) if values else None

    def block(rows):
        cuts = mean(r["cuts_saving"] for r in rows)
        oracle = mean(r["hindsight"]["saving"] for r in rows)
        return dict(
            units=len(rows),
            cuts_saving=cuts,
            hindsight_saving=oracle,
            ceiling=mean(r["ceiling"] for r in rows),
            captured=None if not oracle else cuts / oracle,
            cuts_bought=mean(r["cuts_bought"] for r in rows),
            hindsight_bought=mean(r["hindsight"]["bought"] for r in rows),
        )

    out = dict(
        all=block(records),
        authorized=block([r for r in records if r["accept"]]),
        declined=block([r for r in records if not r["accept"]]),
        shortcuts={},
    )
    for name in SHORTCUTS:
        rows = [(r["accept"], r["shortcuts"][name]) for r in records]
        out["shortcuts"][name] = dict(
            saving=mean(s["saving"] for _, s in rows),
            agree=sum(s["accept"] == a for a, s in rows),
            wrong_authorize=sum(s["accept"] and not a for a, s in rows),
            wrong_decline=sum(a and not s["accept"] for a, s in rows),
            units=len(rows),
        )
    return out


def geometry(records, folder):
    """Against geometric harm (P1 at the final eta of the analysis): how many
    harmful comparisons each rule would authorize, next to authorizing all."""
    events = {e["unit"]: e["harmful"] for e in
              json.loads(Path(folder, "analysis.json").read_text())["p1"]["eta x1.0"]["events"]}
    rows = [r for r in records if r["unit"] in events]
    harmful = [r for r in rows if events[r["unit"]] is True]
    harmless = [r for r in rows if events[r["unit"]] is False]
    out = dict(reference=len(rows), harmful=len(harmful), harmless=len(harmless))
    rules = dict(exact=lambda r: r["accept"], authorize_all=lambda r: True,
                 **{name: (lambda r, n=name: r["shortcuts"][n]["accept"]) for name in SHORTCUTS})
    for name, accepts in rules.items():
        out[name] = dict(authorized_harmful=sum(map(accepts, harmful)),
                         authorized_harmless=sum(map(accepts, harmless)))
    return out


def analyse(folder):
    decisions = [json.loads(p.read_text()) for p in sorted(Path(folder, "decisions").glob("*.json"))]
    records = [unit_record(d) for d in decisions]
    return dict(summary=summarize(records), geometry=geometry(records, folder), units=records)


def pooled_geometry(result):
    """Geometry counts summed over phases and backends (every comparison with a reference)."""
    total = {}
    for phase in ("dev", "test"):
        for backend in result[phase].values():
            for key, value in backend["geometry"].items():
                if isinstance(value, dict):
                    slot = total.setdefault(key, dict(authorized_harmful=0, authorized_harmless=0))
                    for k in slot:
                        slot[k] += value[k]
                else:
                    total[key] = total.get(key, 0) + value
    # A gate that authorizes as many comparisons as the exact rule, chosen at
    # random: probability of authorizing at most as many harmful ones.
    from scipy.stats import hypergeom

    defined = total["harmful"] + total["harmless"]
    authorized = sum(total["exact"].values())
    total["random_gate_p"] = float(hypergeom(defined, total["harmful"], authorized).cdf(total["exact"]["authorized_harmful"]))
    return total


def tex_macros(result):
    """Letters-only LaTeX macros (prefix ``base``): ORB-SLAM3 test results and pooled geometry."""
    s = result["test"]["orb"]["summary"]
    g = result["pooled_geometry"]
    values = dict(
        GeoReference=str(g["reference"]),
        GeoHarmful=str(g["harmful"]),
        GeoHarmless=str(g["harmless"]),
        GateP=f'{g["random_gate_p"]:.2f}',
        CutsSaving=f'{100 * s["all"]["cuts_saving"]:.1f}',
        HindSaving=f'{100 * s["all"]["hindsight_saving"]:.1f}',
        Ceiling=f'{100 * s["all"]["ceiling"]:.1f}',
        Captured=f'{100 * s["all"]["captured"]:.0f}',
        AuthUnits=str(s["authorized"]["units"]),
        AuthCaptured=f'{100 * s["authorized"]["captured"]:.0f}',
        AuthCutsBought=f'{s["authorized"]["cuts_bought"]:.1f}',
        AuthHindBought=f'{s["authorized"]["hindsight_bought"]:.1f}',
        DeclUnits=str(s["declined"]["units"]),
        DeclCaptured=f'{100 * s["declined"]["captured"]:.0f}',
        DeclCutsBought=f'{s["declined"]["cuts_bought"]:.1f}',
        DeclHindBought=f'{s["declined"]["hindsight_bought"]:.1f}',
    )
    names = dict(impute="Impute", conservative="Conservative", optimistic="Optimistic", half_panel="Half")
    t = result["test"]["orb"]["geometry"]
    values.update(TestGeoReference=str(t["reference"]), TestGeoHarmful=str(t["harmful"]),
                  TestGeoHarmless=str(t["harmless"]))
    for key, name in dict(names, exact="Exact", authorize_all="All").items():
        values[f"{name}GeoHarm"] = str(g[key]["authorized_harmful"])
        values[f"{name}GeoHarmless"] = str(g[key]["authorized_harmless"])
        values[f"Test{name}GeoHarm"] = str(t[key]["authorized_harmful"])
        values[f"Test{name}GeoHarmless"] = str(t[key]["authorized_harmless"])
    for key, name in names.items():
        c = s["shortcuts"][key]
        values[f"{name}Saving"] = f'{100 * c["saving"]:.1f}'
        values[f"{name}Agree"] = str(c["agree"])
        values[f"{name}WrongAuth"] = str(c["wrong_authorize"])
        values[f"{name}WrongDecl"] = str(c["wrong_decline"])
    changed = [c["wrong_authorize"] + c["wrong_decline"] for c in (s["shortcuts"][k] for k in names)]
    values.update(ShortcutChangedMin=str(min(changed)), ShortcutChangedMax=str(max(changed)))
    header = "% Generated by experiments.phase4_baselines from the sealed panels; do not edit.\n"
    return header + "".join(f"\\newcommand{{\\base{k}}}{{{v}}}\n" for k, v in sorted(values.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=Path("results/fase4/baselines.json"))
    p.add_argument("--tex", type=Path, default=Path("paper/generated/baselines-macros.tex"))
    a = p.parse_args()
    folders = dict(
        dev=dict(orb=Path("results/fase3"), open3d=Path("results/fase3/open3d")),
        test=dict(orb=Path("results/fase4"), open3d=Path("results/fase4/open3d")),
    )
    result = dict(
        note="Exploratory, not preregistered; recomputed from the sealed panels without new replays",
        **{phase: {name: analyse(folder) for name, folder in backends.items()} for phase, backends in folders.items()},
    )
    result["pooled_geometry"] = pooled_geometry(result)
    dump(a.out, result)
    a.tex.write_text(tex_macros(result))
    print(json.dumps(dict(pooled_geometry=result["pooled_geometry"],
                          **{ph: {b: v["summary"]["all"] for b, v in result[ph].items()} for ph in folders}), indent=1))


if __name__ == "__main__":
    main()

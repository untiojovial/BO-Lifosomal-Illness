"""Post hoc sensitivity of the sealed KITTI pilot decisions. Illustrative only.

Reads the archived panels and geometry, never the replays' references, and
does not change any sealed decision. For each audited comparison it reports:

* the decision frontier in the harm margin eps under the physical pairing,
  independent (product) coupling and free coupling;
* the breaking coupling gamma* at the protocol margin and at the frontier;
* the purchases the gate would need if the pending atom had a narrower
  interval [0, w] instead of [0, 1000], with the miscoverage that would cause.

    python -m experiments.pilot_sensitivity results --out results/fase1/pilot-sensitivity.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path

from prism import breaking_gamma, diagonal_harm, max_harm, run_policy, sweep_cost
from prism.certificate import favourable

N, H, EPS, SCALE = 4, 1, 300, 3000  # rows per arm, tolerated harms, margin, sum units per loss unit
WIDTHS = (1000, 500, 300, 200, 150, 100, 50)


def product_harm(a, b, eps):
    return sum(x - eps > y for x in a for y in b)


def frontier(a, b, count, limit):
    """Largest integer eps (sum units) at which ``count`` still exceeds ``limit``.

    Losses are integers, so the comparison is declined exactly when
    ``eps <= frontier``. Returns ``None`` if it is not declined for any eps >= 0.
    """
    for g in sorted({x - y for x in a for y in b if x - y > 0}, reverse=True):
        if count(a, b, g - 1) > limit:  # pairs with gap >= g are harmful at eps = g - 1
            return g - 1
    return None


def analyse(seq, out):
    decisions = json.loads((out / f"decisions-{seq}.json").read_text())
    panels = json.loads((out / f"panels-{seq}.json").read_text())["panels"]
    geometry = json.loads((out / f"geometry-{seq}.json").read_text())["comparisons"]
    rows = []
    for name, d in decisions.items():
        if d["status"] == "coincidence":
            continue
        totals = panels[name]["totals"]
        a, b = totals[:N], totals[N:]
        partial = [sum(v) for v in d["initial"]]
        pending = [t - p for t, p in zip(totals, partial)]
        fr = dict(
            physical=frontier(a, b, diagonal_harm, H),
            independent=frontier(a, b, product_harm, H * N),
            free=frontier(a, b, max_harm, H),
        )
        widths = []
        for w in WIDTHS:
            bounds = [(p, p + w) for p in partial]
            covered = sum(x <= w for x in pending)
            entry = dict(width=w, covered_rows=covered, rows=2 * N)
            if covered == 2 * N:
                gate = run_policy(bounds, totals.__getitem__, EPS, H)
                entry.update(accept=gate["accept"], purchases=gate["spent"],
                             oracle=sweep_cost(bounds, totals, EPS, H),
                             optimistic=sweep_cost(bounds, favourable(bounds), EPS, H))
            widths.append(entry)
        geo = geometry[name]["transfer_vs_local"]
        rows.append(dict(
            sequence=seq,
            comparison=name,
            pair=d["pair"],
            delta_ate_m=geo["delta_ate_m"],
            mean_loss_candidate=sum(a) / (N * SCALE),
            mean_loss_local=sum(b) / (N * SCALE),
            pending_atom_max=max(pending),
            declined_up_to_sum_units=fr,
            declined_up_to_loss_units={k: None if v is None else v / SCALE for k, v in fr.items()},
            protocol_eps_loss_units=EPS / SCALE,
            harm_at_protocol=dict(physical=diagonal_harm(a, b, EPS),
                                  independent=product_harm(a, b, EPS),
                                  free=max_harm(a, b, EPS)),
            breaking_gamma_at_protocol=str(breaking_gamma(a, b, EPS, H)),
            breaking_gamma_below_free_frontier={
                str(Fraction(e, SCALE)): str(breaking_gamma(a, b, e, H))
                for e in sorted({fr["physical"], fr["physical"] + 1, fr["free"], fr["free"] + 1})
            },
            interval_width=widths,
        ))
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    rows = [r for seq in ("01", "08") for r in analyse(seq, a.results)]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        fl = r["declined_up_to_loss_units"]
        print(f"{r['sequence']} {r['comparison']:8} dATE={r['delta_ate_m']:+.3f} m  "
              f"mean loss {r['mean_loss_candidate']:.3f} vs {r['mean_loss_local']:.3f}  "
              f"declined iff eps <= physical {fl['physical']:.4f} | independent {fl['independent']:.4f} "
              f"| free {fl['free']:.4f}  (protocol {r['protocol_eps_loss_units']:.2f})")
        print("    gamma* at protocol:", r["breaking_gamma_at_protocol"],
              " near frontier:", r["breaking_gamma_below_free_frontier"])
        for w in r["interval_width"]:
            print("    width", w)


if __name__ == "__main__":
    main()

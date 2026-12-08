"""Protocol v3: a prospective test of the exact replay audit with a loss against the reference.

Implements docs/protocolo-v3.md on EuRoC MAV (stereo) and on TUM RGB-D
sequences that protocol v2 did not use, with ORB-SLAM3 only.

* **Panel.** In each unit, every configuration of the pool replays the audit
  window [300, 600) once nominally and under the 8 x 3 perturbation seeds of
  protocol v2. The 48 perturbed replays of two configurations form the panel of
  an ordered pair (candidate, incumbent); every one of the 30 ordered pairs of
  the six configurations is audited.
* **Loss.** That of decision D8: 0.7 min(1, ATE / D) + 0.3 (1 - q) against the
  reference, D = 0.7 eta / 0.03, in thousandths; 1000 without an ATE.
* **Decision.** The exact cut rule on the registered panel (n = 8, K = 3,
  h = 2, eps = 0.09 per row) and the online saturation guard: authorize only if
  the panel certifies and fewer than half of the atoms of each arm are capped.
* **Outcome.** Five independent nominal runs of every configuration on the
  audit window (and on [600, 900) where the sequence has it), executed only
  after the decision file of the unit is committed. A pair is harmful when the
  mean ATE of the candidate exceeds the incumbent's by more than eta, or its
  mean coverage drops by more than 5 points.
* **Cost.** The price of a replay is the CPU time of its worker process
  (``cpu_seconds``), which does not depend on how many replays share the
  machine; wall-clock seconds are kept for reference.
* **Latency.** One ordered pair per unit, fixed by a hash of its name, is
  audited again three times with four workers (full panel, sequential cuts,
  cuts in batches of four), each on fresh replays, and the elapsed time of each
  schedule is measured.

    python -m experiments.phase5 prepare --data DATA
    python -m experiments.phase5 references --phase dev --data DATA --refs REFS
    python -m experiments.phase5 unit --phase dev --dataset euroc --unit V1_02_medium --data DATA --refs REFS --vocab ORBvoc.txt
    python -m experiments.phase5 outcome --phase dev --dataset euroc --unit V1_02_medium --data DATA --refs REFS --vocab ORBvoc.txt
    python -m experiments.phase5 latency --phase dev --dataset euroc --unit V1_02_medium --data DATA --refs REFS --vocab ORBvoc.txt
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import time

import numpy as np

from pilot.common import CONFIGS, aligned_rmse, dump
from prism import max_harm, run_policy

from . import datasets
from .phase3 import D0, Replays, euroc_sensor, frames, poses, proxy
from .phase3_study import EPS, H, K, N, WIDTH, _tum_reference, atom_seed, committed, prepare_tum, sha256_file

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs" / "protocolo-v3.md"
REGISTRATION = ROOT / "docs" / "osf" / "registro-v3.txt"  # OSF link, committed by hand
SEAL = ROOT / "docs" / "osf" / "sello-v3.txt"
RESULTS = ROOT / "results" / "fase5"
PLAN = RESULTS / "units.json"
OUT = {"dev": RESULTS / "dev", "test": RESULTS / "test"}

SEED = 20261209
SEGMENT, LATER = "audit", "test"  # windows [300, 600) and [600, 900) of experiments.phase3
PAIRS = [(c, i) for c in range(len(CONFIGS)) for i in range(len(CONFIGS)) if c != i]  # (candidate, incumbent)
REPEATS = (-2, -3, -4, -5, -6)  # independent nominal runs for the outcome; -1 is the proxy's nominal
MARGIN = 0.03  # registered eps per atom, in loss units
ETA = {"tum": 0.010, "euroc": 0.080}  # EuRoC: development rule of protocol v3 (results/fase5/dev/eta.json)
ETA_START, MAX_DOUBLINGS, NOISE_QUANTILE, SATURATION_LIMIT = 0.010, 3, 0.9, 0.20
COVERAGE_MIN = 0.9  # share of window frames with a reference for a window to count
COVERAGE_DROP = 0.05
MAX_DIFFERENCE = {"tum": 0.02, "euroc": 0.005}  # seconds, frame-to-reference association
PERMUTATIONS = 512
WORKERS = 4
SCHEDULES = ("full", "cuts", "batch")
HALF = N * K // 2  # capped atoms in one arm that fire the guard
MIN_FRAMES = 600  # the audit window; [600, 900) only where the sequence is long enough

# TUM RGB-D sequences with a public reference that protocol v2 did not use: the static
# ones it excluded for having fewer than 900 frames (at least 600 here) and the 3D object
# reconstruction sequences of freiburg2. Dynamic scenes, 360_kidnap and
# nostructure_notexture stay excluded for the reasons of protocol v2.
TUM_V3 = (
    "freiburg1_360", "freiburg1_desk2", "freiburg1_rpy", "freiburg1_xyz", "freiburg2_pioneer_360",
    "freiburg3_structure_notexture_far", "freiburg2_coke", "freiburg2_dishes", "freiburg2_flowerbouquet",
    "freiburg2_flowerbouquet_brownbackground", "freiburg2_metallic_sphere", "freiburg2_metallic_sphere2",
)  # fmt: skip
TUM_DEV = ("freiburg1_floor",)  # a protocol v2 development unit: checks the TUM path of the pipeline


# ---------------------------------------------------------------- units
def euroc_split(seed=SEED):
    """Development: one sequence per place (machine hall, Vicon room 1, Vicon room 2)."""
    dev = []
    for prefix in ("MH_", "V1_", "V2_"):
        group = sorted(s for s in datasets.EUROC_SEQUENCES if s.startswith(prefix))
        dev.append(Random(f"{seed}-{prefix}").choice(group))
    return dev, [s for s in datasets.EUROC_SEQUENCES if s not in dev]


def read(path):
    return json.loads(Path(path).read_text())


def folder(data, dataset, unit):
    return Path(data) / dataset / unit


def test_allowed():
    """No test unit runs before the OSF registration is committed and the protocol matches its seal."""
    if not (REGISTRATION.exists() and REGISTRATION.read_text().strip() and committed(REGISTRATION)):
        raise RuntimeError(f"Protocol v3: commit the OSF registration in {REGISTRATION} first")
    if not SEAL.exists() or SEAL.read_text().split()[0] != sha256_file(PROTOCOL):
        raise RuntimeError("The protocol differs from its seal")


def eta(dataset, phase="test"):
    """Harm threshold in metres. Before calibration, EuRoC development runs use ETA_START (provisional)."""
    value = ETA[dataset]
    if value is None:
        if phase != "dev":
            raise RuntimeError(f"eta for {dataset} is fixed only after development (protocol v3)")
        return ETA_START
    return value


def records(phase, dataset):
    """Folder of decisions, outcomes and latency; replays are shared in ``OUT[phase]``.

    EuRoC development runs made before eta is calibrated go to ``provisional``:
    the calibration reads only their ATEs, which do not depend on eta."""
    if phase == "dev" and ETA[dataset] is None:
        return OUT[phase] / "provisional"
    return OUT[phase]


def scale(value):
    """D such that the margin of one atom is worth ``value`` metres of ATE below the cap."""
    return 0.7 * value / MARGIN


# ---------------------------------------------------------------- reference
def _rotation(qw, qx, qy, qz):
    return np.array([
        [1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
        [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
        [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)],
    ])


def euroc_reference(path, unit_folder):
    """``(stamps in s, cam0 positions)`` from an EuRoC ``state_groundtruth_estimate0`` file.

    The reference gives the pose of its sensor S in the world; with ``T_BS`` of
    S and of cam0 (both relative to the body frame B) the optical centre of cam0
    is ``p_WB + R_WB t_BC``, with ``T_WB = T_WS T_BS^-1``."""
    rows = np.array([[float(v) for v in line.split(",")[:8]] for line in Path(path).read_text().splitlines()
                     if line.strip() and not line.startswith("#")])
    T_BS = euroc_sensor(Path(path).with_suffix(".yaml"))["T_BS"]
    T_BC = euroc_sensor(Path(unit_folder) / "cam0.yaml")["T_BS"]
    S_B = np.linalg.inv(T_BS)
    out = []
    for p, q in zip(rows[:, 1:4], rows[:, 4:8]):
        T_WS = np.eye(4)
        T_WS[:3, :3], T_WS[:3, 3] = _rotation(*q), p
        out.append((T_WS @ S_B @ T_BC)[:3, 3])
    return rows[:, 0] * 1e-9, np.array(out)


def reference_index(dataset, reference, unit_folder, stamps):
    """{position in ``stamps``: reference position} for frames with a reference close enough."""
    if dataset == "tum":
        return _tum_reference(reference, stamps, MAX_DIFFERENCE["tum"])
    t, positions = euroc_reference(reference, unit_folder)
    out = {}
    for i, s in enumerate(stamps):
        j = int(np.searchsorted(t, s))
        best = min((k for k in (j - 1, j) if 0 <= k < len(t)), key=lambda k: abs(t[k] - s))
        if abs(t[best] - s) < MAX_DIFFERENCE["euroc"]:
            out[i] = positions[best]
    return out


def window_reference(dataset, reference, unit_folder, segment):
    """{global frame index: reference position} on one window."""
    from .phase3 import WINDOWS

    start, stop = WINDOWS[segment]
    stamps, _ = frames(dataset, unit_folder)
    found = reference_index(dataset, reference, unit_folder, stamps[start:stop])
    return {start + i: p for i, p in found.items()}


def reference_file(refs, dataset, unit):
    return Path(refs) / dataset / (f"{unit}.csv" if dataset == "euroc" else f"{unit}.txt")


# ---------------------------------------------------------------- losses
def atom(record, reference, d):
    """ATE, coverage, loss and cause of one replay against the reference of its window."""
    if record.get("failed"):
        return dict(ate=None, q=0.0, loss=1000, cause="failed")
    tracked = poses(record)
    q = len(tracked) / (len(record["poses_wc"]) or 1)
    ids = sorted(i for i in tracked if i in reference)
    if len(ids) < 6:
        return dict(ate=None, q=q, loss=1000, cause="few_poses" if len(tracked) < 6 else "no_reference")
    ate, _ = aligned_rmse(np.array([tracked[i][:, 3] for i in ids]), np.array([reference[i] for i in ids]))
    loss = round(1000 * (0.7 * min(1.0, ate / d) + 0.3 * (1 - q)))
    return dict(ate=float(ate), q=q, loss=loss, cause="cap" if ate >= d else "ok")


def proxy_loss(nominal, disturbed, dataset):
    if nominal.get("failed") or disturbed.get("failed"):
        return 1000
    return proxy(nominal, disturbed, D0[dataset])


# ---------------------------------------------------------------- audits
def bounds_of(atoms):
    return [(sum(a[: K - 1]), sum(a[: K - 1]) + WIDTH) for a in atoms]


def guard(capped, revealed, prices, buy, batch=1):
    """Online saturation guard after an authorization.

    ``capped[r][k]`` says whether atom k of row r is capped; ``revealed`` holds
    the rows whose last atom is known. With ``s`` capped atoms seen and ``u``
    pending in an arm, the guard fires when s >= HALF and cannot fire when
    s + u < HALF; otherwise ``buy(rows)`` reveals up to ``batch`` pending rows of
    that arm, cheapest visible price first. Returns ``(fires, rows bought)``."""
    revealed, extra = set(revealed), []
    state = []
    for arm in (0, 1):
        rows = range(arm * N, (arm + 1) * N)
        seen = sum(capped[r][k] for r in rows for k in range(K - 1)) + sum(capped[r][K - 1] for r in rows if r in revealed)
        pending = sorted((r for r in rows if r not in revealed), key=lambda r: (prices[r], r))
        state.append([seen, pending])
    if any(seen >= HALF for seen, _ in state):
        return True, extra
    for arm in (0, 1):
        seen, pending = state[arm]
        while seen < HALF <= seen + len(pending):
            take, pending = pending[:batch], pending[batch:]
            buy(take)
            extra += take
            seen += sum(capped[r][K - 1] for r in take)
        if seen >= HALF:
            return True, extra
    return False, extra


def costs(seconds):
    mandatory = sum(sum(s[: K - 1]) for s in seconds)
    return mandatory, mandatory + sum(s[K - 1] for s in seconds)


def audit_pair(atoms, capped, seconds, prices, batch=WORKERS, permutations=PERMUTATIONS, seed=SEED):
    """Every rule on the panel of one ordered pair; returns decisions, costs and rounds."""
    bounds, totals = bounds_of(atoms), [sum(a) for a in atoms]
    mandatory, full = costs(seconds)

    def saving(rows):
        return (full - mandatory - sum(seconds[r][K - 1] for r in rows)) / full

    certified = max_harm(totals[:N], totals[N:], EPS) <= H
    out = dict(certified=certified, difference=(sum(totals[:N]) - sum(totals[N:])) / (N * K * 1000))
    for name, kw in (("cuts", {}), ("batch", dict(batch=batch))):
        res = run_policy(bounds, totals.__getitem__, eps=EPS, h=H, prices=prices, rule="cuts", **kw)
        if res["accept"] != certified:
            raise RuntimeError(f"{name} does not reproduce the full-panel decision")
        bought = [t["vertex"] for t in res["trace"]]
        fires, extra = (guard(capped, bought, prices, lambda rows: None, kw.get("batch", 1))
                        if certified else (False, []))
        out[name] = dict(bought=bought, rounds=len({t["round"] for t in res["trace"]}), saving=saving(bought),
                         guard_fires=fires, guard_extra=extra, guard_rounds=-(-len(extra) // kw.get("batch", 1)),
                         saving_with_guard=saving(bought + extra))
    out["authorized"] = certified and not out["cuts"]["guard_fires"]
    randoms = []
    for j in range(permutations):
        order = list(range(2 * N))
        Random(seed + j).shuffle(order)
        res = run_policy(bounds, totals.__getitem__, eps=EPS, h=H, prices=prices, rule="order", order=order)
        randoms.append(saving([t["vertex"] for t in res["trace"]]))
    out["random_saving"] = float(np.mean(randoms))
    return out


def unit_panels(per_config, prices_by_config):
    """Audits of the 30 ordered pairs from per-configuration atoms."""
    out = {}
    for c, i in PAIRS:
        atoms = per_config[c]["loss"] + per_config[i]["loss"]
        capped = [[cause != "ok" for cause in row] for row in per_config[c]["cause"] + per_config[i]["cause"]]
        seconds = per_config[c]["seconds"] + per_config[i]["seconds"]
        prices = [prices_by_config[c]] * N + [prices_by_config[i]] * N
        out[f"{c}-{i}"] = audit_pair(atoms, capped, seconds, prices)
    return out


def proxy_panels(per_config):
    """Decisions of the registered stability loss of protocol v2 on the same replays (secondary)."""
    out = {}
    for c, i in PAIRS:
        totals = [sum(a) for a in per_config[c]["proxy"] + per_config[i]["proxy"]]
        out[f"{c}-{i}"] = dict(certified=max_harm(totals[:N], totals[N:], EPS) <= H)
    return out


# ---------------------------------------------------------------- commands
def plan_units(phase):
    plan = read(PLAN)
    return [(ds, u) for ds in ("euroc", "tum") for u in plan[ds][phase] if u not in plan[ds].get("excluded", {})]


def prepare(data):
    """Images and calibration of every v3 unit (no reference), frame counts and the unit plan.

    EuRoC folders hold the middle 900 stereo frames of each sequence and their
    archives are deleted after extraction; TUM folders hold the first 900
    associated frames, as in protocol v2. The SHA-256 of every prepared file
    goes to ``results/fase5/data-manifest.json.gz``."""
    data = Path(data)
    manifest_path = data / "euroc" / "manifest.json"
    manifest = read(manifest_path) if manifest_path.exists() else {}
    dev, test = euroc_split()
    counts, spans = {}, {}
    for name in datasets.EUROC_SEQUENCES:
        spans[name] = datasets.euroc_sequence(name, data / "euroc", manifest)
        manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
        counts[name] = len(frames("euroc", data / "euroc" / name)[0])
    tum = prepare_tum(data, TUM_V3 + TUM_DEV)
    plan = dict(
        seed=SEED,
        euroc=dict(dev=dev, test=test, counts=counts, spans=spans,
                   excluded={u: "fewer than 600 stereo frames" for u, c in counts.items() if c < MIN_FRAMES}),
        tum=dict(dev=list(TUM_DEV), test=list(TUM_V3), counts={u: min(tum[u], datasets.EUROC_FRAMES)
                                                              for u in TUM_V3 + TUM_DEV},
                 excluded={u: "fewer than 600 associated frames" for u in TUM_V3 if tum[u] < MIN_FRAMES}),
    )
    units = [("euroc", u) for u in datasets.EUROC_SEQUENCES] + [("tum", u) for u in TUM_V3 + TUM_DEV]
    hashes = {}
    for ds, unit in units:
        base = folder(data, ds, unit)
        for path in sorted(x for x in base.rglob("*") if x.is_file()):
            hashes[path.relative_to(data).as_posix()] = sha256_file(path)
    RESULTS.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(RESULTS / "data-manifest.json.gz", "wb", mtime=0) as stream:
        stream.write((json.dumps(hashes, indent=0, sort_keys=True) + "\n").encode())
    dump(PLAN, plan)
    return plan


def references(phase, data, refs):
    """Fetch the references of a phase and check their coverage of each window (stamps only)."""
    if phase == "test":
        test_allowed()
    out = OUT[phase] / "reference-receipt.json"
    if out.exists():
        return read(out)
    plan = read(PLAN)
    receipt = dict(references_sha256={}, coverage={})
    for ds in ("euroc", "tum"):
        for unit in plan[ds][phase]:
            if ds == "euroc":
                digest = datasets.euroc_groundtruth(unit, Path(refs) / ds, Path(data) / "euroc")
            else:
                digest = datasets.tum_groundtruth(unit, Path(refs) / ds)
            key = f"{ds}-{unit}"
            receipt["references_sha256"][key] = digest
            cover = {}
            for segment in (SEGMENT, LATER):
                from .phase3 import WINDOWS

                start, stop = WINDOWS[segment]
                if plan[ds]["counts"][unit] < stop:
                    cover[segment] = None
                    continue
                found = window_reference(ds, reference_file(refs, ds, unit), folder(data, ds, unit), segment)
                cover[segment] = len(found) / (stop - start)
            receipt["coverage"][key] = cover
    dump(out, receipt)
    return receipt


def _checked_reference(phase, ds, unit, refs):
    receipt = read(OUT[phase] / "reference-receipt.json")
    key = f"{ds}-{unit}"
    path = reference_file(refs, ds, unit)
    if sha256_file(path) != receipt["references_sha256"][key]:
        raise ValueError(f"{key}: reference hash mismatch")
    return path, receipt["coverage"][key]


def cost(record):
    """CPU seconds of the worker; a failed replay costs the wall time of its attempts."""
    return record["cpu_seconds"] if "cpu_seconds" in record else record["cold_wall_seconds"]


def config_atoms(runner, ds, ref, d, cfg):
    nominal = runner.get(SEGMENT, cfg, -1)
    out = dict(loss=[], cause=[], ate=[], seconds=[], wall=[], proxy=[], nominal_seconds=cost(nominal))
    for r in range(N):
        rows = [runner.get(SEGMENT, cfg, atom_seed(r, k)) for k in range(K)]
        parts = [atom(x, ref, d) for x in rows]
        out["loss"].append([p["loss"] for p in parts])
        out["cause"].append([p["cause"] for p in parts])
        out["ate"].append([p["ate"] for p in parts])
        out["seconds"].append([cost(x) for x in rows])
        out["wall"].append([x["cold_wall_seconds"] for x in rows])
        out["proxy"].append([proxy_loss(nominal, x, ds) for x in rows])
    return out


def panel(phase, ds, unit, data, vocab):
    """Run the panel replays of one unit (nominal and the 24 perturbation seeds per configuration).

    They use no reference, and ``unit`` takes them from the cache. Outcome
    seeds are never run here."""
    if phase == "test":
        test_allowed()
    if (ds, unit) not in plan_units(phase):
        raise ValueError(f"{ds}-{unit} is not a {phase} unit of the plan")
    runner = Replays(ds, folder(data, ds, unit), vocab, OUT[phase])
    for cfg in range(len(CONFIGS)):
        for seed in [-1] + [atom_seed(r, k) for r in range(N) for k in range(K)]:
            runner.get(SEGMENT, cfg, seed)
    return len(runner.calls)


def run_unit(phase, ds, unit, data, refs, vocab):
    """The 30 audits of one unit; writes ``decisions/<dataset>-<unit>.json``."""
    if phase == "test":
        test_allowed()
    if (ds, unit) not in plan_units(phase):
        raise ValueError(f"{ds}-{unit} is not a {phase} unit of the plan")
    path, cover = _checked_reference(phase, ds, unit, refs)
    if cover[SEGMENT] is None or cover[SEGMENT] < COVERAGE_MIN:
        raise ValueError(f"{ds}-{unit}: the reference covers too little of the audit window")
    target = records(phase, ds) / "decisions" / f"{ds}-{unit}.json"
    if target.exists():
        return read(target)
    value = eta(ds, phase)
    d = scale(value)
    ref = window_reference(ds, path, folder(data, ds, unit), SEGMENT)
    runner = Replays(ds, folder(data, ds, unit), vocab, OUT[phase])
    per_config = {c: config_atoms(runner, ds, ref, d, c) for c in range(len(CONFIGS))}
    prices = {c: float(np.mean([s[k] for s in per_config[c]["seconds"] for k in range(K - 1)])) for c in per_config}
    record = dict(
        protocol="v3", phase=phase, dataset=ds, unit=unit, eta=value, provisional=ETA[ds] is None, scale=d,
        coverage=cover,
        configs=[list(c) for c in CONFIGS], prices=prices,
        atoms={str(c): v for c, v in per_config.items()},
        pairs=unit_panels(per_config, prices),
        proxy=proxy_panels(per_config),
        replays=len(runner.calls),
    )
    dump(target, record)
    return record


def eligible(phase):
    """Units of the plan whose reference covers at least COVERAGE_MIN of the audit window."""
    cover = read(OUT[phase] / "reference-receipt.json")["coverage"]
    return [(ds, u) for ds, u in plan_units(phase)
            if cover[f"{ds}-{u}"][SEGMENT] is not None and cover[f"{ds}-{u}"][SEGMENT] >= COVERAGE_MIN]


def require_decisions(phase, ds, unit):
    """The unit's decision must be committed; in test, the decisions of every eligible unit."""
    units = eligible(phase) if phase == "test" else [(ds, unit)]
    for d, u in units:
        path = records(phase, d) / "decisions" / f"{d}-{u}.json"
        if not committed(path):
            raise RuntimeError(f"{path} is not committed")
    return read(records(phase, ds) / "decisions" / f"{ds}-{unit}.json")


def harm(outcomes, c, i, value):
    """Outcome of one ordered pair on one window from the independent nominal runs.

    Harmful when the candidate's mean coverage drops by more than COVERAGE_DROP,
    or its mean ATE exceeds the incumbent's by more than eta, or it has no ATE
    (fewer than three runs with one) where the incumbent has. When neither has
    an ATE and coverage does not drop, the outcome is undetermined (None)."""
    a, b = outcomes[str(c)], outcomes[str(i)]
    dq = a["coverage"] - b["coverage"]
    drop = dq < -COVERAGE_DROP
    if a["ate"] is None or b["ate"] is None:
        harmful = True if drop or (a["ate"] is None and b["ate"] is not None) else (False if a["ate"] is not None
                                                                                    else None)
        return dict(delta_ate=None, delta_coverage=dq, harmful=harmful)
    da = a["ate"] - b["ate"]
    return dict(delta_ate=da, delta_coverage=dq, harmful=bool(da > value or drop))


def outcome(phase, ds, unit, data, refs, vocab):
    """Independent nominal runs after the decision is committed; harm of every ordered pair."""
    if phase == "test":
        test_allowed()
    record = require_decisions(phase, ds, unit)
    decision = records(phase, ds) / "decisions" / f"{ds}-{unit}.json"
    path, cover = _checked_reference(phase, ds, unit, refs)
    runner = Replays(ds, folder(data, ds, unit), vocab, OUT[phase])
    result = dict(decision_sha256=sha256_file(decision), windows={})
    for segment in (SEGMENT, LATER):
        if cover[segment] is None or cover[segment] < COVERAGE_MIN:
            result["windows"][segment] = None
            continue
        ref = window_reference(ds, path, folder(data, ds, unit), segment)
        per_config = {}
        for c in range(len(CONFIGS)):
            runs = [atom(runner.get(segment, c, s), ref, scale(record["eta"])) for s in REPEATS]
            ates = [r["ate"] for r in runs if r["ate"] is not None]
            per_config[str(c)] = dict(
                runs=[dict(ate=r["ate"], q=r["q"], cause=r["cause"]) for r in runs],
                ate=float(np.mean(ates)) if len(ates) >= 3 else None,
                coverage=float(np.mean([r["q"] for r in runs])),
            )
        result["windows"][segment] = dict(
            configs=per_config,
            pairs={f"{c}-{i}": harm(per_config, c, i, record["eta"]) for c, i in PAIRS},
        )
    dump(records(phase, ds) / "outcomes" / f"{ds}-{unit}.json", result)
    return result


def latency_plan(ds, unit):
    """The ordered pair and the order of the three schedules, fixed by the unit's name."""
    digest = int(hashlib.sha256(f"{SEED}-{ds}-{unit}".encode()).hexdigest(), 16)
    pair = PAIRS[digest % len(PAIRS)]
    order = list(SCHEDULES)
    Random(digest).shuffle(order)
    return pair, order


def latency(phase, ds, unit, data, refs, vocab, workers=WORKERS):
    """Elapsed time of the three schedules with ``workers`` concurrent replays, each on fresh replays."""
    if phase == "test":
        test_allowed()
    if ETA[ds] is None:
        raise RuntimeError(f"latency runs only with the calibrated eta of {ds}")
    target = OUT[phase] / "latency" / f"{ds}-{unit}.json"
    if target.exists():
        return read(target)
    stale = [s for s in SCHEDULES if (OUT[phase] / "latency" / s / "replays" / ds / unit).exists()]
    if stale:
        # Cached replays would make the elapsed time meaningless.
        raise RuntimeError(f"{ds}-{unit}: an interrupted latency run left replays in {stale}; remove them and record it")
    record = require_decisions(phase, ds, unit)
    path, _ = _checked_reference(phase, ds, unit, refs)
    ref = window_reference(ds, path, folder(data, ds, unit), SEGMENT)
    d = scale(record["eta"])
    pair, order = latency_plan(ds, unit)
    cfgs = [pair[0]] * N + [pair[1]] * N
    prices = [record["prices"][str(c)] for c in cfgs]
    out = dict(pair=list(pair), order=order, workers=workers, schedules={})
    for schedule in order:
        runner = Replays(ds, folder(data, ds, unit), vocab, OUT[phase] / "latency" / schedule)
        atoms = [[None] * K for _ in range(2 * N)]
        info = [[None] * K for _ in range(2 * N)]

        def run(cells, pool):
            def one(cell):
                r, k = cell
                x = runner.get(SEGMENT, cfgs[r], atom_seed(r % N, k))
                return cell, atom(x, ref, d), x
            for (r, k), a, x in pool.map(one, cells):
                atoms[r][k] = a["loss"]
                info[r][k] = dict(cause=a["cause"], seconds=cost(x), wall=x["cold_wall_seconds"])

        tick = time.perf_counter()
        with ThreadPoolExecutor(workers) as pool:
            if schedule == "full":
                run([(r, k) for r in range(2 * N) for k in range(K)], pool)
                totals = [sum(a) for a in atoms]
                certified = max_harm(totals[:N], totals[N:], EPS) <= H
                bought = list(range(2 * N))
                fires = certified and any(
                    sum(info[r][k]["cause"] != "ok" for r in range(a * N, (a + 1) * N) for k in range(K)) >= HALF
                    for a in (0, 1))
                extra = []
            else:
                run([(r, k) for r in range(2 * N) for k in range(K - 1)], pool)
                batch = 1 if schedule == "cuts" else workers
                bounds = [(sum(a[: K - 1]), sum(a[: K - 1]) + WIDTH) for a in atoms]

                def reveal_many(rows):
                    run([(r, K - 1) for r in rows], pool)
                    return [sum(atoms[r]) for r in rows]

                res = run_policy(bounds, None, eps=EPS, h=H, prices=prices, rule="cuts", batch=batch,
                                 reveal_many=reveal_many)
                certified, bought = res["accept"], [t["vertex"] for t in res["trace"]]
                fires, extra = False, []
                if certified:
                    capped = [[info[r][k]["cause"] != "ok" if info[r][k] else None for k in range(K)]
                              for r in range(2 * N)]

                    def buy(rows):
                        run([(r, K - 1) for r in rows], pool)
                        for r in rows:
                            capped[r][K - 1] = info[r][K - 1]["cause"] != "ok"

                    fires, extra = guard(capped, bought, prices, buy, batch)
        elapsed = time.perf_counter() - tick
        out["schedules"][schedule] = dict(
            elapsed=elapsed, certified=certified, authorized=certified and not fires, bought=bought, extra=extra,
            replays=sum(x is not None for row in atoms for x in row),
            replay_seconds=sum(x["seconds"] for row in info for x in row if x),
            replay_wall=sum(x["wall"] for row in info for x in row if x),
        )
    dump(target, out)
    return out


# ---------------------------------------------------------------- development rule
def calibrate(phase="dev"):
    """eta and D for EuRoC from the development units, by the rule fixed in decision D10.

    Start at 0.010 m. Double eta while (a) the 90th percentile of |ATE_r - ATE_r'|
    over pairs of independent nominal runs of the same configuration on the
    audit window exceeds eta / 2, or (b) more than 20% of the development atoms
    with an ATE reach D = 0.7 eta / 0.03; at most three times. Atoms without an
    ATE are capped whatever eta is and do not enter (b)."""
    plan = read(PLAN)
    root = OUT[phase] / "provisional"
    noise, atoms = [], []
    for unit in plan["euroc"][phase]:
        out = read(root / "outcomes" / f"euroc-{unit}.json")
        dec = read(root / "decisions" / f"euroc-{unit}.json")
        window = out["windows"][SEGMENT]
        for cfg in window["configs"].values():
            ates = [r["ate"] for r in cfg["runs"] if r["ate"] is not None]
            noise += [abs(x - y) for x, y in combinations(ates, 2)]
        for cfg in dec["atoms"].values():
            atoms += [a for row in cfg["ate"] for a in row if a is not None]
    out = dict(calibration_rule(noise, atoms), units=plan["euroc"][phase])
    dump(OUT[phase] / "eta.json", out)
    return out


def calibration_rule(noise, ates):
    """The doubling rule of :func:`calibrate` on run-to-run differences and atom ATEs (metres)."""
    p90 = float(np.quantile(noise, NOISE_QUANTILE))
    value, steps = ETA_START, []
    while True:
        d = scale(value)
        capped = sum(a >= d for a in ates) / len(ates)
        steps.append(dict(eta=value, scale=d, noise_p90=p90, capped=capped))
        if (p90 <= value / 2 and capped <= SATURATION_LIMIT) or len(steps) > MAX_DOUBLINGS:
            break
        value *= 2
    return dict(eta=steps[-1]["eta"], scale=steps[-1]["scale"], steps=steps, noise_pairs=len(noise), atoms=len(ates))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("prepare")
    s.add_argument("--data", type=Path, required=True)
    r = sub.add_parser("references")
    r.add_argument("--phase", choices=OUT, required=True)
    r.add_argument("--data", type=Path, required=True)
    r.add_argument("--refs", type=Path, required=True)
    for name in ("unit", "outcome", "latency"):
        u = sub.add_parser(name)
        u.add_argument("--phase", choices=OUT, required=True)
        u.add_argument("--dataset", choices=("euroc", "tum"), required=True)
        u.add_argument("--unit", required=True)
        u.add_argument("--data", type=Path, required=True)
        u.add_argument("--refs", type=Path, required=True)
        u.add_argument("--vocab", type=Path, required=True)
    sub.add_parser("calibrate")
    w = sub.add_parser("panel", help="panel replays of one unit, without reference")
    w.add_argument("--phase", choices=OUT, required=True)
    w.add_argument("--dataset", choices=("euroc", "tum"), required=True)
    w.add_argument("--unit", required=True)
    w.add_argument("--data", type=Path, required=True)
    w.add_argument("--vocab", type=Path, required=True)
    a = p.parse_args()
    if a.command == "prepare":
        print(json.dumps(prepare(a.data), indent=1))
    elif a.command == "references":
        print(json.dumps(references(a.phase, a.data, a.refs)["coverage"], indent=1))
    elif a.command == "calibrate":
        print(json.dumps(calibrate(), indent=1))
    elif a.command == "panel":
        print(panel(a.phase, a.dataset, a.unit, a.data, a.vocab))
    else:
        fn = dict(unit=run_unit, outcome=outcome, latency=latency)[a.command]
        fn(a.phase, a.dataset, a.unit, a.data, a.refs, a.vocab)


if __name__ == "__main__":
    main()

"""Protocol v2 study driver (docs/protocolo-v2.md): units, search, panels, evaluation.

Development writes to ``results/fase3`` and test to ``results/fase4``.  Images
live outside the repository (``--data``); reference trajectories are fetched
only by ``references``, which refuses to run unless every decision of the phase
is committed and unchanged in git.

    python -m experiments.phase3_study prepare-tum --data DATA
    python -m experiments.phase3_study place-check --data DATA --out results/fase3
    python -m experiments.phase3_study lottery --data DATA --out results/fase3
    python -m experiments.phase3_study archive --dataset kitti --unit 00 ...
    python -m experiments.phase3_study unit --phase dev --dataset kitti --unit 01 ...
    python -m experiments.phase3_study evaluate --phase dev --dataset kitti --unit 01 ...
    python -m experiments.phase3_study references --phase dev --refs REFS ...
    python -m experiments.phase3_study geometry --phase dev --refs REFS ...
"""

import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import subprocess
import time

import numpy as np

from pilot.common import CONFIGS, aligned_rmse, dump
from prism import breaking_gamma, diagonal_harm, max_harm, run_policy, sweep_cost
from prism.certificate import refutation_cost

from . import datasets
from .phase3 import BACKENDS, WINDOWS, Replays, associate, frames, gray, poses

# ---------------------------------------------------------------- protocol v2
N, K, H = 8, 3, 2  # rows per arm, atoms per row, tolerated harmful pairs
EPS = 90  # 0.03 per atom, in thousandths summed over three atoms
WIDTH = 1000  # interval of the pending atom
CONTROL = (1, 4)  # (900, 28) against (2100, 12), audited when both arms agree
SEARCH_SEED, ORDER_SEED = 73, 137
RULES = ("cuts", "balance", "rounds", "cheapest", "random")
MIN_FRAMES = 900
ETA = {"kitti": 0.20, "tum": 0.005}  # metres of common-support ATE
COVERAGE_DROP = 0.05

KITTI_SOURCE = "00"
KITTI_DEV = ("01", "07", "08")
KITTI_TEST = ("02", "05", "06", "09", "10")
KITTI_NOGT = ("11", "12", "13", "15", "16", "18", "19", "21")
KITTI_NOGT_DEV = 2
TUM_CANDIDATES = (
    "freiburg1_360", "freiburg1_desk", "freiburg1_desk2", "freiburg1_floor",
    "freiburg1_plant", "freiburg1_room", "freiburg1_rpy", "freiburg1_teddy",
    "freiburg1_xyz", "freiburg2_360_hemisphere", "freiburg2_desk",
    "freiburg2_large_no_loop", "freiburg2_large_with_loop", "freiburg2_pioneer_360",
    "freiburg2_pioneer_slam", "freiburg2_pioneer_slam2", "freiburg2_pioneer_slam3",
    "freiburg2_rpy", "freiburg2_xyz", "freiburg3_cabinet", "freiburg3_large_cabinet",
    "freiburg3_long_office_household", "freiburg3_nostructure_texture_far",
    "freiburg3_nostructure_texture_near_withloop", "freiburg3_structure_notexture_far",
    "freiburg3_structure_notexture_near", "freiburg3_structure_texture_far",
    "freiburg3_structure_texture_near", "freiburg3_teddy",
)  # fmt: skip

# Place check: ORB on the left image, one frame in 20 over [0, 900).
PLACE_STEP, PLACE_FEATURES, PLACE_RATIO, PLACE_INLIERS = 20, 1000, 0.8, 150

POOL = np.array([[(n - 900) / 1200, (fast - 12) / 16] for n, fast in CONFIGS])
PROTOCOL = Path(__file__).resolve().parents[1] / "docs" / "protocolo-v2.md"
UNITS = PROTOCOL.parents[1] / "results" / "fase3" / "units.json"  # the sealed lottery
REGISTRATION = PROTOCOL.parent / "osf" / "registro.txt"  # OSF link, committed by hand (section 7.4)
SEAL = PROTOCOL.parent / "osf" / "sello.txt"


def atom_seed(row, atom):
    return 5000 + 10 * row + atom


def tum_place(name):
    if name.startswith("freiburg2_pioneer"):
        return "freiburg2_pioneer"
    return name.split("_")[0]


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def folder(data, dataset, unit):
    return Path(data) / dataset / unit


# ---------------------------------------------------------------- data and units
def prepare_tum(data, names=TUM_CANDIDATES):
    """Download TUM candidates, count associated frames, keep only [0, 900)."""
    out = Path(data) / "tum"
    manifest_path = out / "manifest.json"
    counts_path = out / "frame-counts.json"
    counts = read(counts_path) if counts_path.exists() else {}
    for name in names:
        if name in counts:
            continue
        manifest = read(manifest_path) if manifest_path.exists() else {}
        datasets.tum_sequence(name, out, manifest)
        out.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
        rows = associate(out / name)
        counts[name] = len(rows)
        keep = {r for _, r, _ in rows[:MIN_FRAMES]} | {d for _, _, d in rows[:MIN_FRAMES]}
        for sub in ("rgb", "depth"):
            for path in (out / name / sub).iterdir():
                if f"{sub}/{path.name}" not in keep:
                    path.unlink()
        counts_path.write_text(json.dumps(counts, indent=1, sort_keys=True) + "\n")
    return counts


def _orb(path):
    import cv2

    detector = cv2.ORB_create(nfeatures=PLACE_FEATURES)
    keypoints, descriptors = detector.detectAndCompute(gray(path), None)
    return np.float32([k.pt for k in keypoints]), descriptors


def _inliers(a, b):
    import cv2

    (pa, da), (pb, db) = a, b
    if da is None or db is None or len(da) < 8 or len(db) < 8:
        return 0
    matches = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(da, db, k=2)
    good = [m for m, *rest in matches if rest and m.distance < PLACE_RATIO * rest[0].distance]
    if len(good) < 8:
        return 0
    x = np.float32([pa[m.queryIdx] for m in good])
    y = np.float32([pb[m.trainIdx] for m in good])
    fundamental, mask = cv2.findFundamentalMat(x, y, cv2.FM_RANSAC, 1.0, 0.999)
    # Without a fundamental matrix there are no inliers. OpenCV 5.1 still returns a
    # mask in that case, filled with uninitialised bytes (deviation 1, decisiones.md).
    if fundamental is None or mask is None:
        return 0
    return int((np.asarray(mask).ravel() > 0).sum())


def place_check(data):
    """Image-only overlap check between KITTI sequences (protocol v2, section 2)."""
    import cv2

    cv2.setRNGSeed(0)
    eligible = KITTI_TEST + KITTI_NOGT
    everything = (KITTI_SOURCE,) + KITTI_DEV + eligible
    features = {}
    for seq in everything:
        stop = WINDOWS["search"][1] if seq == KITTI_SOURCE else MIN_FRAMES
        base = folder(data, "kitti", seq) / "image_0"
        features[seq] = [_orb(base / f"{i:06}.png") for i in range(0, stop, PLACE_STEP)]
    pairs = {}
    for x, y in combinations(everything, 2):
        if x not in eligible and y not in eligible:
            continue
        tic = time.perf_counter()
        best = max(_inliers(a, b) for a in features[x] for b in features[y])
        pairs[f"{x}-{y}"] = dict(max_inliers=best, seconds=time.perf_counter() - tic)
    return dict(
        step=PLACE_STEP,
        features=PLACE_FEATURES,
        ratio=PLACE_RATIO,
        threshold=PLACE_INLIERS,
        opencv=cv2.__version__,
        pairs=pairs,
    )


def lottery(seal, place, tum_counts):
    """Assign units to development and test. Deterministic given the seal."""
    same = [
        tuple(k.split("-")) for k, v in place["pairs"].items() if v["max_inliers"] >= PLACE_INLIERS
    ]
    dev_places = {KITTI_SOURCE, *KITTI_DEV}
    moved = sorted({x if y in dev_places else y for x, y in same if (x in dev_places) != (y in dev_places)})
    rng = Random(int(seal[:16], 16))
    nogt = [s for s in sorted(KITTI_NOGT) if s not in moved]
    extra = sorted(rng.sample(nogt, max(0, KITTI_NOGT_DEV - len(set(moved) & set(KITTI_NOGT)))))
    kitti_dev = sorted(set(KITTI_DEV) | set(moved) | set(extra))
    kitti_test = [s for s in KITTI_TEST + KITTI_NOGT if s not in kitti_dev]
    # Test sequences that share a place form one analysis group (union-find).
    parent = {s: s for s in kitti_test}

    def root(s):
        while parent[s] != s:
            s = parent[s]
        return s

    for x, y in same:
        if x in parent and y in parent:
            parent[root(y)] = root(x)
    eligible = sorted(n for n, c in tum_counts.items() if c >= MIN_FRAMES)
    shuffled = list(eligible)
    rng.shuffle(shuffled)
    tum_dev = sorted(shuffled[: len(shuffled) // 2])
    tum_test = sorted(shuffled[len(shuffled) // 2 :])
    return dict(
        seal=seal,
        kitti=dict(
            source=KITTI_SOURCE,
            dev=kitti_dev,
            test=kitti_test,
            moved_to_dev=moved,
            groups={s: root(s) for s in kitti_test},
            reference=sorted(s for s in (KITTI_SOURCE, *kitti_dev, *kitti_test) if int(s) <= 10),
        ),
        tum=dict(
            eligible=eligible,
            counts=tum_counts,
            dev=tum_dev,
            test=tum_test,
            groups={n: tum_place(n) for n in eligible},
            reference=eligible,
        ),
    )


# ---------------------------------------------------------------- search
def context(dataset, path):
    _, paths = frames(dataset, path)
    img = gray(paths[WINDOWS["search"][0]][0]) / 255
    return [float(img.mean()), float(img.std())]


def archive(dataset, unit, data, vocab, out, backend="orb"):
    """All six configurations on the search window: the transfer archive of a unit."""
    target = Path(out) / "archive" / f"{dataset}-{unit}.json"
    if target.exists():
        return read(target)
    runner = Replays(dataset, folder(data, dataset, unit), vocab, out, backend=backend)
    losses = [runner.loss("search", cfg, SEARCH_SEED) for cfg in range(len(CONFIGS))]
    record = dict(
        dataset=dataset,
        backend=backend,
        unit=unit,
        context=context(dataset, folder(data, dataset, unit)),
        losses=losses,
        calls=runner.calls,
    )
    dump(target, record)
    return record


def sources_for(dataset, unit, units, dev_out):
    from research_grasping.contextual_transfer.model import Source

    names = list(units[dataset]["dev"])
    if dataset == "kitti":  # the Open3D backend runs on TUM only
        names = [units["kitti"]["source"]] + names
    out = []
    for name in names:
        if name == unit:
            continue
        rec = read(Path(dev_out) / "archive" / f"{dataset}-{name}.json")
        out.append(Source(name, np.array(rec["context"]), POOL, -np.array(rec["losses"]) / 1000, 0.0))
    return out, [n for n in names if n != unit]


def search(dataset, unit, data, vocab, out, sources, backend="orb"):
    """The pilot's search with a 300-frame window: three queries per arm."""
    from research_grasping.contextual_transfer.model import AdaptiveTransfer

    runner = Replays(dataset, folder(data, dataset, unit), vocab, out, backend=backend)
    ctx = np.array(context(dataset, folder(data, dataset, unit)))
    arms = {}
    for arm, src in [("local", []), ("transfer", sources)]:
        tic = time.perf_counter()
        model = AdaptiveTransfer(
            ctx,
            src,
            target_time=1.0,
            dimension=2,
            length_scale=0.55,
            noise_variance=0.015**2,
            amplitude=0.2,
        )
        indices, losses = [], []
        compute = time.perf_counter() - tic
        begin = len(runner.calls)
        for _ in range(3):
            tic = time.perf_counter()
            remaining = [i for i in range(len(POOL)) if i not in indices]
            cfg = 2 if not indices else remaining[int(np.argmax(model.acquisition(POOL[remaining])))]
            compute += time.perf_counter() - tic
            loss = runner.loss("search", cfg, SEARCH_SEED)
            tic = time.perf_counter()
            model.observe(POOL[cfg], -loss / 1000)
            indices.append(cfg)
            losses.append(loss)
            compute += time.perf_counter() - tic
        tic = time.perf_counter()
        mean, _ = model.predict(POOL)
        arms[arm] = dict(
            config=int(np.argmax(mean)),
            indices=indices,
            losses=losses,
            means=[float(m) for m in mean],
            calls=runner.calls[begin:],
            bo_seconds=compute + time.perf_counter() - tic,
        )
    used = sorted(set(runner.requests))
    return dict(
        context=ctx.tolist(),
        arms=arms,
        replays=len(used),
        seconds=sum(runner.stored(*r)["cold_wall_seconds"] for r in used),
    )


# ---------------------------------------------------------------- panel
def audit(runner, pair):
    """The full panel (2 nominals + 2N rows x K atoms) and every rule on it."""
    cfgs = [pair[0]] * N + [pair[1]] * N
    atoms = [[runner.loss("audit", c, atom_seed(r % N, k)) for k in range(K)] for r, c in enumerate(cfgs)]
    secs = [[runner.seconds("audit", c, atom_seed(r % N, k)) for k in range(K)] for r, c in enumerate(cfgs)]
    nominal = {c: runner.seconds("audit", c, -1) for c in pair}
    bounds = [(sum(a[: K - 1]), sum(a[: K - 1]) + WIDTH) for a in atoms]
    totals = [sum(a) for a in atoms]
    mandatory = sum(nominal.values()) + sum(sum(s[: K - 1]) for s in secs)
    full = mandatory + sum(s[K - 1] for s in secs)
    by_cfg = {c: np.mean([s[k] for s, cc in zip(secs, cfgs) if cc == c for k in range(K - 1)]) for c in pair}
    prices = [float(by_cfg[c]) for c in cfgs]
    order = list(range(2 * N))
    Random(ORDER_SEED).shuffle(order)
    rules = {}
    for rule in RULES:
        kwargs = dict(rule="order", order=order) if rule == "random" else dict(rule=rule)
        result = run_policy(bounds, lambda i: totals[i], eps=EPS, h=H, prices=prices, **kwargs)
        bought = [t["vertex"] for t in result["trace"]]
        rules[rule] = dict(
            accept=result["accept"],
            reason=result["reason"],
            bought=bought,
            replays=2 + 2 * N * (K - 1) + len(bought),
            seconds=mandatory + sum(secs[v][K - 1] for v in bought),
        )
    decisions = {r["accept"] for r in rules.values()}
    if len(decisions) != 1:
        raise RuntimeError("Exact rules disagree on the decision")
    accept = decisions.pop()
    a, b = totals[:N], totals[N:]
    gamma = breaking_gamma(a, b, EPS, H)
    hindsight = (
        sweep_cost(bounds, totals, EPS, H, prices)
        if accept
        else refutation_cost(bounds, totals, EPS, H, prices)
    )
    return dict(
        pair=list(pair),
        configs=[list(CONFIGS[c]) for c in pair],
        atoms=atoms,
        atom_seconds=secs,
        nominal_seconds={str(c): s for c, s in nominal.items()},
        bounds=bounds,
        totals=totals,
        prices=prices,
        random_order=order,
        accept=accept,
        rules=rules,
        full=dict(replays=2 + 2 * N * K, seconds=full),
        hindsight_price=hindsight,
        max_harm=max_harm(a, b, EPS),
        diagonal_harm=diagonal_harm(a, b, EPS),
        independent_harm=sum(x > y + EPS for x in a for y in b) / (N * N),
        # breaking_gamma is exact (int, Fraction or None); JSON keeps a float and the ratio.
        breaking_gamma=None if gamma is None else float(gamma),
        breaking_gamma_exact=None if gamma is None else str(gamma),
        saving=(full - rules["cuts"]["seconds"]) / full,
    )


def test_allowed():
    """Section 7: no test run before the OSF registration is committed and the protocol matches its seal."""
    if not (REGISTRATION.exists() and REGISTRATION.read_text().strip() and committed(REGISTRATION)):
        raise RuntimeError(f"Protocol v2, section 7.4: commit the OSF registration in {REGISTRATION} first")
    if SEAL.read_text().split()[0] != sha256_file(PROTOCOL):
        raise RuntimeError("The protocol differs from its seal")


def run_unit(phase, dataset, unit, data, vocab, out, dev_out, units, backend="orb"):
    if phase == "test":
        test_allowed()
    target = Path(out) / "decisions" / f"{dataset}-{unit}.json"
    if target.exists():
        raise FileExistsError(f"Refusing to replace sealed decisions: {target}")
    src, names = sources_for(dataset, unit, units, dev_out)
    found = search(dataset, unit, data, vocab, out, src, backend)
    pair = (found["arms"]["transfer"]["config"], found["arms"]["local"]["config"])
    coincidence = pair[0] == pair[1]
    runner = Replays(dataset, folder(data, dataset, unit), vocab, out, backend=backend)
    panel = audit(runner, CONTROL if coincidence else pair)
    dump(
        target,
        dict(
            phase=phase,
            backend=backend,
            dataset=dataset,
            unit=unit,
            archive=names,
            search=found,
            recommended=list(pair),
            coincidence=coincidence,
            panel=panel,
        ),
    )


# ---------------------------------------------------------------- evaluation
def committed(path):
    """True when ``path`` is tracked and identical to HEAD."""
    root = PROTOCOL.parents[1]
    rel = Path(path).resolve().relative_to(root)
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(rel)], cwd=root, capture_output=True)
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(rel)], cwd=root)
    return tracked.returncode == 0 and clean.returncode == 0


def evaluate(dataset, unit, data, vocab, out, backend="orb"):
    """Nominal test-window replays of both audited configurations, plus a repeat of each."""
    decision = Path(out) / "decisions" / f"{dataset}-{unit}.json"
    if not committed(decision):
        raise RuntimeError(f"Commit {decision} before evaluating")
    pair = read(decision)["panel"]["pair"]
    runner = Replays(dataset, folder(data, dataset, unit), vocab, out, backend=backend)
    for cfg in pair:
        for seed in (-1, -2):
            runner.get("test", cfg, seed)
    dump(
        Path(out) / "evaluation" / f"{dataset}-{unit}.json",
        dict(decisions_sha256=sha256_file(decision), calls=runner.calls),
    )


def references(phase_out, units_key, units, refs, scope=("kitti", "tum")):
    """Fetch references for the units of a phase after every decision is committed.

    ``scope`` lists the datasets of the backend (Open3D runs on TUM only).
    """
    receipt_path = Path(phase_out) / "reference-receipt.json"
    if receipt_path.exists():
        return read(receipt_path)
    sealed, hashes = {}, {}
    for dataset in scope:
        for unit in units[dataset][units_key]:
            if unit not in units[dataset]["reference"]:
                continue
            decision = Path(phase_out) / "decisions" / f"{dataset}-{unit}.json"
            if not committed(decision):
                raise RuntimeError(f"{decision} is not committed")
            sealed[f"{dataset}-{unit}"] = sha256_file(decision)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=PROTOCOL.parents[1], capture_output=True, text=True).stdout.strip()
    for key in sealed:
        dataset, unit = key.split("-", 1)
        fetch = datasets.kitti_poses if dataset == "kitti" else datasets.tum_groundtruth
        hashes[key] = fetch(unit, Path(refs) / dataset)
    receipt = dict(commit=head, decisions_sha256=sealed, references_sha256=hashes)
    dump(receipt_path, receipt)
    return receipt


def _tum_reference(path, stamps, max_difference=0.02):
    rows = np.array(
        [list(map(float, line.split()[:4])) for line in Path(path).read_text().splitlines()
         if line.strip() and not line.startswith("#")]
    )
    t = rows[:, 0]
    out = {}
    for i, s in enumerate(stamps):
        j = int(np.searchsorted(t, s))
        best = min((k for k in (j - 1, j) if 0 <= k < len(t)), key=lambda k: abs(t[k] - s))
        if abs(t[best] - s) < max_difference:
            out[i] = rows[best, 1:4]
    return out


def _positions(record, dataset, reference):
    """{frame index: (estimate, reference)} positions for valid, referenced frames."""
    track = poses(record)
    if dataset == "kitti":
        gt = np.loadtxt(reference).reshape(-1, 3, 4)
        return {i: (p[:, 3], gt[i][:, 3]) for i, p in track.items()}
    ref = _tum_reference(reference, record.get("stamps", []))
    first = record["first"]
    return {i: (p[:, 3], ref[i - first]) for i, p in track.items() if i - first in ref}


def compare(dataset, transfer, local, reference):
    a, b = _positions(transfer, dataset, reference), _positions(local, dataset, reference)
    ids = sorted(a.keys() & b.keys())
    frames_ = len(transfer["poses_wc"]) or WINDOWS["test"][1] - WINDOWS["test"][0]
    delta_q = (len(poses(transfer)) - len(poses(local))) / frames_
    out = dict(n_common=len(ids), delta_coverage=delta_q)
    if len(ids) < 6:
        harmful = True if delta_q < -COVERAGE_DROP else None  # undefined without common support
        return dict(out, transfer_ate=None, local_ate=None, delta_ate=None, relative=None, harmful=harmful)
    ta, _ = aligned_rmse(np.array([a[i][0] for i in ids]), np.array([a[i][1] for i in ids]))
    lb, _ = aligned_rmse(np.array([b[i][0] for i in ids]), np.array([b[i][1] for i in ids]))
    d = ta - lb
    return dict(
        out,
        transfer_ate=ta,
        local_ate=lb,
        delta_ate=d,
        relative=d / lb if lb > 0 else None,
        harmful=bool(d > ETA[dataset] or delta_q < -COVERAGE_DROP),
    )


def geometry(dataset, unit, data, out, refs, backend="orb"):
    receipt = read(Path(out) / "reference-receipt.json")
    key = f"{dataset}-{unit}"
    decision = Path(out) / "decisions" / f"{key}.json"
    if sha256_file(decision) != receipt["decisions_sha256"][key]:
        raise ValueError("Decision seal mismatch")
    reference = Path(refs) / dataset / f"{unit}.txt"
    if sha256_file(reference) != receipt["references_sha256"][key]:
        raise ValueError("Reference hash mismatch")
    pair = read(decision)["panel"]["pair"]
    runner = Replays(dataset, folder(data, dataset, unit), "unused", out, backend=backend)
    t, l = (runner.stored("test", c, -1) for c in pair)
    tr, lr = (runner.stored("test", c, -2) for c in pair)
    dump(
        Path(out) / "geometry" / f"{key}.json",
        dict(
            pair=pair,
            transfer_vs_local=compare(dataset, t, l, reference),
            local_repeat=compare(dataset, lr, l, reference),
            transfer_repeat=compare(dataset, tr, t, reference),
        ),
    )


# ---------------------------------------------------------------- CLI
def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)
    commands = {}
    for name in ("prepare-tum", "place-check", "lottery", "archive", "unit", "evaluate", "references", "geometry"):
        commands[name] = c = sub.add_parser(name)
        c.add_argument("--data", type=Path, required=True)
        c.add_argument("--out", type=Path, default=Path("results/fase3"))
        if name in ("archive", "unit", "evaluate", "geometry"):
            c.add_argument("--dataset", choices=("kitti", "tum"), required=True)
            c.add_argument("--unit", required=True)
            c.add_argument("--vocab", type=Path, required=True)
            c.add_argument("--backend", choices=BACKENDS, default="orb")
        if name in ("unit", "evaluate", "references", "geometry"):
            c.add_argument("--phase", choices=("dev", "test"), required=True)
        if name in ("references", "geometry"):
            c.add_argument("--refs", type=Path, required=True)
        if name == "references":
            c.add_argument("--backend", choices=BACKENDS, default="orb")
    commands["unit"].add_argument("--dev-out", type=Path, default=Path("results/fase3"))
    a = p.parse_args()
    if getattr(a, "backend", "orb") != "orb" and getattr(a, "dataset", "tum") != "tum":
        raise ValueError("The exploratory Open3D backend runs on TUM only")
    if a.command == "prepare-tum":
        print(json.dumps(prepare_tum(a.data), indent=1))
    elif a.command == "place-check":
        dump(a.out / "place-check.json", place_check(a.data))
    elif a.command == "lottery":
        seal = (Path(__file__).resolve().parents[1] / "docs" / "osf" / "sello.txt").read_text().split()[0]
        if seal != sha256_file(PROTOCOL):
            raise RuntimeError("The protocol differs from its seal")
        counts = read(Path(a.data) / "tum" / "frame-counts.json")
        dump(a.out / "units.json", lottery(seal, read(a.out / "place-check.json"), counts))
    elif a.command == "archive":
        archive(a.dataset, a.unit, a.data, a.vocab, a.out, a.backend)
    elif a.command == "unit":
        units = read(UNITS)
        key = "dev" if a.phase == "dev" else "test"
        if a.unit not in units[a.dataset][key]:
            raise ValueError(f"{a.unit} is not a {key} unit of {a.dataset}")
        run_unit(a.phase, a.dataset, a.unit, a.data, a.vocab, a.out, a.dev_out, units, a.backend)
    elif a.command == "evaluate":
        evaluate(a.dataset, a.unit, a.data, a.vocab, a.out, a.backend)
    elif a.command == "references":
        units = read(UNITS)
        scope = ("tum",) if a.backend == "open3d" else ("kitti", "tum")
        references(a.out, "dev" if a.phase == "dev" else "test", units, a.refs, scope)
    else:
        geometry(a.dataset, a.unit, a.data, a.out, a.refs, a.backend)


if __name__ == "__main__":
    main()

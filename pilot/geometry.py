"""Held-out metric evaluation, after all target decisions are sealed."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from .audit import pairs
from .common import TARGETS, WINDOWS, aligned_rmse, digest, dump, poses
from .replays import Replays


def evaluate(record, gt):
    track = poses(record)
    ids = sorted(track)
    out = dict(
        valid=len(ids), frames=len(record["poses_wc"]), coverage=len(ids) / len(record["poses_wc"])
    )
    if len(ids) >= 6:
        rmse, ok = aligned_rmse(np.array([track[i][:, 3] for i in ids]), gt[ids, :, 3])
        out["ate_m"] = rmse if ok else None
    else:
        out["ate_m"] = None
    trans, ang = [], []
    for i in ids:
        j = i + 5
        if j not in track:
            continue

        def relative(p, q):
            return p[:, :3].T @ q[:, :3], p[:, :3].T @ (q[:, 3] - p[:, 3])

        r1, t1 = relative(track[i], track[j])
        r2, t2 = relative(gt[i], gt[j])
        trans.append(float(np.linalg.norm(t1 - t2)))
        ang.append(float(np.rad2deg(Rotation.from_matrix(r2.T @ r1).magnitude())))

    def rms(values):
        return float(np.sqrt(np.mean(np.square(values)))) if values else None

    out.update(rpe_pairs=len(trans), rpe_m=rms(trans), rpe_deg=rms(ang))
    return out


def compare(tr, lo, gt):
    a, b = poses(tr), poses(lo)
    ids = sorted(a.keys() & b.keys())
    delta_q = (len(a) - len(b)) / len(tr["poses_wc"])
    record = dict(n_common=len(ids), delta_coverage=delta_q)
    if len(ids) >= 6:
        scores = [
            aligned_rmse(np.array([arm[i][:, 3] for i in ids]), gt[ids, :, 3]) for arm in (a, b)
        ]
        if all(ok for _, ok in scores):
            ta, lb = (v for v, _ in scores)
            d = ta - lb
            return dict(
                **record,
                transfer_ate_common_m=ta,
                local_ate_common_m=lb,
                delta_ate_m=d,
                within_margins=bool(d <= 0.10 and delta_q >= -0.05),
            )
    return dict(
        **record,
        transfer_ate_common_m=None,
        local_ate_common_m=None,
        delta_ate_m=None,
        within_margins=None,
    )


def geometry(seq, data, vocab, out, reference):
    receipt = json.loads((out / "reference-receipt.json").read_text())
    for target in TARGETS:
        if digest(out / f"decisions-{target}.json") != receipt["decisions_sha256"][target]:
            raise ValueError("Decision seal mismatch")
    path = reference / f"{seq}.txt"
    if digest(path) != receipt["references"][seq]["sha256"]:
        raise ValueError("Reference hash mismatch")
    gt = np.loadtxt(path).reshape(-1, 3, 4)
    if len(gt) < WINDOWS["test"][1] or not np.isfinite(gt).all():
        raise ValueError("Invalid pose reference")
    # Public KITTI poses are world-from-left-camera, matched by frame index.
    rr = gt[:, :, :3]
    if not np.allclose(rr.transpose(0, 2, 1) @ rr, np.eye(3), atol=2e-4) or not np.allclose(
        np.linalg.det(rr), 1, atol=2e-4
    ):
        raise ValueError("Reference rotations invalid")
    decisions = json.loads((out / f"decisions-{seq}.json").read_text())
    choices = pairs(out, seq)
    runner = Replays(seq, data, vocab, out)
    tracks = {
        cfg: runner.get("test", cfg, -1)
        for cfg in sorted({i for pair in choices.values() for i in pair})
    }
    repeat = runner.get("test", choices["bo"][1], -2)
    comparisons = {}
    for name, (a, b) in choices.items():
        pick = decisions[name]["selected"]
        comparisons[name] = dict(
            pair=[a, b],
            selected=pick,
            transfer_vs_local=compare(tracks[a], tracks[b], gt),
            selected_vs_local=compare(tracks[pick], tracks[b], gt),
        )
    dump(
        out / f"geometry-{seq}.json",
        dict(
            frames=WINDOWS["test"],
            poses={c: evaluate(r, gt) for c, r in tracks.items()},
            comparisons=comparisons,
            local_repeat=evaluate(repeat, gt),
            repeat_vs_local=compare(repeat, tracks[choices["bo"][1]], gt),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("seq", choices=TARGETS)
    for key in ("data", "vocab", "out", "reference"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    geometry(a.seq, a.data, a.vocab, a.out, a.reference)

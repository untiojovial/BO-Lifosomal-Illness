"""Independent numerical check of published geometry from saved online poses and KITTI."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from .common import TARGETS, digest


def check(out, reference):
    receipt = json.loads((out / "reference-receipt.json").read_text())
    checks = 0
    for seq in TARGETS:
        path = reference / f"{seq}.txt"
        if digest(path) != receipt["references"][seq]["sha256"]:
            raise ValueError("Reference digest mismatch")
        reference_poses = np.loadtxt(path).reshape(-1, 3, 4)
        published = json.loads((out / f"geometry-{seq}.json").read_text())
        for file in sorted((out / "replays").glob(f"{seq}-test-*.json")):
            replay = json.loads(file.read_text())
            target = (
                published["local_repeat"]
                if replay["seed"] == -2
                else published["poses"][str(replay["config"])]
            )
            idx = np.array(
                [i for i, p in enumerate(replay["poses_wc"]) if p is not None], dtype=int
            )
            estimated = np.array([replay["poses_wc"][i] for i in idx]).reshape(-1, 3, 4)
            actual = reference_poses[idx + replay["first"]]
            if len(idx) >= 6:
                x, y = estimated[:, :, 3], actual[:, :, 3]
                x, y = x - x.mean(0), y - y.mean(0)
                singular = np.linalg.svd(x.T @ y, compute_uv=False)
                if singular[0] > 0 and singular[1] > 1e-9 * singular[0]:
                    rotation, _ = Rotation.align_vectors(y, x)
                    alternate_ate = np.sqrt(np.mean(np.sum((rotation.apply(x) - y) ** 2, axis=1)))
                    np.testing.assert_allclose(alternate_ate, target["ate_m"], atol=1e-9)
                else:
                    assert target["ate_m"] is None
            else:
                assert target["ate_m"] is None
            homogeneous = np.tile([0.0, 0.0, 0.0, 1.0], (len(idx), 1, 1))
            est = np.concatenate((estimated, homogeneous), axis=1)
            gt = np.concatenate((actual, homogeneous), axis=1)
            positions = {int(i): j for j, i in enumerate(idx)}
            errors = []
            for j, i in enumerate(idx):
                if i + 5 in positions:
                    k = positions[i + 5]
                    true_step = np.linalg.solve(gt[j], gt[k])
                    step = np.linalg.solve(est[j], est[k])
                    errors.append(np.linalg.solve(true_step, step))
            assert len(errors) == target["rpe_pairs"] and len(idx) == target["valid"]
            if not errors:
                assert target["rpe_m"] is None and target["rpe_deg"] is None
                checks += 1
                continue
            e = np.array(errors)
            rpe = np.sqrt(np.mean(np.sum(e[:, :3, 3] ** 2, axis=1)))
            angles = Rotation.from_matrix(e[:, :3, :3]).magnitude()
            np.testing.assert_allclose(
                [rpe, np.rad2deg(np.sqrt(np.mean(angles**2)))],
                [target["rpe_m"], target["rpe_deg"]],
                atol=1e-6,
            )
            checks += 1
    print(f"{checks} held-out trajectories matched the independent ATE/RPE calculation")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("reference", type=Path)
    args = p.parse_args()
    check(args.out, args.reference)

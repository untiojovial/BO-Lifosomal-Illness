"""Shared experimental constants and immutable intermediate records."""

import hashlib
import json
from pathlib import Path

import numpy as np

CONFIGS = [(n, fast) for n in (900, 1500, 2100) for fast in (12, 28)]
WINDOWS = {"search": (0, 24), "audit": (50, 74), "test": (110, 190)}
N, K, H = 4, 3, 1
EPS = 300  # sum of three losses, each quantized in thousandths
SOURCE, TARGETS = "00", ("01", "08")


def dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(obj, allow_nan=False, separators=(",", ":")) + "\n")
    tmp.replace(path)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def poses(record):
    return {
        record["first"] + i: np.array(v).reshape(3, 4)
        for i, v in enumerate(record["poses_wc"])
        if v is not None
    }


def aligned_rmse(x, y):
    """Rigid Kabsch fit moving positions x onto y, without scale or reflection."""
    xx, yy = x - x.mean(0), y - y.mean(0)
    u, singular, vt = np.linalg.svd(xx.T @ yy)
    sign = np.linalg.det(vt.T @ u.T)
    rotation = vt.T @ np.diag([1, 1, 1 if sign > 0 else -1]) @ u.T
    rmse = np.sqrt(np.mean(np.sum((xx @ rotation.T - yy) ** 2, axis=1)))
    return float(rmse), bool(singular[0] > 0 and singular[1] > 1e-9 * singular[0])


def proxy(nominal, disturbed):
    a, b = poses(nominal), poses(disturbed)
    ids = sorted(a.keys() & b.keys())
    q = len(ids) / len(nominal["poses_wc"])
    if len(ids) < 6:
        return 1000
    x, y = (np.array([d[i][:, 3] for i in ids]) for d in (a, b))
    rmse, _ = aligned_rmse(x, y)
    return round(1000 * (0.7 * min(1, rmse / 0.5) + 0.3 * (1 - q)))

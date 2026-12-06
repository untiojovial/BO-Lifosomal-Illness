"""Exploratory controls of the protocol v2 place check (not part of the protocol).

The sealed check declares two KITTI sequences the same place when any pair of
sampled frames reaches 150 fundamental-matrix inliers. These controls measure
how often that threshold fires on pairs whose answer is known or expected:

* ``cross_session``: 00 [0, 300) against 07 [0, 900); 07 revisits the area of 00
  on another day, although not necessarily inside these windows.
* ``different_places``: 00 [0, 300) against 01 [0, 900) (city against highway).
* ``same_sequence``: consecutive sampled frames of one sequence (20 frames apart),
  which see the same place from a few metres away.

    python -m experiments.place_controls --data <data> --out results/fase3
"""

import argparse
from pathlib import Path

import numpy as np

from pilot.common import dump

from .phase3_study import MIN_FRAMES, PLACE_INLIERS, PLACE_STEP, WINDOWS, _inliers, _orb, folder


def features(data, seq, stop):
    base = folder(data, "kitti", seq) / "image_0"
    return [_orb(base / f"{i:06}.png") for i in range(0, stop, PLACE_STEP)]


def best(a, b):
    score, i, j = max((_inliers(x, y), i, j) for i, x in enumerate(a) for j, y in enumerate(b))
    return dict(max_inliers=score, frames=[i * PLACE_STEP, j * PLACE_STEP])


def controls(data):
    import cv2

    cv2.setRNGSeed(0)
    f00 = features(data, "00", WINDOWS["search"][1])
    f07 = features(data, "07", MIN_FRAMES)
    f01 = features(data, "01", MIN_FRAMES)
    same = {}
    for seq, feats in (("07", f07), ("01", f01)):
        counts = [_inliers(feats[k], feats[k + 1]) for k in range(len(feats) - 1)]
        same[seq] = dict(
            counts=counts,
            median=float(np.median(counts)),
            share_at_threshold=float(np.mean([c >= PLACE_INLIERS for c in counts])),
        )
    return dict(
        threshold=PLACE_INLIERS,
        step=PLACE_STEP,
        opencv=cv2.__version__,
        cross_session={"00-07": best(f00, f07)},
        different_places={"00-01": best(f00, f01)},
        same_sequence=same,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("results/fase3"))
    a = p.parse_args()
    dump(a.out / "place-controls.json", controls(a.data))


if __name__ == "__main__":
    main()

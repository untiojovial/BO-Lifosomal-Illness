"""Reproduce a fresh physical pilot, keeping images and reference files separate."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        parser.error("Use a fresh output directory for a new experiment")
    images = args.work / "kitti"
    refs = args.work / "references"
    vocab = args.work / "ORBvoc.txt"
    shared = ["--data", str(images), "--vocab", str(vocab), "--out", str(args.out)]
    os.environ.update(
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OPENCV_FOR_THREADS_NUM="1",
    )

    def call(module, *argv):
        subprocess.run([sys.executable, "-m", "pilot." + module, *map(str, argv)], check=True)

    def targets(function):
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(function, ("01", "08")))

    call("prepare", "images", images)
    call("prepare", "vocabulary", vocab)
    call("search", "00", *shared)

    def decide(seq):
        call("search", seq, *shared)
        call("audit", "decide", seq, *shared)

    targets(decide)
    targets(lambda seq: call("audit", "complete", seq, *shared))
    call("prepare", "references", refs, "--out", args.out)
    targets(lambda seq: call("geometry", seq, *shared, "--reference", refs))
    call("report", args.out)


if __name__ == "__main__":
    main()

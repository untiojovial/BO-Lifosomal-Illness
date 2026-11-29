"""Frozen AxisForgeBO proposes terminal configurations from non-GT observations."""

import argparse
import json
from pathlib import Path
import time

import numpy as np
from research_grasping.contextual_transfer.model import AdaptiveTransfer, Source

from .common import CONFIGS, SOURCE, TARGETS, dump
from .worker import gray
from .replays import Replays

POOL = np.array([[(n - 900) / 1200, (fast - 12) / 16] for n, fast in CONFIGS])


def context(path):
    img = gray(path / "image_0/000000.png") / 255
    return np.array([img.mean(), img.std()])


def search(seq, data, vocab, out):
    runner = Replays(seq, data, vocab, out)
    ctx = context(data / seq)
    if seq == SOURCE:
        values = [runner.loss("search", cfg, 73) for cfg in range(len(CONFIGS))]
        dump(
            out / "source.json",
            dict(sequence=seq, context=ctx.tolist(), losses=values, calls=runner.calls),
        )
        return
    archive = json.loads((out / "source.json").read_text())
    src = Source(
        SOURCE, np.array(archive["context"]), POOL, -np.array(archive["losses"]) / 1000, 0.0
    )
    arms = {}
    for arm, sources in [("local", []), ("transfer", [src])]:
        tic = time.perf_counter()
        model = AdaptiveTransfer(
            ctx,
            sources,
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
            cfg = 2 if not indices else remaining[np.argmax(model.acquisition(POOL[remaining]))]
            compute += time.perf_counter() - tic
            loss = runner.loss("search", cfg, 73)
            tic = time.perf_counter()
            model.observe(POOL[cfg], -loss / 1000)
            indices.append(cfg)
            losses.append(loss)
            compute += time.perf_counter() - tic
        tic = time.perf_counter()
        mean, _ = model.predict(POOL)
        winner = int(np.argmax(mean))
        arms[arm] = dict(
            config=winner,
            indices=indices,
            losses=losses,
            means=mean.tolist(),
            calls=runner.calls[begin:],
            bo_seconds=compute + time.perf_counter() - tic,
        )
    dump(out / f"search-{seq}.json", dict(sequence=seq, context=ctx.tolist(), arms=arms))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("seq", choices=[SOURCE, *TARGETS])
    for key in ("data", "vocab", "out"):
        p.add_argument("--" + key, required=True, type=Path)
    a = p.parse_args()
    search(a.seq, a.data, a.vocab, a.out)

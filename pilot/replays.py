"""A replay cache for this protocol. Use one controlling process per sequence."""

import json
import subprocess
import sys
import time

from .common import dump, proxy


class Replays:
    def __init__(self, seq, data, vocab, output):
        self.seq, self.data, self.vocab, self.output = seq, data, vocab, output
        self.calls = []

    def get(self, segment, cfg, seed):
        key = f"{self.seq}-{segment}-c{cfg}-s{seed}"
        path = self.output / "replays" / (key + ".json")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            log = path.with_suffix(".log")
            raw = path.with_suffix(".worker")
            cmd = [
                sys.executable,
                "-m",
                "pilot.worker",
                "--data",
                str(self.data),
                "--vocab",
                str(self.vocab),
                "--seq",
                self.seq,
                "--segment",
                segment,
                "--config",
                str(cfg),
                "--seed",
                str(seed),
                "--out",
                str(raw),
            ]
            tick = time.perf_counter()
            with log.open("w") as stream:
                subprocess.run(
                    cmd, stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=180
                )
            record = json.loads(raw.read_text())
            record["cold_wall_seconds"] = time.perf_counter() - tick
            dump(path, record)
            raw.unlink()
        self.calls.append(key)
        record = json.loads(path.read_text())
        if "cold_wall_seconds" not in record:
            raise RuntimeError(f"Incomplete cached replay {path}")
        return record

    def loss(self, segment, cfg, seed):
        return proxy(self.get(segment, cfg, -1), self.get(segment, cfg, seed))

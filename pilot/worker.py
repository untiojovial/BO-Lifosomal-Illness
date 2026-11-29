"""One cold ORB-SLAM3 replay. This process has no reference-data input."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import time

import numpy as np
from PIL import Image
import pyorbslam3 as orb

from .common import CONFIGS, WINDOWS, dump


def gray(path):
    with Image.open(path) as image:
        return np.array(image.convert("L"))


def settings(folder, config):
    lines = (folder / "calib.txt").read_text().splitlines()
    cameras = [
        np.array(line.split(":")[-1].split(), dtype=float).reshape(3, 4) for line in lines[:2]
    ]
    h, w = gray(folder / "image_0/000000.png").shape
    left, right = cameras
    baseline = left[0, 3] / left[0, 0] - right[0, 3] / right[0, 0]
    if not 0 < baseline < 2:
        raise ValueError("Invalid rectified stereo baseline")
    text = ["%YAML:1.0", 'File.version: "1.0"', 'Camera.type: "PinHole"']
    for i, p in enumerate(cameras, 1):
        for k, v in dict(
            fx=p[0, 0], fy=p[1, 1], cx=p[0, 2], cy=p[1, 2], k1=0.0, k2=0.0, p1=0.0, p2=0.0
        ).items():
            text.append(f"Camera{i}.{k}: {float(v)}")
    n, fast = CONFIGS[config]
    text += [
        f"Camera.width: {w}",
        f"Camera.height: {h}",
        "Camera.fps: 10",
        "Camera.RGB: 0",
        "Stereo.ThDepth: 35.0",
        "Stereo.T_c1_c2: !!opencv-matrix",
        "  rows: 4",
        "  cols: 4",
        "  dt: f",
        f"  data: [1.,0.,0.,{baseline},0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]",
        f"ORBextractor.nFeatures: {n}",
        "ORBextractor.scaleFactor: 1.2",
        "ORBextractor.nLevels: 8",
        f"ORBextractor.iniThFAST: {fast}",
        "ORBextractor.minThFAST: 7",
    ]
    for field, val in dict(
        KeyFrameSize=0.6,
        KeyFrameLineWidth=2.0,
        GraphLineWidth=1.0,
        PointSize=2.0,
        CameraSize=0.7,
        CameraLineWidth=3.0,
        ViewpointX=0.0,
        ViewpointY=-100.0,
        ViewpointZ=-0.1,
        ViewpointF=2000.0,
    ).items():
        text.append(f"Viewer.{field}: {val}")
    return "\n".join(text) + "\n"


def scene_run(data, vocab, seq, segment, config, seed):
    t0 = time.perf_counter()
    folder = data / seq
    start, stop = WINDOWS[segment]
    times = np.loadtxt(folder / "times.txt")
    rng = np.random.default_rng(max(0, seed))
    gamma = rng.uniform(0.72, 1.45)
    gain = rng.uniform(0.72, 1.05)
    sigma = rng.uniform(2, 9)
    lut = (255 * gain * (np.arange(256) / 255) ** gamma).astype(np.float32)
    states, estimates, latency = [], [], []
    started = broken = False
    with TemporaryDirectory() as tmp:
        calibration = Path(tmp) / "settings.yaml"
        calibration.write_text(settings(folder, config))
        slam = orb.Slam(vocab, calibration, orb.Sensor.STEREO, use_viewer=False)
        init = time.perf_counter() - t0
        try:
            for idx in range(start, stop):
                images = [gray(folder / c / f"{idx:06}.png") for c in ("image_0", "image_1")]
                if seed >= 0:
                    images = [
                        np.uint8(np.clip(lut[im] + rng.normal(0, sigma, im.shape), 0, 255))
                        for im in images
                    ]
                t = time.perf_counter()
                result = slam.track_stereo(*images, float(times[idx]))
                latency.append(time.perf_counter() - t)
                state = int(result.state)
                valid = result.pose_valid and state == int(orb.TrackingState.OK)
                if started and not valid:
                    broken = True
                started |= bool(valid)
                pose = np.asarray(result.pose_wc)[:3, :4] if valid else None
                if valid and not np.isfinite(pose).all():
                    raise ValueError("Backend returned nonfinite valid pose")
                states.append(state)
                estimates.append(pose.reshape(-1).tolist() if valid and not broken else None)
        finally:
            slam.shutdown()
    return dict(
        seq=seq,
        segment=segment,
        first=start,
        config=config,
        seed=seed,
        states=states,
        poses_wc=estimates,
        track_seconds=latency,
        init_seconds=init,
        replay_seconds=time.perf_counter() - t0,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("data", "vocab", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--seq", required=True)
    p.add_argument("--segment", choices=WINDOWS, required=True)
    p.add_argument("--config", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    args = p.parse_args()
    dump(
        args.out, scene_run(args.data, args.vocab, args.seq, args.segment, args.config, args.seed)
    )

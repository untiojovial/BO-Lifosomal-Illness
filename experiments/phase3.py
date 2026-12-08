"""Phase 3 and 4 replays: KITTI stereo and TUM RGB-D windows of 300 frames.

This module generalises ``pilot.worker`` without modifying the frozen pilot.
A worker process receives only image folders and calibration: it never sees
reference trajectories.  Every replay starts a fresh process and a fresh map.

Layouts (produced by ``experiments.datasets``):

* KITTI: ``<data>/<seq>/{image_0,image_1}/<frame:06>.png``, ``times.txt`` and
  ``calib.txt``; frames are indexed by their global sequence index.
* TUM RGB-D: ``<data>/<name>/{rgb,depth}/<stamp>.png``, ``rgb.txt`` and
  ``depth.txt``; frames are indexed by their position in the RGB/depth
  association (nearest depth stamp within 20 ms, each depth used once, as in
  the benchmark's ``associate.py``).
* EuRoC MAV (protocol v3): ``<data>/<name>/{cam0,cam1}/<ns>.png``,
  ``frames.csv`` and ``cam0.yaml``/``cam1.yaml``; frames are indexed by their
  row in ``frames.csv``. Images are undistorted and rectified with OpenCV
  before the backend sees them, so ORB-SLAM3 runs as a rectified pinhole stereo
  rig, as on KITTI.
"""

import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import numpy as np
from PIL import Image

from pilot.common import CONFIGS, aligned_rmse, dump

WINDOWS = {"search": (0, 300), "audit": (300, 600), "test": (600, 900)}
D0 = {"kitti": 0.5, "tum": 0.05, "euroc": 0.05}  # proxy distance scale in metres
TIMEOUT = 900

# Colour-camera intrinsics published on the benchmark page
# https://cvg.cit.tum.de/data/datasets/rgbd-dataset/file_formats (read 2026-12-06):
# fx fy cx cy d0..d4, with d0, d1, d4 radial (k1, k2, k3) and d2, d3 tangential.
TUM_CAMERAS = {
    "freiburg1": (517.3, 516.5, 318.6, 255.3, 0.2624, -0.9531, -0.0054, 0.0026, 1.1633),
    "freiburg2": (520.9, 521.0, 325.1, 249.7, 0.2312, -0.7849, -0.0033, -0.0001, 0.9172),
    "freiburg3": (535.4, 539.2, 320.1, 247.6, 0.0, 0.0, 0.0, 0.0, 0.0),
}
TUM_DEPTH_FACTOR = 5000.0  # 16-bit PNG units per metre, already bias-corrected upstream
TUM_VIRTUAL_BASELINE = 0.0773  # metres; bf of about 40 as in the ORB-SLAM examples

# Exploratory second backend (protocol v2, section 3): Open3D dense RGB-D odometry,
# frame to frame, TUM only, at half resolution.  Its six configurations occupy the
# same 3 x 2 grid as the ORB-SLAM3 ones, so the pilot's search and control pair
# apply unchanged: the first axis is the correspondence depth gate in metres and
# the second the Jacobian (hybrid photometric + geometric, or photometric only).
BACKENDS = ("orb", "open3d")
OPEN3D_CONFIGS = [(gate, term) for gate in (0.03, 0.07, 0.15) for term in ("hybrid", "color")]
OPEN3D_SCALE = 2  # integer decimation of the 640 x 480 TUM images
OPEN3D_DEPTH_MAX = 4.0  # metres, Open3D's default


def gray(path):
    with Image.open(path) as image:
        return np.array(image.convert("L"))


def depth(path):
    with Image.open(path) as image:
        values = np.array(image)
    if values.dtype != np.uint16 and values.dtype != np.int32:
        raise ValueError(f"Unexpected depth format {values.dtype} in {path}")
    return values.astype(np.float32)


def _stamped(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            stamp, name = line.split()[:2]
            rows.append((float(stamp), name))
    return rows


def associate(folder, max_difference=0.02):
    """Greedy nearest-stamp association, each RGB and depth frame used once."""
    rgb, dep = _stamped(folder / "rgb.txt"), _stamped(folder / "depth.txt")
    stamps = np.array([t for t, _ in dep])
    candidates = []
    for i, (t, _) in enumerate(rgb):
        lo, hi = np.searchsorted(stamps, [t - max_difference, t + max_difference])
        candidates += [(abs(t - stamps[j]), i, j) for j in range(lo, hi)]
    used_rgb, used_depth, pairs = set(), set(), []
    for diff, i, j in sorted(candidates):
        if diff < max_difference and i not in used_rgb and j not in used_depth:
            used_rgb.add(i)
            used_depth.add(j)
            pairs.append((i, j))
    pairs.sort()
    return [(rgb[i][0], rgb[i][1], dep[j][1]) for i, j in pairs]


def tum_group(folder):
    name = Path(folder).name
    group = name.split("_")[0]
    if group not in TUM_CAMERAS:
        raise ValueError(f"Unknown TUM camera for {name}")
    return group


def _orb_lines(config):
    n, fast = CONFIGS[config]
    return [
        f"ORBextractor.nFeatures: {n}",
        "ORBextractor.scaleFactor: 1.2",
        "ORBextractor.nLevels: 8",
        f"ORBextractor.iniThFAST: {fast}",
        "ORBextractor.minThFAST: 7",
    ]


def tum_settings(folder, config, shape):
    fx, fy, cx, cy, k1, k2, p1, p2, k3 = TUM_CAMERAS[tum_group(folder)]
    h, w = shape
    text = ["%YAML:1.0", 'File.version: "1.0"', 'Camera.type: "PinHole"']
    for k, v in dict(fx=fx, fy=fy, cx=cx, cy=cy, k1=k1, k2=k2, p1=p1, p2=p2, k3=k3).items():
        text.append(f"Camera1.{k}: {float(v)}")
    text += [
        f"Camera.width: {w}",
        f"Camera.height: {h}",
        "Camera.fps: 30",
        "Camera.RGB: 1",
        "Stereo.ThDepth: 40.0",
        f"Stereo.b: {TUM_VIRTUAL_BASELINE}",
        f"RGBD.DepthMapFactor: {TUM_DEPTH_FACTOR}",
        *_orb_lines(config),
    ]
    # ORB-SLAM3 requires the viewer block even with the viewer disabled; values as in the ORB-SLAM3 TUM examples.
    for field, val in dict(
        KeyFrameSize=0.05,
        KeyFrameLineWidth=1.0,
        GraphLineWidth=0.9,
        PointSize=2.0,
        CameraSize=0.08,
        CameraLineWidth=3.0,
        ViewpointX=0.0,
        ViewpointY=-0.7,
        ViewpointZ=-1.8,
        ViewpointF=500.0,
    ).items():
        text.append(f"Viewer.{field}: {val}")
    return "\n".join(text) + "\n"


def euroc_sensor(path):
    """``T_BS`` (4 x 4), intrinsics, distortion and resolution from an EuRoC ``sensor.yaml``."""
    import re

    text = Path(path).read_text()

    def values(key):
        match = re.search(rf"^\s*{key}:\s*\[([^\]]*)\]", text, re.M | re.S)
        if match is None:
            raise ValueError(f"{path}: no {key}")
        return [float(v) for v in match.group(1).replace("\n", " ").split(",") if v.strip()]

    return dict(
        T_BS=np.array(values("data")).reshape(4, 4),
        intrinsics=values("intrinsics") if "intrinsics" in text else None,
        distortion=values("distortion_coefficients") if "distortion_coefficients" in text else None,
        resolution=[int(v) for v in values("resolution")] if "resolution" in text else None,
    )


def euroc_rectification(folder):
    """Rectification maps and rectified projections of an EuRoC stereo pair."""
    import cv2

    cams = [euroc_sensor(Path(folder) / f"cam{i}.yaml") for i in (0, 1)]
    size = tuple(cams[0]["resolution"])
    K = [np.array([[c["intrinsics"][0], 0, c["intrinsics"][2]], [0, c["intrinsics"][1], c["intrinsics"][3]],
                   [0, 0, 1]]) for c in cams]
    D = [np.array(c["distortion"]).reshape(1, -1) for c in cams]
    # X_1 = R X_0 + T: the pose of cam0 in the frame of cam1.
    T10 = np.linalg.inv(cams[1]["T_BS"]) @ cams[0]["T_BS"]
    R, T = np.ascontiguousarray(T10[:3, :3]), np.ascontiguousarray(T10[:3, 3]).reshape(3, 1)
    R1, R2, P1, P2, _, _, _ = cv2.stereoRectify(K[0], D[0], K[1], D[1], size, R, T,
                                                 flags=cv2.CALIB_ZERO_DISPARITY, alpha=0)
    maps = [cv2.initUndistortRectifyMap(K[i], D[i], R, P, size, cv2.CV_32FC1)
            for i, (R, P) in enumerate(((R1, P1), (R2, P2)))]
    return maps, P1, P2, size


def euroc_settings(P1, P2, size, config):
    """ORB-SLAM3 settings for the rectified EuRoC pair (layout of ``pilot.worker.settings``)."""
    baseline = -P2[0, 3] / P2[0, 0]
    if not 0 < baseline < 1:
        raise ValueError("Invalid rectified stereo baseline")
    text = ["%YAML:1.0", 'File.version: "1.0"', 'Camera.type: "PinHole"']
    for i, p in enumerate((P1, P2), 1):
        for k, v in dict(fx=p[0, 0], fy=p[1, 1], cx=p[0, 2], cy=p[1, 2], k1=0.0, k2=0.0, p1=0.0, p2=0.0).items():
            text.append(f"Camera{i}.{k}: {float(v)}")
    text += [
        f"Camera.width: {size[0]}",
        f"Camera.height: {size[1]}",
        "Camera.fps: 20",
        "Camera.RGB: 0",
        "Stereo.ThDepth: 60.0",
        "Stereo.T_c1_c2: !!opencv-matrix",
        "  rows: 4",
        "  cols: 4",
        "  dt: f",
        f"  data: [1.,0.,0.,{baseline},0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]",
        *_orb_lines(config),
    ]
    # Viewer block required by ORB-SLAM3 even with the viewer disabled; values of its EuRoC example.
    for field, val in dict(KeyFrameSize=0.05, KeyFrameLineWidth=1.0, GraphLineWidth=0.9, PointSize=2.0,
                           CameraSize=0.08, CameraLineWidth=3.0, ViewpointX=0.0, ViewpointY=-0.7,
                           ViewpointZ=-1.8, ViewpointF=500.0).items():
        text.append(f"Viewer.{field}: {val}")
    return "\n".join(text) + "\n"


def frames(dataset, folder):
    """Return (timestamps, per-frame image paths) for a prepared sequence."""
    if dataset == "euroc":
        rows = [line.split(",") for line in (Path(folder) / "frames.csv").read_text().splitlines() if line]
        return ([int(s) * 1e-9 for _, s in rows],
                [[Path(folder) / c / f"{s}.png" for c in ("cam0", "cam1")] for _, s in rows])
    if dataset == "kitti":
        times = np.loadtxt(folder / "times.txt")
        paths = [
            [folder / c / f"{i:06}.png" for c in ("image_0", "image_1")] for i in range(len(times))
        ]
        return times.tolist(), paths
    rows = associate(folder)
    return [t for t, _, _ in rows], [[folder / r, folder / d] for _, r, d in rows]


def perturbation(seed):
    """The pilot's photometric disturbance; ``None`` for nominal replays."""
    if seed < 0:
        return None
    rng = np.random.default_rng(seed)
    g = rng.uniform(0.72, 1.45)
    gain = rng.uniform(0.72, 1.05)
    sigma = rng.uniform(2, 9)
    lut = (255 * gain * (np.arange(256) / 255) ** g).astype(np.float32)
    return lambda im: np.uint8(np.clip(lut[im] + rng.normal(0, sigma, im.shape), 0, 255))


def open3d_intrinsics(group, scale=OPEN3D_SCALE):
    """Pinhole intrinsics of a decimated TUM image (distortion is ignored)."""
    fx, fy, cx, cy = TUM_CAMERAS[group][:4]
    return 640 // scale, 480 // scale, fx / scale, fy / scale, cx / scale, cy / scale


def open3d_run(folder, segment, config, seed):
    """One replay of frame-to-frame Open3D RGB-D odometry on a TUM window."""
    import cv2
    import open3d as o3d

    t0 = time.perf_counter()
    start, stop = WINDOWS[segment]
    stamps, paths = frames("tum", folder)
    if len(stamps) < stop:
        raise ValueError(f"{folder} has {len(stamps)} frames, window needs {stop}")
    gate, term = OPEN3D_CONFIGS[config]
    odometry = o3d.pipelines.odometry
    jacobian = (
        odometry.RGBDOdometryJacobianFromHybridTerm()
        if term == "hybrid"
        else odometry.RGBDOdometryJacobianFromColorTerm()
    )
    option = odometry.OdometryOption(depth_diff_max=gate, depth_max=OPEN3D_DEPTH_MAX)
    width, height, *pinhole = open3d_intrinsics(tum_group(folder))
    intrinsic = o3d.camera.PinholeCameraIntrinsic(width, height, *pinhole)
    disturb = perturbation(seed)

    def image(idx):
        im = gray(paths[idx][0])
        if disturb:
            im = disturb(im)
        im = cv2.resize(im, (width, height), interpolation=cv2.INTER_AREA)
        raw = np.asarray(Image.open(paths[idx][1]))[::OPEN3D_SCALE, ::OPEN3D_SCALE]
        return o3d.geometry.RGBDImage.create_from_color_and_depth(
            o3d.geometry.Image(np.ascontiguousarray(im)),
            o3d.geometry.Image(np.ascontiguousarray(raw)),
            depth_scale=TUM_DEPTH_FACTOR,
            depth_trunc=OPEN3D_DEPTH_MAX,
            convert_rgb_to_intensity=True,
        )

    init = time.perf_counter() - t0
    states, estimates, latency = [], [], []
    pose, previous, broken = np.eye(4), None, False
    for idx in range(start, stop):
        current = image(idx)
        t = time.perf_counter()
        if previous is None:
            valid = True
        else:
            valid, step, _ = odometry.compute_rgbd_odometry(
                current, previous, intrinsic, np.eye(4), jacobian, option
            )
            valid = bool(valid) and np.isfinite(step).all()
            if valid:
                pose = pose @ step
        latency.append(time.perf_counter() - t)
        broken |= not valid
        states.append(2 if valid else 3)  # ORB-SLAM3's OK and LOST codes
        estimates.append(pose[:3, :4].reshape(-1).tolist() if not broken else None)
        previous = current
    return dict(
        dataset="tum",
        backend="open3d",
        seq=Path(folder).name,
        segment=segment,
        first=start,
        stamps=[float(s) for s in stamps[start:stop]],
        config=config,
        seed=seed,
        states=states,
        poses_wc=estimates,
        track_seconds=latency,
        init_seconds=init,
        replay_seconds=time.perf_counter() - t0,
    )


def scene_run(dataset, folder, vocab, segment, config, seed, backend="orb"):
    if backend == "open3d":
        if dataset != "tum":
            raise ValueError("The Open3D backend is defined only on TUM RGB-D")
        return open3d_run(folder, segment, config, seed)
    import pyorbslam3 as orb

    t0 = time.perf_counter()
    start, stop = WINDOWS[segment]
    stamps, paths = frames(dataset, folder)
    if len(stamps) < stop:
        raise ValueError(f"{folder} has {len(stamps)} frames, window needs {stop}")
    disturb = perturbation(seed)
    states, estimates, latency = [], [], []
    started = broken = False
    with TemporaryDirectory() as tmp:
        calibration = Path(tmp) / "settings.yaml"
        if dataset == "kitti":
            from pilot.worker import settings

            calibration.write_text(settings(folder, config))
            sensor = orb.Sensor.STEREO
        elif dataset == "euroc":
            import cv2

            maps, P1, P2, size = euroc_rectification(folder)
            calibration.write_text(euroc_settings(P1, P2, size, config))
            sensor = orb.Sensor.STEREO

            def rectified(idx):
                return [cv2.remap(gray(p), *m, cv2.INTER_LINEAR) for p, m in zip(paths[idx], maps)]
        else:
            calibration.write_text(tum_settings(folder, config, gray(paths[start][0]).shape))
            sensor = orb.Sensor.RGBD
        slam = orb.Slam(vocab, calibration, sensor, use_viewer=False)
        init = time.perf_counter() - t0
        try:
            for idx in range(start, stop):
                if dataset in ("kitti", "euroc"):
                    images = rectified(idx) if dataset == "euroc" else [gray(p) for p in paths[idx]]
                    if disturb:
                        images = [disturb(im) for im in images]
                    t = time.perf_counter()
                    result = slam.track_stereo(*images, float(stamps[idx]))
                else:
                    image, dmap = gray(paths[idx][0]), depth(paths[idx][1])
                    if disturb:
                        image = disturb(image)
                    t = time.perf_counter()
                    result = slam.track_rgbd(image, dmap, float(stamps[idx]))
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
        dataset=dataset,
        seq=Path(folder).name,
        segment=segment,
        first=start,
        stamps=[float(s) for s in stamps[start:stop]],
        config=config,
        seed=seed,
        states=states,
        poses_wc=estimates,
        track_seconds=latency,
        init_seconds=init,
        replay_seconds=time.perf_counter() - t0,
    )


def save(path, obj):
    """Write a replay record as gzip JSON; poses are rounded to 1e-6 m before any use."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if obj.get("poses_wc"):
        obj["poses_wc"] = [
            None if p is None else [round(v, 6) for v in p] for p in obj["poses_wc"]
        ]
    tmp = path.with_suffix(".partial")
    with gzip.open(tmp, "wt") as stream:
        json.dump(obj, stream, allow_nan=False, separators=(",", ":"))
    tmp.replace(path)


def load(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def poses(record):
    return {
        record["first"] + i: np.array(v).reshape(3, 4)
        for i, v in enumerate(record["poses_wc"])
        if v is not None
    }


def proxy(nominal, disturbed, d0):
    """The pilot's loss in thousandths, with the distance scale of the dataset."""
    a, b = poses(nominal), poses(disturbed)
    ids = sorted(a.keys() & b.keys())
    q = len(ids) / len(nominal["poses_wc"])
    if len(ids) < 6:
        return 1000
    x, y = (np.array([d[i][:, 3] for i in ids]) for d in (a, b))
    rmse, _ = aligned_rmse(x, y)
    return round(1000 * (0.7 * min(1, rmse / d0) + 0.3 * (1 - q)))


class Replays:
    """Cache of cold replays for one unit. One controlling process per unit."""

    def __init__(self, dataset, folder, vocab, output, retries=2, backend="orb"):
        self.dataset, self.folder, self.vocab = dataset, Path(folder), Path(vocab)
        self.output, self.retries, self.backend = Path(output), retries, backend
        self.unit = self.folder.name
        self.calls, self.requests = [], []

    def path(self, segment, cfg, seed):
        key = f"{self.dataset}-{self.unit}-{segment}-c{cfg}-s{seed}"
        return key, self.output / "replays" / self.dataset / self.unit / (key + ".json.gz")

    def get(self, segment, cfg, seed):
        key, path = self.path(segment, cfg, seed)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            failures = []
            for attempt in range(self.retries + 1):
                stem = path.parent / key
                raw = stem.with_suffix(f".worker{attempt}")
                log = stem.with_suffix(f".log{attempt}")
                cmd = [
                    sys.executable,
                    "-m",
                    "experiments.phase3",
                    "worker",
                    "--dataset",
                    self.dataset,
                    "--folder",
                    str(self.folder),
                    "--vocab",
                    str(self.vocab),
                    "--segment",
                    segment,
                    "--config",
                    str(cfg),
                    "--seed",
                    str(seed),
                    "--out",
                    str(raw),
                    "--backend",
                    self.backend,
                ]
                tick = time.perf_counter()
                with log.open("w") as stream:
                    try:
                        code = subprocess.run(
                            cmd, stdout=stream, stderr=subprocess.STDOUT, timeout=TIMEOUT
                        ).returncode
                    except subprocess.TimeoutExpired:
                        code = "timeout"
                wall = time.perf_counter() - tick
                if code == 0 and raw.exists():
                    record = json.loads(raw.read_text())
                    record["cold_wall_seconds"] = wall
                    record["failed_attempts"] = failures
                    save(path, record)
                    raw.unlink()
                    log.unlink()
                    break
                failures.append(dict(attempt=attempt, code=code, wall_seconds=wall))
            else:
                # Protocol v2, section 6: after two repeats a failing replay has loss 1000.
                save(
                    path,
                    dict(
                        dataset=self.dataset,
                        backend=self.backend,
                        seq=self.unit,
                        segment=segment,
                        first=WINDOWS[segment][0],
                        config=cfg,
                        seed=seed,
                        failed=True,
                        failed_attempts=failures,
                        poses_wc=[],
                        cold_wall_seconds=sum(f["wall_seconds"] for f in failures),
                    ),
                )
        self.calls.append(key)
        self.requests.append((segment, cfg, seed))
        return load(path)

    def stored(self, segment, cfg, seed):
        """Read a replay that must already exist; never starts the backend."""
        _, path = self.path(segment, cfg, seed)
        if not path.exists():
            raise FileNotFoundError(path)
        return load(path)

    def seconds(self, segment, cfg, seed):
        return self.get(segment, cfg, seed)["cold_wall_seconds"]

    def loss(self, segment, cfg, seed):
        nominal, disturbed = self.get(segment, cfg, -1), self.get(segment, cfg, seed)
        if nominal.get("failed") or disturbed.get("failed"):
            return 1000
        return proxy(nominal, disturbed, D0[self.dataset])


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)
    w = sub.add_parser("worker", help="one cold replay (no reference data)")
    w.add_argument("--dataset", choices=D0, required=True)
    w.add_argument("--folder", type=Path, required=True)
    w.add_argument("--vocab", type=Path, required=True)
    w.add_argument("--segment", choices=WINDOWS, required=True)
    w.add_argument("--config", type=int, choices=range(len(CONFIGS)), required=True)
    w.add_argument("--seed", type=int, required=True)
    w.add_argument("--out", type=Path, required=True)
    w.add_argument("--backend", choices=BACKENDS, default="orb")
    f = sub.add_parser("frames", help="count usable frames of a prepared sequence")
    f.add_argument("--dataset", choices=D0, required=True)
    f.add_argument("--folder", type=Path, required=True)
    a = p.parse_args()
    if a.command == "worker":
        import resource

        record = scene_run(a.dataset, a.folder, a.vocab, a.segment, a.config, a.seed, a.backend)
        usage = resource.getrusage(resource.RUSAGE_SELF)
        record["cpu_seconds"] = usage.ru_utime + usage.ru_stime  # whole worker process, all threads
        dump(a.out, record)
    else:
        print(len(frames(a.dataset, a.folder)[0]))


if __name__ == "__main__":
    main()

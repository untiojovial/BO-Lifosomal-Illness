"""Dataset access for phases 3 and 4, without opening reference trajectories.

* KITTI odometry: frames are read straight from the official grayscale zip on
  the KITTI S3 bucket with HTTP range requests, so only the frames of the
  preregistered windows are downloaded. Ground-truth poses live in a separate
  archive that is fetched only by ``kitti_poses`` (after sealing).
* TUM RGB-D: the per-sequence archive is streamed and only images, depth and
  their index files are extracted; ``groundtruth.txt`` is skipped and fetched
  separately by ``tum_groundtruth`` (after sealing).
* EuRoC MAV (protocol v3): each sequence is a zip inside one of three archives
  of the ETH Research Collection. The inner zip is copied to a local cache;
  stereo frames of the first ``EUROC_FRAMES`` and the camera calibration are
  extracted, and the reference stays inside the cached zip until
  ``euroc_groundtruth`` extracts it.

Every extracted file is recorded with its SHA-256 in a manifest so that later
runs can verify their inputs. Data are CC BY-NC-SA 3.0 (KITTI), CC BY 4.0
(TUM RGB-D) and "In Copyright - Non-Commercial Use Permitted" (EuRoC, ETH
Research Collection, doi:10.3929/ethz-b-000690084), and are never committed to
the repository.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile
import urllib.request
import zipfile

KITTI = "https://s3.eu-central-1.amazonaws.com/avg-kitti"
TUM = "https://cvg.cit.tum.de/rgbd/dataset"
EUROC = "https://www.research-collection.ethz.ch/server/api/core/bitstreams/{}/content"
EUROC_ARCHIVES = {  # bitstream ids of record 20.500.11850/690084, read 2026-12-08
    "machine_hall": "7b2419c1-62b5-4714-b7f8-485e5fe3e5fe",
    "vicon_room1": "02ecda9a-298f-498b-970c-b7c44334d880",
    "vicon_room2": "ea12bc01-3677-4b4c-853d-87c7870b8c44",
}
EUROC_SEQUENCES = (
    "MH_01_easy", "MH_02_easy", "MH_03_medium", "MH_04_difficult", "MH_05_difficult",
    "V1_01_easy", "V1_02_medium", "V1_03_difficult", "V2_01_easy", "V2_02_medium", "V2_03_difficult",
)  # fmt: skip
EUROC_FRAMES = 900


class HttpRange(io.RawIOBase):
    """Seekable read-only view of a remote file through HTTP range requests."""

    def __init__(self, url, block=1 << 20):
        self.url, self.block, self.pos = url, block, 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            length = r.headers.get("Content-Length")
        if length is None:  # servers that answer HEAD without a length (DSpace)
            req = urllib.request.Request(url, headers={"Range": "bytes=0-0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                length = r.headers["Content-Range"].rsplit("/", 1)[1]
        self.size = int(length)
        self.cache = {}
        self.spans = []  # (start, bytes) loaded with one request each

    def load_span(self, start, end):
        """Download [start, end) in a single request; later reads inside it are local."""
        end = min(end, self.size)
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end - 1}"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    data = r.read()
                break
            except OSError:
                if attempt == 3:
                    raise
        if len(data) != end - start:
            raise IOError("Short range response")
        self.spans.append((start, data))

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def _block(self, index):
        if index not in self.cache:
            start = index * self.block
            end = min(self.size, start + self.block) - 1
            req = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}"})
            for attempt in range(4):
                try:
                    with urllib.request.urlopen(req, timeout=120) as r:
                        self.cache[index] = r.read()
                    break
                except OSError:
                    if attempt == 3:
                        raise
            if len(self.cache) > 64:  # keep memory bounded
                self.cache.pop(next(iter(self.cache)))
        return self.cache[index]

    def readinto(self, buffer):
        if self.pos >= self.size:
            return 0
        n = min(len(buffer), self.size - self.pos)
        for start, data in self.spans:
            if start <= self.pos and self.pos + n <= start + len(data):
                memoryview(buffer)[:n] = data[self.pos - start:self.pos - start + n]
                self.pos += n
                return n
        out, filled = memoryview(buffer), 0
        while filled < n:
            index, offset = divmod(self.pos, self.block)
            chunk = self._block(index)[offset:offset + n - filled]
            out[filled:filled + len(chunk)] = chunk
            filled += len(chunk)
            self.pos += len(chunk)
        return n


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def _download(url, start, end, target, chunk=64 << 20):
    """Write bytes [start, end) of ``url`` into ``target`` with large range requests."""
    with open(target, "wb") as fh:
        pos = start
        while pos < end:
            stop = min(end, pos + chunk)
            req = urllib.request.Request(url, headers={"Range": f"bytes={pos}-{stop - 1}"})
            for attempt in range(5):
                try:
                    with urllib.request.urlopen(req, timeout=600) as r:
                        data = r.read()
                    if len(data) != stop - pos:
                        raise OSError("short read")
                    break
                except OSError:
                    if attempt == 4:
                        raise
            fh.write(data)
            pos = stop


def _member_from_region(region, region_start, info):
    """Read one member's data from a downloaded region and check its CRC."""
    import struct
    import zlib
    region.seek(info.header_offset - region_start)
    header = region.read(30)
    if header[:4] != b"PK\x03\x04":
        raise IOError(f"Bad local header for {info.filename}")
    name_len, extra_len = struct.unpack("<HH", header[26:30])
    region.seek(info.header_offset - region_start + 30 + name_len + extra_len)
    data = region.read(info.compress_size)
    if info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompress(data, -15)
    elif info.compress_type != zipfile.ZIP_STORED:
        raise IOError(f"Unsupported compression in {info.filename}")
    if zlib.crc32(data) & 0xFFFFFFFF != info.CRC:
        raise IOError(f"CRC mismatch for {info.filename}")
    return data


def kitti_frames(seq, frames, out, manifest, scratch=None):
    """Extract stereo frames ``frames`` of ``seq`` plus calib and times.

    Members of one camera folder are stored contiguously but in arbitrary
    order, so the whole folder region is downloaded once in large chunks to a
    temporary file, the requested frames are extracted with CRC checks, and the
    temporary file is deleted.
    """
    import tempfile
    url = f"{KITTI}/data_odometry_gray.zip"
    archive = zipfile.ZipFile(io.BufferedReader(HttpRange(url)))
    infos = {i.filename: i for i in archive.infolist()}
    root = f"dataset/sequences/{seq}/"
    times = archive.read(root + "times.txt")
    (out / seq).mkdir(parents=True, exist_ok=True)
    (out / seq / "times.txt").write_bytes(times)
    manifest[f"kitti/{seq}/times.txt"] = sha256(times)
    for cam in ("image_0", "image_1"):
        wanted = [f"{root}{cam}/{i:06d}.png" for i in frames]
        missing = [n for n in wanted if n not in infos]
        if missing:
            raise FileNotFoundError(missing[0])
        todo = [n for n in wanted if not (out / seq / n[len(root):]).exists()]
        if not todo:
            continue
        folder = [i for name, i in infos.items() if name.startswith(f"{root}{cam}/")]
        start = min(i.header_offset for i in folder)
        end = max(i.header_offset + 30 + len(i.filename.encode()) + 1024 + i.compress_size
                  for i in folder)
        with tempfile.NamedTemporaryFile(dir=scratch, suffix=".region") as tmp:
            _download(url, start, end, tmp.name)
            with open(tmp.name, "rb") as region:
                for name in todo:
                    data = _member_from_region(region, start, infos[name])
                    target = out / seq / name[len(root):]
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                    manifest[f"kitti/{seq}/{name[len(root):]}"] = sha256(data)
    calib = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"{KITTI}/data_odometry_calib.zip",
                                                              timeout=120).read()))
    data = calib.read(f"{root}calib.txt")
    (out / seq / "calib.txt").write_bytes(data)
    manifest[f"kitti/{seq}/calib.txt"] = sha256(data)


def kitti_sequence_lengths():
    """Number of frames per sequence, from the zip index only (no image download)."""
    archive = zipfile.ZipFile(io.BufferedReader(HttpRange(f"{KITTI}/data_odometry_gray.zip")))
    counts = {}
    for name in archive.namelist():
        parts = name.split("/")
        if len(parts) == 5 and parts[3] == "image_0" and parts[4].endswith(".png"):
            counts[parts[2]] = counts.get(parts[2], 0) + 1
    return dict(sorted(counts.items()))


def kitti_poses(seq, out):
    """Reference poses (00-10 only). Call only after the decisions are sealed."""
    poses = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"{KITTI}/data_odometry_poses.zip",
                                                              timeout=120).read()))
    data = poses.read(f"dataset/poses/{seq}.txt")
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{seq}.txt").write_bytes(data)
    return sha256(data)


def tum_url(name):
    group = name.split("_")[0]  # freiburg1, freiburg2 or freiburg3
    return f"{TUM}/{group}/rgbd_dataset_{name}.tgz"


def tum_sequence(name, out, manifest):
    """Stream one TUM RGB-D archive and keep everything except the ground truth."""
    base = out / name
    if (base / "rgb.txt").exists() and (base / "depth.txt").exists():
        return
    with urllib.request.urlopen(tum_url(name), timeout=300) as response:
        with tarfile.open(fileobj=response, mode="r|gz") as tar:
            for member in tar:
                if not member.isfile():
                    continue
                rel = member.name.split("/", 1)[1]
                if rel == "groundtruth.txt" or rel == "accelerometer.txt":
                    continue
                if not (rel.startswith(("rgb/", "depth/")) or rel in ("rgb.txt", "depth.txt")):
                    continue
                data = tar.extractfile(member).read()
                target = base / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                if not rel.startswith(("rgb/", "depth/")):
                    manifest[f"tum/{name}/{rel}"] = sha256(data)


def tum_groundtruth(name, out):
    """Reference trajectory of one TUM sequence. Call only after sealing."""
    group = name.split("_")[0]
    url = f"{TUM}/{group}/rgbd_dataset_{name}-groundtruth.txt"
    data = urllib.request.urlopen(url, timeout=120).read()
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.txt").write_bytes(data)
    return sha256(data)


def euroc_archive(name):
    for archive in EUROC_ARCHIVES:
        if name.startswith({"machine_hall": "MH_", "vicon_room1": "V1_", "vicon_room2": "V2_"}[archive]):
            return archive
    raise ValueError(f"Unknown EuRoC sequence {name}")


def euroc_cache(name, out):
    """Local copy of the inner zip of one EuRoC sequence (about 0.7 to 1.6 GB)."""
    import shutil
    cache = out / "_archives" / f"{name}.zip"
    if cache.exists():
        return cache
    archive = euroc_archive(name)
    outer = zipfile.ZipFile(io.BufferedReader(HttpRange(EUROC.format(EUROC_ARCHIVES[archive]), 8 << 20), 8 << 20))
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(".partial")
    with outer.open(f"{archive}/{name}/{name}.zip") as src, open(tmp, "wb") as dst:
        shutil.copyfileobj(src, dst, 8 << 20)  # the outer member's CRC is checked on read
    zipfile.ZipFile(tmp).testzip()
    tmp.replace(cache)
    return cache


def euroc_sequence(name, out, manifest, frames=EUROC_FRAMES, keep=False):
    """The middle ``frames`` stereo frames and calibration of one EuRoC sequence, without the reference.

    Stereo frames are the cam0 images in ``data.csv`` order that have a cam1
    image with the same timestamp; of the ``n`` of a sequence, the folder holds
    ``[n // 2 - frames // 2, n // 2 + frames // 2)``, away from take-off and
    landing. Writes ``frames.csv`` (index in the folder, stamp in ns),
    ``range.json`` (n and the first frame) and the two ``sensor.yaml`` files as
    ``cam0.yaml`` and ``cam1.yaml``. The archive is deleted afterwards unless
    ``keep``: the reference is fetched again only when the protocol allows it.
    """
    base = out / name
    if (base / "frames.csv").exists():
        return json.loads((base / "range.json").read_text())
    cache = euroc_cache(name, out)
    archive = zipfile.ZipFile(cache)

    def rows(cam):
        text = archive.read(f"mav0/{cam}/data.csv").decode()
        return [line.split(",")[0].strip() for line in text.splitlines() if line.strip() and not line.startswith("#")]

    right = set(rows("cam1"))
    stereo = [s for s in rows("cam0") if s in right]
    if len(stereo) < frames:
        raise ValueError(f"{name} has only {len(stereo)} stereo frames")
    first = len(stereo) // 2 - frames // 2
    stamps = stereo[first : first + frames]
    base.mkdir(parents=True, exist_ok=True)
    for cam in ("cam0", "cam1"):
        data = archive.read(f"mav0/{cam}/sensor.yaml")
        (base / f"{cam}.yaml").write_bytes(data)
        manifest[f"euroc/{name}/{cam}.yaml"] = sha256(data)
        (base / cam).mkdir(exist_ok=True)
        for s in stamps:
            data = archive.read(f"mav0/{cam}/data/{s}.png")
            (base / cam / f"{s}.png").write_bytes(data)
    text = "".join(f"{i},{s}\n" for i, s in enumerate(stamps))
    (base / "frames.csv").write_text(text)
    manifest[f"euroc/{name}/frames.csv"] = sha256(text.encode())
    span = dict(stereo_frames=len(stereo), first=first)
    (base / "range.json").write_text(json.dumps(span) + "\n")
    archive.close()
    if not keep:
        cache.unlink()
    return span


def euroc_groundtruth(name, out, cache_root, keep=False):
    """Reference of one EuRoC sequence as ``<out>/<name>.csv`` plus its sensor file."""
    cache = euroc_cache(name, cache_root)
    with zipfile.ZipFile(cache) as archive:
        data = archive.read("mav0/state_groundtruth_estimate0/data.csv")
        sensor = archive.read("mav0/state_groundtruth_estimate0/sensor.yaml")
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.csv").write_bytes(data)
    (out / f"{name}.yaml").write_bytes(sensor)
    if not keep:
        cache.unlink()
    return sha256(data)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kitti-lengths")
    k = sub.add_parser("kitti")
    k.add_argument("seq")
    k.add_argument("--start", type=int, required=True)
    k.add_argument("--stop", type=int, required=True)
    k.add_argument("--out", type=Path, required=True)
    t = sub.add_parser("tum")
    t.add_argument("name")
    t.add_argument("--out", type=Path, required=True)
    e = sub.add_parser("euroc")
    e.add_argument("name", choices=EUROC_SEQUENCES)
    e.add_argument("--out", type=Path, required=True)
    e.add_argument("--keep", action="store_true", help="keep the downloaded archive")
    a = p.parse_args()
    if a.cmd == "kitti-lengths":
        print(json.dumps(kitti_sequence_lengths()))
        return
    manifest_path = a.out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    if a.cmd == "kitti":
        kitti_frames(a.seq, range(a.start, a.stop), a.out, manifest)
    elif a.cmd == "euroc":
        print(json.dumps(euroc_sequence(a.name, a.out, manifest, keep=a.keep)))
    else:
        tum_sequence(a.name, a.out, manifest)
    a.out.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

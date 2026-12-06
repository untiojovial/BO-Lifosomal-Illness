"""Dataset access for phases 3 and 4, without opening reference trajectories.

* KITTI odometry: frames are read straight from the official grayscale zip on
  the KITTI S3 bucket with HTTP range requests, so only the frames of the
  preregistered windows are downloaded. Ground-truth poses live in a separate
  archive that is fetched only by ``kitti_poses`` (after sealing).
* TUM RGB-D: the per-sequence archive is streamed and only images, depth and
  their index files are extracted; ``groundtruth.txt`` is skipped and fetched
  separately by ``tum_groundtruth`` (after sealing).

Every extracted file is recorded with its SHA-256 in a manifest so that later
runs can verify their inputs. Data are CC BY-NC-SA 3.0 (KITTI) and CC BY 4.0
(TUM RGB-D) and are never committed to the repository.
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


class HttpRange(io.RawIOBase):
    """Seekable read-only view of a remote file through HTTP range requests."""

    def __init__(self, url, block=1 << 20):
        self.url, self.block, self.pos = url, block, 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.size = int(r.headers["Content-Length"])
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
    a = p.parse_args()
    if a.cmd == "kitti-lengths":
        print(json.dumps(kitti_sequence_lengths()))
        return
    manifest_path = a.out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    if a.cmd == "kitti":
        kitti_frames(a.seq, range(a.start, a.stop), a.out, manifest)
    else:
        tum_sequence(a.name, a.out, manifest)
    a.out.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

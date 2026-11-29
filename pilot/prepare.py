"""Fetch only the pinned public inputs. Reference files are a separate operation."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
from pathlib import Path
import tarfile
from urllib.request import urlopen

from .common import TARGETS, digest, dump

ROOT = Path(__file__).resolve().parents[1]
BASE = (
    "https://raw.githubusercontent.com/olile11/KITTI-datasets-Visual-Odometry/"
    "2098dbcd1725725e6a0d5391dd699c81b8df511c/gray-sequences"
)
VOCAB = (
    "https://raw.githubusercontent.com/UZ-SLAMLab/ORB_SLAM3/4452a3c4/Vocabulary/ORBvoc.txt.tar.gz"
)
VOCAB_SHA = "f8dd027f7a6cb88129821341194d7f2c75b77b3394257ddd0d2229863d1a3570"


def fetch_file(url, path, sha):
    if path.is_file() and digest(path) == sha:
        return
    with urlopen(url, timeout=90) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Unexpected input digest for {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(path)


def images(data):
    tasks = []
    for line in (ROOT / "docs/input-images.sha256").read_text().splitlines():
        sha, rel = line.split()
        dest = Path(rel)
        remote = dest.as_posix()
        if dest.parts[0] != "01":
            remote = remote.replace("image_0/", "image_l/").replace("image_1/", "image_r/")
        tasks.append((f"{BASE}/{remote}", data / dest, sha))
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda item: fetch_file(*item), tasks))


def vocabulary(path):
    if path.is_file() and digest(path) == VOCAB_SHA:
        return
    with urlopen(VOCAB, timeout=90) as r:
        buf = io.BytesIO(r.read())
    with tarfile.open(fileobj=buf, mode="r:gz") as archive:
        item = next(
            i for i in archive.getmembers() if Path(i.name).name == "ORBvoc.txt" and i.isfile()
        )
        text = archive.extractfile(item).read()
    if hashlib.sha256(text).hexdigest() != VOCAB_SHA:
        raise ValueError("Unrecognized ORB vocabulary")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text)


def references(directory, out):
    seals = {s: digest(out / f"decisions-{s}.json") for s in TARGETS}
    directory.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for s in TARGETS:
        url = f"{BASE}/{s}/{s}.txt"
        with urlopen(url, timeout=90) as response:
            data = response.read()
        path = directory / f"{s}.txt"
        if path.exists() and path.read_bytes() != data:
            raise ValueError("Reference content changed")
        path.write_bytes(data)
        hashes[s] = dict(url=url, sha256=digest(path))
    dump(out / "reference-receipt.json", dict(decisions_sha256=seals, references=hashes))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("images", "vocabulary", "references"))
    p.add_argument("path", type=Path)
    p.add_argument("--out", type=Path, default=Path("results"))
    a = p.parse_args()
    if a.mode == "images":
        images(a.path)
    elif a.mode == "vocabulary":
        vocabulary(a.path)
    else:
        references(a.path, a.out)

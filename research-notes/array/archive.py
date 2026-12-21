"""Read selected intervals of ETH WhaleSonic HDF5 files, with no third-party scripts.

Small metadata reads are cached outside the checkout. Signal reads are explicit.
We verify read boundaries, HDF5 chunk checksums and decoded data digests.
Only a complete local file can be checked against the full ETH checksum.
"""

from contextlib import contextmanager
import hashlib
import io
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

os.environ["HDF5_PLUGIN_PRELOAD"] = "::"
import h5py
import numpy as np

ORIGIN = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
ITEMS = (
    "2023-11-27--21-35-43--00-27-37.hdf5",
    "2024-01-12--07-45-06--01-33-37.hdf5",
    "2024-01-12--09-40-29--01-18-54.hdf5",
    "2024-01-12--11-16-58--01-20-09.hdf5",
)
ETH = (
    "c9809222ec7b101ec5700511196b3fac92f80efdc13c755f0d59b0f66aabffe6",
    "3a1c555c2e6b7369643198966ac41a1c6c92d4b3b91006411e7d3a01f9cfc4f2",
    "a454c91ec2011d9cf42cca7bec2c8620e5e3f9419d43310d5c843bd97d3cd170",
    "6b76893668ffdf864f9c8611ca66588ef6e44b75edad33007a4fc14fd983426c",
)
RATE = 100_000
BLOCK = 65_536


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def digest(arr):
    return hashlib.sha256(np.ascontiguousarray(arr)).hexdigest()


def write_once(path, data):
    if path.exists():
        check(path.read_bytes() == data, f"Cache conflict at {path.name}")
        return
    with NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(data)
    Path(out.name).replace(path)


def get_bytes(key, start, stop):
    """Return [start,stop) and whole length after checking the HTTP 206 reply."""
    check(
        key in ITEMS and 0 <= start < stop and stop - start <= 24_000_000, "Bad range"
    )
    n = stop - start
    reply = subprocess.run(
        [
            "curl",
            "-q",
            "-fsSL",
            "--retry",
            "3",
            "--retry-max-time",
            "160",
            "--proto",
            "=https",
            "--max-time",
            "120",
            "--connect-timeout",
            "12",
            "--range",
            f"{start}-{stop - 1}",
            "--max-filesize",
            str(n),
            "-D",
            "-",
            ORIGIN + key,
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    head, body = reply[:-n], reply[-n:]
    hits = re.findall(rb"(?im)^content-range: bytes (\d+)-(\d+)/(\d+)\s*$", head)
    check(len(body) == n and len(hits) == 1, "Missing range response")
    a, b, length = map(int, hits[0])
    check((a, b) == (start, stop - 1) and stop <= length, "Incorrect range")
    return body, length


class Ranges(io.RawIOBase):
    """Seekable read-only file for HDF5, with short-lived grouped signal blocks."""

    def __init__(self, root, index):
        self.key = ITEMS[index]
        self.home = root / "header-cache" / Path(self.key).stem
        self.home.mkdir(parents=True, exist_ok=True)
        self.length = None
        self.pos = 0
        self.blocks = []
        self.block(0)

    def block(self, base):
        stop = base + BLOCK if self.length is None else min(base + BLOCK, self.length)
        dst = self.home / str(base)
        label = self.home / "size"
        if not dst.is_file():
            data, total = get_bytes(self.key, base, stop)
            write_once(label, str(total).encode())
            write_once(dst, data)
        data = dst.read_bytes()
        total = int(label.read_text())
        check(len(data) == stop - base and self.length in (None, total), "Stale cache")
        self.length = total
        return data

    def tell(self):
        return self.pos

    def seek(self, delta, whence=0):
        self.pos = (0, self.pos, self.length)[whence] + delta
        check(self.pos >= 0, "Negative seek")
        return self.pos

    def readinto(self, buf):
        n = 0
        while n < len(buf) and self.pos < self.length:
            for base, chunk in self.blocks:
                if base <= self.pos < base + len(chunk):
                    break
            else:
                base = self.pos // BLOCK * BLOCK
                chunk = self.block(base)
            start = self.pos - base
            use = min(len(chunk) - start, len(buf) - n)
            buf[n : n + use] = chunk[start : start + use]
            self.pos += use
            n += use
        return n

    def prefetch(self, ds, i, j):
        if ds.chunks is None:
            spans = [(ds.id.get_offset() + i * 4, ds.id.get_offset() + j * 4)]
        else:
            check(ds.chunks == (RATE,) and ds.fletcher32, "Unrecognized chunk layout")
            parts = [
                ds.id.get_chunk_info_by_coord((k * RATE,))
                for k in range(i // RATE, (j + RATE - 1) // RATE)
            ]
            check(
                all(x.byte_offset is not None and x.size > 0 for x in parts),
                "Empty chunk",
            )
            spans = []
            for block in sorted(parts, key=lambda x: x.byte_offset):
                a, b = block.byte_offset, block.byte_offset + block.size
                if (
                    spans
                    and a - spans[-1][1] < 65_536
                    and b - spans[-1][0] < 20_000_000
                ):
                    spans[-1] = (spans[-1][0], b)
                else:
                    spans.append((a, b))
        for a, b in spans:
            x, total = get_bytes(self.key, a, b)
            check(total == self.length, "Length changed")
            self.blocks.append((a, x))


@contextmanager
def recording(root, index):
    check(0 <= index < len(ITEMS), "File index")
    path = root / "Recordings" / ITEMS[index]
    if path.exists():
        with path.open("rb") as stream:
            check(
                hashlib.file_digest(stream, "sha256").hexdigest() == ETH[index],
                "File digest",
            )
        with h5py.File(path, "r") as f:
            yield f, None
    else:
        reader = Ranges(root, index)
        with h5py.File(reader, "r") as f:
            yield f, reader


def obj(group, key):
    for part in key.split("/"):
        check(
            isinstance(group.get(part, getlink=True), h5py.HardLink),
            "Missing or indirect object",
        )
        group = group[part]
    if isinstance(group, h5py.Dataset):
        check(group.external is None and not group.is_virtual, "External storage")
    return group


def signal(reader, ds, start, stop):
    check(
        ds.ndim == 1
        and ds.dtype == np.dtype("<f4")
        and ds.attrs["sample_rate"] == RATE,
        "Format",
    )
    check(
        0 <= start < stop <= len(ds) and stop - start <= 28 * RATE, "Window unavailable"
    )
    try:
        if reader is not None:
            reader.prefetch(ds, start, stop)
        x = ds[start:stop]
        check(len(x) == stop - start and np.isfinite(x).all(), "Incomplete samples")
        return x
    finally:
        if reader is not None:
            reader.blocks.clear()

"""Check audio availability in seven journal video supplements. No video decoding."""

from hashlib import sha256
from pathlib import Path
import sys
import av
import numpy as np


def audit(root):
    hashes = Path(__file__).with_name("clock_audio.sha256").read_text().splitlines()
    if len(hashes) != 7:
        raise ValueError("Expected seven movie checksums")
    total = streams = nonzero = 0
    for i, line in enumerate(hashes, 2):
        digest, name = line.split()
        if name != f"41598_2025_27438_MOESM{i}_ESM.mov":
            raise ValueError(name)
        f = root / name
        if sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with av.open(
            str(f), "r", format="mov", options={"protocol_whitelist": "file"}
        ) as doc:
            tracks = doc.streams.audio
            if not tracks:
                print(name, "no audio track")
                continue
            if len(tracks) != 1:
                raise ValueError(name)
            values = active = 0
            for frame in doc.decode(tracks[0]):
                x = frame.to_ndarray()
                values += x.size
                active += int(np.count_nonzero(x))
            if not values:
                raise ValueError("empty decode")
            streams += 1
            total += values
            nonzero += active
            print(name, values, "decoded channel values,", active, "nonzero")
    print("Tracks", streams, "channel values", total, "nonzero", nonzero)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

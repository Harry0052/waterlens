"""Download the immutable source archive; verify before processing."""
from pathlib import Path
import hashlib
import sys
from urllib.request import Request, urlopen

REVISION = "f546b981d7679ace1daae81cd325555c9d7a8730"
URL = f"https://raw.githubusercontent.com/rzese/Intra-Domestic-Water-Leaks-Dataset/{REVISION}/data_cum.zip"
SHA256 = "ed8e0e25a174459cf1b573c679af25ddd490573c49d8dcff5215fc6e343efdfd"
SIZE = 3_336_260


def verify(payload):
    if len(payload) != SIZE or hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Pinned source archive failed its size or SHA-256 check")
    return payload


def fetch(path: Path) -> bytes:
    if path.is_file():
        return verify(path.read_bytes())
    with urlopen(Request(URL, headers={"User-Agent": "WaterLens research benchmark"}), timeout=30) as handle:
        payload = verify(handle.read(SIZE + 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_bytes(payload)
    temp.replace(path)
    return payload


if __name__ == "__main__":
    fetch(Path(sys.argv[1] if len(sys.argv) > 1 else "out/data_cum.zip"))

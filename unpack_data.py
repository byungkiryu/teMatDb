"""Restore large offline data tables. The Streamlit app does not need this step."""

from hashlib import sha256
import json
import lzma
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def local_file(name):
    path = (ROOT / name).resolve()
    path.relative_to(ROOT)
    return path


def main():
    manifest = json.loads((ROOT / "data_archives.json").read_text(encoding="utf-8"))
    for name, item in manifest.items():
        dest = local_file(name)
        if dest.exists():
            if sha256(dest.read_bytes()).hexdigest() == item["sha256"]:
                print("Verified", name)
            else:
                raise FileExistsError(f"Preserving modified file {name}. Use a fresh copy.")
            continue
        packed = b"".join(local_file(p).read_bytes() for p in item["parts"])
        raw = lzma.decompress(packed)
        if sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError(f"Data checksum failed for {name}")
        with dest.open("xb") as fh:
            fh.write(raw)
        print("Restored", name)


if __name__ == "__main__":
    main()

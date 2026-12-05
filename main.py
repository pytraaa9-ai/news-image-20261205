#!/usr/bin/env python3
"""Publish this entry's finished artwork to the kit's output directory.

The front page is the pre-rendered ``entry.png`` committed next to this
file.  When the make.fun kit runs this program it copies that exact
image into the directory named by ``MAKEFUN_OUTPUT_DIR``.

Nothing is drawn or re-rendered here on purpose: the image was
verified before the commit (1024x1024, under 1 MiB, rendered twice
with a byte-identical sha256), so the file the kit collects is the
same file that was checked, pixel for pixel.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def sha256_of(path: Path) -> str:
    """Return the hex sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def publish() -> int:
    here = Path(__file__).resolve().parent
    artwork = here / "entry.png"

    if not artwork.is_file():
        print(f"error: no entry image next to this script: {artwork}",
              file=sys.stderr)
        return 1

    with artwork.open("rb") as fh:
        header = fh.read(len(PNG_MAGIC))
    if header != PNG_MAGIC:
        print(f"error: {artwork} is not a PNG image "
              f"(bad magic header: {header!r})", file=sys.stderr)
        return 1

    target = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target:
        print("error: MAKEFUN_OUTPUT_DIR is not set; run as "
              "MAKEFUN_OUTPUT_DIR=<dir> python3 main.py", file=sys.stderr)
        return 1

    out_dir = Path(target)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / artwork.name
    shutil.copyfile(artwork, out_path)

    if out_path.stat().st_size == 0:
        print(f"error: copied image is empty: {out_path}", file=sys.stderr)
        return 1

    source_hash = sha256_of(artwork)
    copied_hash = sha256_of(out_path)
    if copied_hash != source_hash:
        print(f"error: copied image hash mismatch: source {source_hash} "
              f"!= copy {copied_hash}", file=sys.stderr)
        return 1

    print(f"{out_path} ({out_path.stat().st_size} bytes, "
          f"sha256 {copied_hash})")
    return 0


if __name__ == "__main__":
    raise SystemExit(publish())

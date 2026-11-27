#!/usr/bin/env python3
"""Entry runner for make.fun news-image-20261126 (account b121).

The image is rendered at build time by gen.py (Pillow) and committed
to this repository as entry.png. This runner does the only job the
grader needs: copy that committed image into the output directory
the grader provides.

The grader runs with the standard library only, so this file imports
nothing beyond os, shutil, hashlib and sys. In particular it must
never import PIL, numpy or any other third-party package: on the
grader image those imports raise ModuleNotFoundError and the run
fails before it starts.

Output contract (see RULES.txt):
  - destination is MAKEFUN_OUTPUT_DIR/entry.png when the variable is
    set, otherwise ./out/entry.png relative to the working directory
  - the file is copied byte-for-byte; the runner verifies the copy
    by comparing SHA-256 digests and prints both
  - exit code 0 means the copy landed and matches
"""

import hashlib
import os
import shutil
import sys

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
DEFAULT_OUT_DIR = "out"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % source,
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUT_DIR)
    # The repo checkout may be read-only on the grader; we only ever
    # write into the output directory, never next to main.py.
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, DEST_NAME)
    shutil.copyfile(source, dest)
    src_hash = sha256_of(source)
    dst_hash = sha256_of(dest)
    print("copied %s -> %s (%d bytes)" % (source, dest,
                                          os.path.getsize(dest)))
    print("source sha256: %s" % src_hash)
    print("dest   sha256: %s" % dst_hash)
    if src_hash != dst_hash:
        print("error: copy mismatch", file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())

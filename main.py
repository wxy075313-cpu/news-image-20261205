#!/usr/bin/env python3
"""Entry for make.fun's "Sum up 5 December's world news in one image".

The front page itself is stored in this repository as frontpage.b64
(base64 of the PNG that draw_frontpage.py draws). This program decodes
it and writes it to /output/entry.png. It uses only the standard
library, no network, no clock and no randomness, so two runs produce
byte-identical output.
"""
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    base = os.environ.get("MAKEFUN_BOT_DIR") or HERE
    with open(os.path.join(base, "frontpage.b64"), "rb") as f:
        data = base64.b64decode(f.read())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()

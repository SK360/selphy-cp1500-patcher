#!/usr/bin/env python3
"""Make a patched copy of Canon's SELPHY CP1500 firmware 1.0.8.0.

This script contains no Canon firmware. You supply Canon's own file.
The list of patches is in index.html, so keep both files together.

    python3 patch.py --list
    python3 patch.py CP1500_1080.cnn filter
    python3 patch.py CP1500_1080.cnn undo
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_patches():
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        block = re.search(r'<script type="application/json" id="patches">(.*?)</script>', f.read(), re.S)
    if not block:
        raise ValueError("Couldn't find the list of patches in index.html.")
    return json.loads(block.group(1))


def apply_patch(source, patch, source_sha256):
    """Return the patched bytes, or raise ValueError. Nothing is returned unless every check passes."""
    if hashlib.sha256(source).hexdigest() != source_sha256:
        raise ValueError("This isn't the Canon 1.0.8.0 file this was made for. Nothing was changed.")
    data = bytearray(source)
    for at, old, new in patch["edits"]:
        offset, old, new = int(at, 16), bytes.fromhex(old), bytes.fromhex(new)
        if len(old) != len(new) or data[offset:offset + len(old)] != old:
            raise ValueError("Unexpected data at 0x%x. Nothing was changed." % offset)
        data[offset:offset + len(new)] = new
    if hashlib.sha256(data).hexdigest() != patch["sha256"]:
        raise ValueError("The result failed its final check, so it wasn't saved.")
    return bytes(data)


def main():
    parser = argparse.ArgumentParser(description="Patch Canon SELPHY CP1500 firmware 1.0.8.0.")
    parser.add_argument("firmware", nargs="?", help="Canon's original CP1500_1080.cnn")
    parser.add_argument("patch", nargs="?", help="which patch to make (see --list)")
    parser.add_argument("--list", action="store_true", help="show the available patches")
    args = parser.parse_args()
    try:
        data = load_patches()
        patches = {p["id"]: p for p in data["patches"]}
        if args.list:
            for p in data["patches"]:
                print("%-8s %s. Makes %s.\n         %s" % (p["id"], p["title"], p["output"], p["about"]))
            return
        if not args.firmware or not args.patch:
            parser.error("give Canon's firmware file and a patch name, or use --list")
        if args.patch not in patches:
            parser.error("unknown patch '%s'. Choose from: %s" % (args.patch, ", ".join(patches)))
        patch = patches[args.patch]
        output = os.path.join(os.path.dirname(os.path.abspath(args.firmware)), patch["output"])
        with open(args.firmware, "rb") as f:
            result = apply_patch(f.read(), patch, data["source"]["sha256"])
        with open(output, "xb") as f:  # "x" refuses to replace an existing file
            f.write(result)
    except FileExistsError:
        sys.exit("%s already exists. Move or delete it, then try again." % output)
    except (OSError, ValueError) as e:
        sys.exit(str(e))
    print("Saved and checked: %s" % output)


if __name__ == "__main__":
    main()

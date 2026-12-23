#!/usr/bin/env python3
"""Compare the simulation in two city runs, independently of how they were drawn.

Record each run through the harness (see oa_harness.py), from the same save and commands:

  gs trace /tmp/a.trace     one line per completed update
  gs fence 6223218          pause at the first update boundary at or after this tick
  save /tmp/a.save
  gs trace off

Then:

  tools/oa_city_compare.py traces /tmp/a.trace /tmp/b.trace
  tools/oa_city_compare.py saves /tmp/a.save /tmp/b.save

Exits 0 when the runs match, 1 at the first difference and 2 for unusable input. Pauses add no
trace lines, so runs may pause at different moments. They must use the same speed at each tick:
the update size is part of the simulation.
"""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

# Where the player was looking. Nothing in the simulation reads it.
CAMERA_ONLY = {"cityViewScreenCenter", "battleViewScreenCenter"}


def fields(line: str) -> dict[str, str]:
    return dict(part.split("=", 1) for part in line.split(" ") if "=" in part)


def compare_traces(a: list[str], b: list[str]) -> str | None:
    """Return a description of the first difference, or None."""
    if not a or not b:
        raise ValueError("empty trace")
    for index, (left, right) in enumerate(zip(a, b)):
        if left == right:
            continue
        x, y = fields(left), fields(right)
        changed = [key for key in sorted(x.keys() | y.keys()) if x.get(key) != y.get(key)]
        detail = "\n".join(f"  {key}: {x.get(key)} | {y.get(key)}" for key in changed)
        previous = fields(a[index - 1]).get("tick") if index else "none"
        return f"update {index}, last matching tick {previous}\n{detail}"
    if len(a) != len(b):
        return f"lengths differ after {min(len(a), len(b))} matching updates: {len(a)} | {len(b)}"
    return None


def first_xml_difference(a: ET.Element, b: ET.Element, path: str = "") -> str | None:
    path = f"{path}/{a.tag}"
    if a.tag != b.tag or (a.text or "").strip() != (b.text or "").strip() or a.attrib != b.attrib:
        return f"{path}: {(a.text or '').strip()!r} | <{b.tag}> {(b.text or '').strip()!r}"
    left = [child for child in a if child.tag not in CAMERA_ONLY]
    right = [child for child in b if child.tag not in CAMERA_ONLY]
    for index, (x, y) in enumerate(zip(left, right)):
        difference = first_xml_difference(x, y, f"{path}[{index}]")
        if difference:
            return difference
    if len(left) != len(right):
        return f"{path}: {len(left)} | {len(right)} children"
    return None


def compare_saves(a: Path, b: Path) -> str | None:
    with zipfile.ZipFile(a) as x, zipfile.ZipFile(b) as y:
        if set(x.namelist()) != set(y.namelist()):
            return f"archive entries differ: {sorted(set(x.namelist()) ^ set(y.namelist()))}"
        for name in sorted(x.namelist()):
            left, right = x.read(name), y.read(name)
            if left == right:
                continue
            if not name.endswith(".xml"):
                return f"{name}: contents differ"
            difference = first_xml_difference(ET.fromstring(left), ET.fromstring(right))
            if difference:
                return f"{name}: {difference}"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("kind", choices=("traces", "saves"))
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    args = parser.parse_args()
    try:
        if args.kind == "saves":
            difference, count = compare_saves(args.a, args.b), None
        else:
            left, right = args.a.read_text().splitlines(), args.b.read_text().splitlines()
            difference, count = compare_traces(left, right), len(left)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if difference:
        print(f"DIFFERENT {difference}")
        return 1
    print("MATCH" if count is None else f"MATCH {count} updates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "pycdlib>=1.14"]
# ///
"""Read the Alien Dimension's strategic map from the same CD as OpenApoc.

The output holds private game data. Only bake.mjs reads it; keep it out of Git."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pycdlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assemble import palette, read, sprites, voxel_masks


def extract(cd):
    layout = np.frombuffer(read(cd, "ALIENMAP"), "<u2").reshape(10, 100, 100)
    rows = np.frombuffer(read(cd, "ALIENMAP.DAT"), np.uint8).reshape(-1, 52)
    used = np.unique(layout[layout != 0])
    if used.max() >= len(rows):
        raise ValueError("ALIENMAP does not match its tile table")
    # Two unused sprites are wider than a city sprite, so read only the map's own.
    art = sprites(cd, "ALIEN", used)
    if len(art) != len(rows) or art[:, 49:].any() or art[:, :, 65:].any():
        raise ValueError("Alien sprites do not match the 65 x 49 cells")
    # The site list is checked in; the map must agree with it. Word 85 of each
    # building record is its function, which orders the ten Battlescape maps.
    lots = np.frombuffer(read(cd, "ALBUILD.BLD"), "<u2").reshape(-1, 113)
    sites = json.loads(Path(__file__).with_name("sites.json").read_text())
    if {int(r[85]): r[1:5].tolist() for r in lots} != {s["id"]: s["lot"] for s in sites}:
        raise ValueError("sites.json does not match ALBUILD.BLD")
    # Height of each tile's solid part, 0 to 16, at every point of its cell.
    solid = np.unpackbits(voxel_masks(cd, rows), axis=-1, bitorder="little").reshape(-1, 16, 32, 32)
    tops = (solid * np.arange(1, 17, dtype=np.uint8)[:, None, None]).max(1)
    return b"".join(a.tobytes() for a in (layout, palette(cd, "PAL_01.DAT"), tops, art[:, :49, :65]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path, help="Path to the original cd.iso")
    parser.add_argument("--output", type=Path, default=Path("build/alien/map.bin"))
    args = parser.parse_args()
    cd = pycdlib.PyCdlib()
    cd.open(str(args.iso))
    try:
        data = extract(cd)
    finally:
        cd.close()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(f"Wrote {args.output} (contains private game data; keep out of Git)")

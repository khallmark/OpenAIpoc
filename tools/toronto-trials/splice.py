# /// script
# dependencies = ["duckdb", "laspy[lazrs]", "numpy", "pillow", "pyproj", "pyshp", "scipy"]
# ///
"""Quick trials: put new tracks, roads and trains into a toronto.bin whose cells stay.
uv run splice.py OLD.bin NEW.bin SOURCES [REPO]"""
import sys, zlib, struct
from pathlib import Path
import numpy as np
sys.path.insert(0, (sys.argv[4] if len(sys.argv) > 4 else '/home/user/workspace/repo') + '/tools')
import bake_toronto as b
raw = zlib.decompress(Path(sys.argv[1]).read_bytes()); at = 12
side = struct.unpack_from('<i', raw, 4)[0]; heads = []
for _ in range(2):
    cell, n = struct.unpack_from('<2i', raw, at); at += 8
    for i in range(n): heads.append((cell, *struct.unpack_from('<2hH', raw, at + 6 * i)))
    at += 6 * n
at += 3 * side * side
levels = {5: {}, 10: {}}
for cell, x, y, h in heads:
    levels[cell][x, y] = (np.frombuffer(raw, 'u1', h * 1024, at).reshape(h, 32, 32).transpose(2, 1, 0),); at += h * 1024
for cell, x, y, h in heads: at += (h + 1) * 1024
at += 1024 * len(heads)
src = Path(sys.argv[3])
tail = b.transport(src / 'transport.json', sorted(src.glob('lidar/*.laz')), levels, *([b.streets(src / 'centreline.gpkg')] if hasattr(b, 'streets') else []))
new = zlib.compress(raw[:at] + tail, 9); Path(sys.argv[2]).write_bytes(new)
print(struct.unpack_from('<i', tail)[0], 'surfaces', round(len(new) / 1e6, 2), 'MB, was', round(Path(sys.argv[1]).stat().st_size / 1e6, 2))

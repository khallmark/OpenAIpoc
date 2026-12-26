# /// script
# dependencies = ["numpy"]
# ///
"""What toronto.bin holds. uv run inspect_bin.py toronto.bin"""
import sys, zlib, struct, numpy as np
raw = zlib.decompress(open(sys.argv[1], 'rb').read())
side, half = struct.unpack_from('<2i', raw, 4); at = 12
levels = []
for _ in range(2):
    cell, n = struct.unpack_from('<2i', raw, at); at += 8
    heads = [struct.unpack_from('<2hH', raw, at + 6 * i) for i in range(n)]; at += 6 * n
    levels.append((cell, heads))
planes = [np.frombuffer(raw, 'u1', side * side, at + k * side * side).reshape(side, side) for k in range(3)]; at += 3 * side * side
print('side', side, 'half', half, 'raw MB', len(raw) / 1e6)
for more in (0, 1, None):
    for cell, heads in levels:
        for x, y, h in heads:
            at += 1024 * (1 if more is None else h + more)
n, = struct.unpack_from('<i', raw, at); at += 4
rec = np.dtype([('kind', '<i2'), ('c', '<i2', (4, 3)), ('a', '<i2', (4, 2))])
q = np.frombuffer(raw, rec, n, at); assert at + n * rec.itemsize == len(raw)
names = {6: 'road', 7: 'concrete', 8: 'track', 9: 'train', 10: 'tram'}
m = q['c'].astype(float).mean(1) / 4 + [1600, 1600, 0]
for cell, heads in levels: print('cell', cell, 'chunks', len(heads))
print('quads', n)
for k in np.unique(q['kind']):
    s = q['kind'] == k
    print(names.get(k, k), s.sum(), 'within 1500 of the tower', (np.hypot(*(m[s, :2] - [647, 3485]).T) < 1500).sum())
tr = q['kind'] == 9
c = m[tr][::5, :2]; print('train cars', len(c), 'near the corridor (x 0..2600, y 3250..3700):', ((c[:, 0] > 0) & (c[:, 0] < 2600) & (c[:, 1] > 3250) & (c[:, 1] < 3700)).sum())
road = q['kind'] == 6; z = q['c'][road][:, :, 2].mean(1) / 4
print('road quads raised >6:', (z > 6).sum(), ' on ground:', (z <= 6).sum())

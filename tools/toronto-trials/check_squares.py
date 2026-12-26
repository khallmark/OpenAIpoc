# /// script
# dependencies = ["numpy"]
# ///
"""Compare finished squares of bake_small.py with the committed toronto.bin, cell by cell."""
import glob, pickle, struct, subprocess, zlib, numpy as np
raw = zlib.decompress(subprocess.run(['git', 'show', 'origin/develop:tools/city-explorer/scenes/toronto.bin'], capture_output=True, cwd='/home/user/workspace/repo').stdout)
at = 12; hs = []
for _ in range(2):
    c, n = struct.unpack_from('<2i', raw, at); at += 8
    hs += [(c, *struct.unpack_from('<2hH', raw, at + 6 * i)) for i in range(n)]; at += 6 * n
at += 3 * 2048 * 2048; st, co, he = {}, {}, {}
for c, x, y, h in hs: st[c, x, y] = np.frombuffer(raw, 'u1', h * 1024, at).reshape(h, 32, 32); at += h * 1024
for c, x, y, h in hs: co[c, x, y] = np.frombuffer(raw, 'u1', (h + 1) * 1024, at).reshape(h + 1, 32, 32); at += (h + 1) * 1024
for c, x, y, h in hs: he[c, x, y] = np.frombuffer(raw, 'u1', 1024, at).reshape(32, 32); at += 1024
squares = same = cells = bad = 0
for f in sorted(glob.glob('/home/user/toronto-cache/*.pickle')):
    r = pickle.load(open(f, 'rb'))
    if r is None: continue
    cell, gx, gy, state, codes, heap = r; squares += 1; wrong = 0
    for cx in range(gx // 32, (gx + heap.shape[0] - 1) // 32 + 1):
        for cy in range(gy // 32, (gy + heap.shape[1] - 1) // 32 + 1):
            k = cell, cx, cy
            if k not in st: continue
            x0, x1, y0, y1 = max(gx, cx * 32), min(gx + heap.shape[0], cx * 32 + 32), max(gy, cy * 32), min(gy + heap.shape[1], cy * 32 + 32)
            a, b = (slice(x0 - gx, x1 - gx), slice(y0 - gy, y1 - gy)), (slice(y0 - cy * 32, y1 - cy * 32), slice(x0 - cx * 32, x1 - cx * 32))
            h = min(len(st[k]), state.shape[2])
            for mine, theirs in ((state[a][:, :, :h].transpose(2, 1, 0), st[k][:h][(slice(None), *b)]), (codes[a][:, :, :h].transpose(2, 1, 0), co[k][:h][(slice(None), *b)]), (heap[a].T, he[k][b])):
                wrong += int((mine != theirs).sum()); cells += theirs.size
    same += not wrong; bad += wrong
print(squares, 'squares,', same, 'identical;', bad, 'of', cells, 'values differ')

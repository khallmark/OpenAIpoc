# /// script
# dependencies = ["numpy"]
# ///
"""Put the corners of finished squares into a toronto.bin, for trials. patch_corners.py OLD NEW KEY"""
import glob, pickle, struct, sys, zlib, numpy as np
raw = bytearray(zlib.decompress(open(sys.argv[1], 'rb').read())); at = 12; hs = []
for _ in range(2):
    c, n = struct.unpack_from('<2i', raw, at); at += 8
    hs += [(c, *struct.unpack_from('<2hH', raw, at + 6 * i)) for i in range(n)]; at += 6 * n
at += 3 * 2048 * 2048 + sum(h for *_, h in hs) * 1024; co = {}
for c, x, y, h in hs: co[c, x, y] = np.frombuffer(raw, 'u1', (h + 1) * 1024, at).reshape(h + 1, 32, 32); at += (h + 1) * 1024
n = 0
for f in glob.glob(f'/home/user/toronto-cache/{sys.argv[3]}-*.pickle'):
    cell, gx, gy, state, codes, heap = pickle.load(open(f, 'rb')); W, D = heap.shape
    for cx in range(gx // 32, (gx + W - 1) // 32 + 1):
        for cy in range(gy // 32, (gy + D - 1) // 32 + 1):
            t = co.get((cell, cx, cy))
            if t is None: continue
            x0, x1, y0, y1 = max(gx, cx * 32), min(gx + W, cx * 32 + 32), max(gy, cy * 32), min(gy + D, cy * 32 + 32)
            h = min(len(t), codes.shape[2]); m = codes[x0 - gx:x1 - gx, y0 - gy:y1 - gy, :h].transpose(2, 1, 0)
            v = t[:h, y0 - cy * 32:y1 - cy * 32, x0 - cx * 32:x1 - cx * 32]; n += int((v != m).sum()); v[:] = m
open(sys.argv[2], 'wb').write(zlib.compress(bytes(raw), 6)); print(n, 'corners moved')

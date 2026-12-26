# /// script
# dependencies = ["numpy", "pycdlib"]
# ///
"""Open land of the five city maps from the CI disc image, by the rule of Toronto::openLand().
uv run open_layouts.py cd.iso OUT old|new   old: 169-177, as on develop. new: 175-177 passed through, then cleared (ecd3d9295)"""
import io, sys, numpy as np, pycdlib
iso = pycdlib.PyCdlib(); iso.open(sys.argv[1]); out = b''
paths = {}; layouts = []
for root, _, files in iso.walk(iso_path='/'):
    for f in files:
        if f.upper().startswith('CITYMAP'): paths[f.split(';')[0].strip('.').upper()] = f"{root.rstrip('/')}/{f}"
if len(sys.argv) < 4: print(paths)
for i in range(1, 6):
    b = io.BytesIO(); iso.get_file_from_iso_fp(b, iso_path=paths[f'CITYMAP{i}']); raw = b.getvalue()
    m = np.frombuffer(raw[:20000], '<u2').reshape(100, 100)
    walk = (m >= 169) & (m <= 177); seen = np.zeros((100, 100), bool)
    todo = [(y, x) for k in range(100) for y, x in ((k, 0), (k, 99), (0, k), (99, k))]
    while todo:
        y, x = todo.pop()
        if 0 <= y < 100 and 0 <= x < 100 and walk[y, x] and not seen[y, x]:
            seen[y, x] = True; todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    print(i, len(raw), 'ids', m.min(), m.max(), 'old', seen.sum(), 'new', (seen & (m <= 174)).sum())
    layouts.append(raw); out += (seen if sys.argv[3:] == ['old'] else seen & (m <= 174)).astype('u1').tobytes()
open(sys.argv[2], 'wb').write(out)
open(sys.argv[2] + '.layouts', 'wb').write(b''.join(layouts))

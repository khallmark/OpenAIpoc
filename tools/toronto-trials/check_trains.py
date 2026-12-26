# /// script
# dependencies = ["duckdb", "laspy[lazrs]", "numpy", "pillow", "pyproj", "pyshp", "scipy"]
# ///
"""check_trains.py TORONTO_BIN SOURCES: neighbours in a train, cars in ruins, freight in the north, and seeds."""
import sys, json, struct, zlib, tempfile, collections, numpy as np
from pathlib import Path
sys.path.insert(0, '/home/user/workspace/repo/tools'); import bake_toronto as b
raw = zlib.decompress(open(sys.argv[1], 'rb').read()); at = 12; hs = []
for _ in range(2):
    c, n = struct.unpack_from('<2i', raw, at); at += 8
    hs += [(c, *struct.unpack_from('<2hH', raw, at + 6 * i)) for i in range(n)]; at += 6 * n
at += 3 * 2048 * 2048; lv = {5: {}, 10: {}}
for c, x, y, h in hs: lv[c][x, y] = (np.frombuffer(raw, 'u1', h * 1024, at).reshape(h, 32, 32).transpose(2, 1, 0),); at += h * 1024
class Spy(b.Wrecks):
    def __init__(self): self.surfaces, self.cars = [], []
    def car(self, kind, paint, middle, way, roll): self.cars.append((kind, *middle, way, roll))
ways, north = [], []; to = b.from_crs(4326)
for e in json.load(open(sys.argv[2] + '/transport.json'))['elements']:
    t = e['tags']
    if t.get('railway') != 'rail' or t.get('tunnel', 'no') != 'no': continue
    p = b.place(np.stack(to.transform([q['lon'] for q in e['geometry']], [q['lat'] for q in e['geometry']]), -1))
    if not (np.abs(p - b.MIDDLE) < b.HALF - 60).all(1).any(): continue
    n = 'North Toronto' in t.get('name', ''); go = t.get('service') != 'spur' and not n
    ways.append((p, go, e['id'] & 0x7fffffff)); north += list(p) if n else []
st = b.standing(lv)
def run(w): s = Spy(); s.trains(b.joined(w), st); return np.array(s.cars)
cars = run(ways); kind, x, y, z, way, roll = cars.T
flat = np.abs(roll) < .2; d = np.stack([np.cos(way), np.sin(way)], 1); P = np.stack([x, y], 1); gaps = collections.Counter()
for i in np.flatnonzero(flat):
    r = P - P[i]; a = r @ d[i]; o = np.abs(r @ [-d[i][1], d[i][0]]); L = b.CARS[int(kind[i])][0] + 1.6
    ok = flat & (kind == kind[i]) & (o < .3) & (np.abs(np.abs(d @ d[i]) - 1) < 2e-3) & (a > 1)
    if ok.any(): g = a[ok].min() / L; gaps[1 if g < 1.1 else 2 if 1.9 < g < 2.1 else 'other'] += 1
print(len(cars), 'cars; next car in line: one length', gaps[1], ' two lengths (one missing)', gaps[2], ' other', gaps['other'])
inside = 0
for k, X, Y, _, w, r in cars:
    L, W = b.CARS[int(k)][:2]; f = np.array([np.cos(w), np.sin(w)]); s = np.array([-f[1], f[0]])
    inside += any(st(np.array([X, Y]) + f * i * L / 2 + s * j * W / 2) for i in np.linspace(-.95, .95, 9) for j in (-.95, 0, .95))
print('cars whose footprint meets a standing ruin:', inside)
nt = b.cKDTree(np.array(north)); near = nt.query(P)[0] < 30
print('cars on the North Toronto line: coaches', int((kind[near] == 0).sum()), 'freight', int((kind[near] == 1).sum()))
line = np.stack([np.linspace(-6000, -3000, 60), np.full(60, -6500.)], 1)
more = run([(line, True, 123)] + ways); old = {tuple(np.round(c, 3)) for c in cars}
print('cars that stay when an unrelated track is added:', sum(tuple(np.round(c, 3)) in old for c in more), 'of', len(cars))

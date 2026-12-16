# /// script
# dependencies = ["pycdlib", "numpy"]
# ///
"""Compare the CD's four independent slots with a private Ground extraction."""
import base64
import gzip
import io
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from struct import unpack_from

import numpy as np
import pycdlib

iso, packs = map(Path, sys.argv[1:])
cd = pycdlib.PyCdlib()
cd.open(str(iso))
patches = Path(__file__).resolve().parents[2] / 'data/resource_patch/maps'


def read(path):
    buf = io.BytesIO()
    cd.get_file_from_iso_fp(buf, iso_path='/XCOM3/' + path + ';1')
    return buf.getvalue()


def check(sector, cells):
    assert sector['size'] == list(cells.shape[:3][::-1])
    records = np.frombuffer(base64.b64decode(sector['records']), '<u4')
    slots = records >> 8
    assert np.array_equal(slots, np.flatnonzero(cells)), (name, key, 'missing or duplicate slot')
    assert np.array_equal(records & 255, cells.ravel()[slots]), (name, key, 'substitution')


loft = read('TACDATA/LOFTEMPS.DAT')
solid = {i for i, offset in enumerate(np.frombuffer(read('TACDATA/LOFTEMPS.TAB'), '<u4'))
         if i and any(n >> 8 for n in unpack_from('<24I', loft, int(offset)*4 + 8))}
catalog = {s['id']: s['count'] for s in json.loads((packs/'catalog.json').read_text())['sets']}
report = {}
for name in sorted(next(cd.walk(iso_path='/XCOM3/MAPS'))[1]):
    root = 'MAPS/' + name + '/'
    _, dirs, files = next(cd.walk(iso_path='/XCOM3/' + root[:-1]))
    stems = sorted(f[:-6] for f in files if f.endswith('.SMP;1'))
    assert stems == sorted(f[:-6] for f in files if f.endswith('.SDT;1'))
    raw = {s: np.frombuffer(read(root+s+'.SMP'), np.uint8) for s in stems}
    total = sum(int(np.count_nonzero(a)) for a in raw.values())
    if 'MAPUNITS' not in dirs or 'BUILDING.DAT;1' not in files:
        print(name, len(raw), total, 'unsupported', dirs, file=sys.stderr)
        continue
    assert catalog.pop(name) == len(raw)
    pack = json.loads(gzip.decompress((packs/f'{name}.gz').read_bytes()))
    chunk = unpack_from('<3I', read(root+'BUILDING.DAT'))
    assert list(chunk) == pack['chunk']
    sectors = dict(pack['sectors'])
    layers = [0]*4
    for stem, data in raw.items():
        key = stem[-2:]
        dims = np.multiply(chunk, unpack_from('<3I', read(root+stem+'.SDT')))
        cells = data.reshape(*dims[::-1], 4).copy()
        patch = patches/f'{name.lower()}_{key}'/'mapsector.xml'
        if patch.exists():
            for item in ET.parse(patch).findall('initial_grounds/entry'):
                pos = tuple(int(item.findtext('key/'+a)) for a in 'zyx') + (0,)
                assert cells[pos] == 0
                cells[pos] = int(item.findtext('value').split('_')[-1])
        check(sectors.pop(key), cells)
        layers = np.add(layers, np.count_nonzero(cells, axis=(0,1,2))).tolist()
        if name == '37BASE' and key == '00':
            for bits in range(16):
                cap = cells.copy()
                for y, x in np.ndindex(cap.shape[1:3]):
                    edges = (y < 2, x == dims[0]-1, y == dims[1]-1, x < 2)
                    if any(edge and not bits & (1 << i) for i, edge in enumerate(edges)):
                        cap[2:, y, x, :3] = 0
                        cap[2:, y, x, 3] = cells[0, y, x, 3]
                check(sectors.pop(f'cap{bits}'), cap)
    assert not sectors
    routes = {}
    for i, layer in enumerate(['GROUN', 'LEFT', 'RIGHT', 'FEAT']):
        table = read(root+'MAPUNITS/'+layer+'MAP.DAT')
        for j in range(1, len(table)//86):
            row = table[j*86:(j+1)*86]
            routes[i*256+j] = ('physical' if solid.intersection(row[15:35]) else
                               'visibility' if solid.intersection(row[35:55]) else 'plane')
    report[name] = dict(raw=total, layers=layers, sectors=len(raw), routes=routes)
assert not catalog and len(report) == 48
json.dump(report, sys.stdout)

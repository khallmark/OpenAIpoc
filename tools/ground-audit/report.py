"""Join isolated WebGL probes with CD usage. Output private CSV, summaries on stderr."""
import base64
import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from struct import iter_unpack

packs, coverage, masks = map(Path, sys.argv[1:])
sets = json.loads(coverage.read_text())
out = csv.writer(sys.stdout)
out.writerow('set part tag route hits sector x y z source mesh intersection iou'.split())
tags = defaultdict(set)
low = Counter()
zero = Counter()
routes = Counter()
flags = Counter()
objects = Counter()
families = Counter()
coincident = Counter()

# A front grille anchors a pair of columns. Scan toward the rear; stop before
# another front, even in stacked banks. Compare the four quarters of each rib.
def generators(cells):
    used = set()
    for (x,y,z), tag in cells.items():
        if tag != '01F1':
            continue
        rows = []
        for j in range(y,-1,-1):
            if j != y and cells.get((x,j,z)) not in ('01F2','01F3'):
                break
            row = []
            for dx,dz in [(0,0),(-1,0),(0,-1),(-1,-1)]:
                pos = x+dx,j,z+dz
                if pos in cells:
                    assert pos not in used
                    used.add(pos)
                row.append(cells.get(pos))
            rows.append(row)
        expected = [[f'01F{n+i}' for i in (0,3,6,9)]
                    for n in [1]+[2]*(len(rows)-2)+[3]]
        objects['regular' if rows == expected else 'variant',len(rows)] += 1
    objects['unassigned generator slots'] += len(cells)-len(used)


# Use source anchors, not the renderer's choice of model. Separated pieces on
# the production floor need their own review, even without an anchor.
cars = {'02F175':(9,4,38), '02F204':(7,4,29), '12F215':(8,4,32),
        '23F43':(4,8,54), '25F220':(4,8,38)}
gen = {f'01F{i}' for i in range(1,13)}
vehicle_tags = {f'{n}F{i}' for n,a,b in [('02',136,175),('02',176,204),
                ('12',184,215),('23',1,43),('25',183,220)] for i in range(a,b+1)}


def inspect(name, pack, parts):
    for sector,s in pack['sectors'].items():
        if sector.startswith('cap'):
            continue
        w,h,_ = s['size']
        engines,vehicles,physical = {},{},{}
        for (r,) in iter_unpack('<I',base64.b64decode(s['records'])):
            key = str(r & 1023)
            p = parts[key]
            tag = p['tag']
            i = r >> 10
            if p['route']=='physical':
                identity = i, pack['parts'][key][1]
                if identity in physical:
                    coincident[name,physical[identity],tag] += 1
                physical[identity] = tag
            if (r & 1023) < 768:
                continue
            pos = i%w, i//w%h, i//(w*h)
            if tag in gen:
                engines[pos] = tag
            if tag in vehicle_tags:
                assert p['route']=='vehicle', (name,sector,pos,tag,'fallback')
                vehicles[pos] = tag
        generators(engines)
        used = set()
        for (x,y,z), tag in vehicles.items():
            if tag not in cars:
                continue
            a,b,count = cars[tag]
            y -= int(tag=='02F204')
            cells = {p for p in vehicles if 0<=p[0]-x<a and 0<=p[1]-y<b and 0<=p[2]-z<2}
            assert used.isdisjoint(cells)
            used.update(cells)
            objects[tag,len(cells),count] += 1
        if len(vehicles)>len(used):
            objects[name,sector,'outside footprint'] += len(vehicles)-len(used)


for name,row in sets.items():
    pack = json.loads(gzip.decompress((packs/f'{name}.gz').read_bytes()))
    art = base64.b64decode(pack['art'])
    parts = row['parts']
    probes = json.loads((masks/f'{name[:2]}.json').read_text())['rows']
    results = {i:(a,b,c) for i,a,b,c,*_ in probes}
    assert len(results)==len(probes)==len(parts)
    for key,p in parts.items():
        tag,route,hits,i = (p[k] for k in ('tag','route','hits','sprite'))
        a,b,c = results[i]
        assert a == sum(map(bool,art[i*3185:(i+1)*3185])) and 0<=c<=min(a,b)
        score = c/(a+b-c)
        out.writerow([name,key,tag,route,hits,*p['first'],a,b,c,round(score,5)])
        tags[tag].add((name,route))
        routes[route] += 1
        if score<0.5:
            low[route] += hits
            flags[route] += 1
            families[tag] += hits
        if not b:
            zero[tag] += hits
    inspect(name,pack,parts)

for group in ('source','assembled'):
    print(group,sum((Counter(r[group]) for r in sets.values()),Counter()),file=sys.stderr)
print(len(tags),'tags;',sum(len({n for n,_ in s})>1 for s in tags.values()),'shared;',
      sum(len({r for _,r in s})>1 for s in tags.values()),'mixed routes',file=sys.stderr)
print('parts',routes,'below half',flags,low,'zero',zero,file=sys.stderr)
print('same cell and physical mesh',sum(coincident.values()),coincident.most_common(10),file=sys.stderr)
print('top flags',families.most_common(20),'objects',objects,file=sys.stderr)

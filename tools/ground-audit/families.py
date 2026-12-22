"""Build source-only family and assembly fixtures. No mesh IDs participate in grouping."""
import base64
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from struct import iter_unpack

packs, output = map(Path, sys.argv[1:])
groups = json.loads(Path(__file__).with_suffix('.json').read_text())
names = {}
for family, ranges in groups.items():
    for item in ranges.split():
        bounds = item[3:].split('-')
        for i in range(int(bounds[0]), int(bounds[-1])+1):
            tag = item[:3]+str(i)
            assert tag not in names, tag
            names[tag] = family


def sectors():
    for entry in json.loads((packs/'catalog.json').read_text())['sets']:
        name = entry['id']
        pack = json.loads(gzip.decompress((packs/f'{name}.gz').read_bytes()))
        parts = {int(k): (v[3],v[0]) for k,v in pack['parts'].items()}
        for key,sector in sorted(pack['sectors'].items()):
            if key.startswith('cap'):
                continue
            w,h,_ = sector['size']
            cells, sprites = {}, {}
            records = base64.b64decode(sector['records'])
            for (value,) in iter_unpack('<I',records):
                i = value >> 10
                # Pad each axis to prevent wraparound at the edge of a sector.
                pos = i%w + (i//w%h)*1024 + (i//(w*h))*1024**2
                slot = pos*4 + ((value>>8)&3)
                cells[slot], sprites[slot] = parts[value&1023]
            assert w<1024 and h<1024 and len(cells)==len(records)//4
            yield name,key,cells,sprites


axes = (4,4096,4194304)
hits, links = Counter(), Counter()
for name,key,cells,_ in sectors():
    hits.update(cells.values())
    for pos,tag in cells.items():
        if tag in names:
            continue
        for axis in axes:
            other = cells.get(pos+axis)
            if other and other!=tag and other not in names:
                links[tag,other,axis] += 1

# A fixed directed neighbor in *both* populations is a candidate, not proof of
# a shared object. Keep each original tag independently reviewable as well.
assert not names.keys()-hits.keys(), names.keys()-hits.keys()
peers = defaultdict(set)
for (a,b,axis),count in links.items():
    if count>=2 and hits[a]==hits[b]==count:
        peers[a].add(b)
        peers[b].add(a)
for tag in sorted(hits):
    if tag in names:
        continue
    family = 'Linked '+tag if peers.get(tag) else tag
    todo = [tag]
    while todo:
        t = todo.pop()
        if t not in names:
            names[t] = family
            todo.extend(peers.get(t,()))


def unpack(slot):
    cell = slot//4
    return cell%1024, cell//1024%1024, cell//1024**2


def components(cells):
    remaining = set(cells)
    for seed,tag in cells.items():
        if seed not in remaining:
            continue
        family = names[tag]
        todo = [seed]
        remaining.remove(seed)
        slots = []
        while todo:
            pos = todo.pop()
            slots.append(pos)
            near = [pos+step for step in (4,-4,4096,-4096,4194304,-4194304)]
            if family in groups:
                near.extend(range(pos&~3,(pos&~3)+4))
            for nxt in near:
                if nxt in remaining and names[cells[nxt]]==family:
                    remaining.remove(nxt)
                    todo.append(nxt)
        yield family,slots


variants = defaultdict(dict)
examples = {}
for name,key,cells,sprites in sectors():
    for family,slots in components(cells):
        coords = [unpack(p) for p in slots]
        origin = list(map(min,zip(*coords)))
        size = [max(values)-start+1 for values,start in zip(zip(*coords),origin)]
        offset = 4*(origin[0]+origin[1]*1024+origin[2]*1024**2)
        # Shared artwork can have different masks. Deduplicate translations only
        # when they also use the same local part IDs in the same tileset.
        signature = name, tuple((p-offset,sprites[p]) for p in sorted(slots))
        row = variants[family].get(signature)
        if row is None:
            row = dict(size=size,parts=len(slots),count=0,first=[name,key,*origin])
            variants[family][signature] = row
        row['count'] += 1
        if row['first'][:2]!=[name,key]:
            row['control'] = [name,key,*origin]
        for p in slots:
            t = cells[p]
            if t not in examples:
                examples[t] = [name,key,*unpack(p)]
            elif len(examples[t])==5 or examples[t][0]!=name:
                examples[t] = examples[t][:5]+[name,key,*unpack(p)]

assert sum(r['parts']*r['count'] for rows in variants.values() for r in rows.values()) == sum(hits.values())
output.mkdir()
fixtures = defaultdict(list)
for family,rows in variants.items():
    # Keep every distinct translated multi-slot pattern. Reassemble only its
    # members, never unrelated objects inside the bounding box.
    for idx,((_,sig),row) in enumerate(rows.items()):
        name,key,x,y,z = row['first']
        slots = [[*unpack(p),sprite] for p,sprite in sig]
        fixtures[name[:2]].append([family,idx,slots])
for prefix,items in fixtures.items():
    (output/f'{prefix}.json').write_text(json.dumps(items,separators=(',',':')))
(output/'index.json').write_text(json.dumps(dict(names=dict(sorted(names.items())),hits=hits,examples=examples,
    variants={k:list(v.values()) for k,v in variants.items()}),separators=(',',':')))
print(len(hits),'art tags;',len(variants),'groups;',sum(map(len,fixtures.values())),'patterns')

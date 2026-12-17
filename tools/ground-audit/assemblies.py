# /// script
# dependencies = ["numpy>=2"]
# ///
"""Reproject binary WebGL coverage at native scale. No paint or depth inference."""
import base64
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

fixtures, masks, coverage, output = map(Path,sys.argv[1:])
index = json.loads((fixtures/'index.json').read_text())
sets = json.loads(coverage.read_text())
variants = index['variants']
tags = defaultdict(list)


def area(a):
    return int(np.bitwise_count(a).sum())


def overlap(a,b):
    return round(area(a & b)/area(a | b),6)


def measure(slots, tiles, size):
    # A 90-degree turn sends (x,y) to (y,-x) in the camera frame. The
    # 24-pixel horizontal step is byte aligned even after packing alpha bits.
    w,h,d = size
    width = 12+3*(w+h-2)
    height = 96+12*(w+h-2)+40*(d-1)
    union = np.zeros((5,height,width),np.uint8)
    solo = np.zeros_like(union[:2])
    cuts = []
    for x,y,z,i in slots:
        if z!=len(cuts):
            assert z==len(cuts)+1
            cuts.append([overlap(*union[:2]),overlap(*solo),area(solo[1])])
            solo.fill(0)
        u,v = x,y
        for angle in range(4):
            a = 3*(u-v+h-1)
            b = 12*(u+v)+40*(d-1-z)
            if angle==0:
                solo[:,b:b+96,a:a+12] |= tiles[i,:2]
                union[:2,b:b+96,a:a+12] |= tiles[i,:2]
            else:
                union[angle+1,b:b+96,a:a+12] |= tiles[i,angle+1]
            u,v = v,w-1-u
            w,h = h,w
    cuts.append([overlap(*union[:2]),overlap(*solo),area(solo[1])])
    assert len(cuts)==d
    return dict(cuts=cuts,areas=[area(a) for a in union])


for name,record in sets.items():
    path = name[:2]+'.json'
    payload = json.loads((masks/path).read_text())
    raw = gzip.decompress(base64.b64decode(payload['masks']))
    parts = {p['sprite']:p for p in record['parts'].values()}
    tiles = np.packbits(np.frombuffer(raw,np.uint8).reshape(len(parts),5,96,96),axis=-1)
    assert sorted(r[0] for r in payload['rows'])==list(range(len(parts)))
    for i,a,b,c,right,back,left,point,final in payload['rows']:
        p = parts[i]
        assert [area(layer) for layer in tiles[i]]==[a,b,right,back,left]
        assert area(tiles[i,0]&tiles[i,1])==c
        tags[p['tag']].append((name,p['route'],p['hits'],a,b,c,right,back,left,point,final))
    for family,idx,slots in json.loads((fixtures/path).read_text()):
        row = variants[family][idx]
        assert 'areas' not in row and len(slots)==row['parts'] and row['first'][0]==name
        row.update(measure(slots,tiles,row['size']))

assert tags.keys()==index['hits'].keys()
output.mkdir()
(output/'patterns.json').write_text(json.dumps(variants,separators=(',',':')))
with (output/'art.csv').open('w') as file:
    writer = csv.writer(file)
    writer.writerow('tag family placements sets routes low_overlap side_or_rear_blank projection_MAE final_MAE example control'.split())
    for t,items in sorted(tags.items(),key=lambda pair:-index['hits'][pair[0]]):
        hits = sum(r[2] for r in items)
        assert hits==index['hits'][t]
        low = sum(r[2] for r in items if 3*r[5]<r[3]+r[4])
        blank = sum(r[2] for r in items if r[4] and not min(r[6:9]))
        denom = sum(3*r[2]*r[5] for r in items)
        values = [round(sum(r[2]*r[k] for r in items)/denom,2) if denom else '' for k in (9,10)]
        example = index['examples'][t]
        writer.writerow([t,index['names'][t],hits,len({r[0] for r in items}),
                         ' '.join(sorted({r[1] for r in items})),low,blank,*values,
                         '/'.join(map(str,example[:5])),'/'.join(map(str,example[5:]))])

with (output/'groups.csv').open('w') as file:
    writer = csv.writer(file)
    writer.writerow('family placements clusters patterns multi_slot multi_floor low_slots blank_turn_slots worst_pattern'.split())
    for family,rows in variants.items():
        def count(test):
            return sum(r['count']*r['parts'] for r in rows if test(r))
        worst = min(rows,key=lambda r:r['cuts'][-1][0])
        writer.writerow([family,count(lambda r:True),sum(r['count'] for r in rows),len(rows),
                         sum(r['parts']>1 for r in rows),sum(len(r['cuts'])>1 for r in rows),
                         count(lambda r:r['cuts'][-1][0]<.5),
                         count(lambda r:r['areas'][1] and not min(r['areas'][2:])),
                         '/'.join(map(str,worst['first']))])

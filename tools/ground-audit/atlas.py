# /// script
# dependencies = ["pillow"]
# ///
"""Build an offline, searchable atlas and a review queue from one audited bake."""
import csv
import json
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageChops

run, images, destination = map(Path,sys.argv[1:4])
revision, port, fixtures = sys.argv[4:]
ledger = run/'families'
patterns = json.loads((ledger/'patterns.json').read_text())
selection = json.loads((images/'selection.json').read_text())
art = defaultdict(list)
sets = defaultdict(set)
with (ledger/'art.csv').open() as file:
    for row in csv.DictReader(file):
        art[row['family']].append(row)
with (run/'report.csv').open() as file:
    for row in csv.DictReader(file):
        sets[row['tag']].add(row['set'])


def entry(family,rows):
    tags = art[family]
    frequency = sum(int(t['placements']) for t in tags)
    assert frequency==sum(r['count']*r['parts'] for r in rows)
    if frequency<2:
        return
    sample = rows[selection[family]]
    low = blank = missing = loss = 0
    for r in rows:
        n = r['count']*r['parts']
        iou = r['cuts'][-1][0]
        if iou<.5:
            low += n
        if not r['areas'][1]:
            missing += n
        elif not min(r['areas'][2:]):
            blank += n
        # One charge per placement even if the front and several turns fail.
        if not min(r['areas'][1:]):
            loss += n
        elif iou<.5:
            loss += n*(1-iou)
    paint = 0
    for t in tags:
        error = float(t['projection_MAE'] or 0)
        if error>=40:
            paint += int(t['placements'])*min(.5,error/128)
    isolated = sum(int(t['low_overlap']) for t in tags)
    # Separate signals can cover the very same slots. Use the strongest only.
    signals = {'Shape':loss,'Paint':paint,'Fragments':isolated/4}
    score = max(signals.values())
    reason = max(signals,key=signals.get) if score else 'Control'
    return dict(family=family,score=round(score,2),signal=reason,placements=frequency,
                low=low,blank=blank,missing=missing,isolated=isolated,paint=round(paint,2),
                patterns=len(rows),sample='/'.join(map(str,sample['first'])),
                parts=sample['parts'],overlap=round(100*sample['cuts'][-1][0],1),
                worst='/'.join(map(str,min(rows,key=lambda r:r['cuts'][-1][0])['first'])),
                tags=' '.join(t['tag'] for t in tags),
                sets=' '.join(sorted(set.union(*(sets[t['tag']] for t in tags)))))


entries = [e for f,rows in patterns.items() if (e:=entry(f,rows))]
entries.sort(key=lambda e:(-e['score'],-e['placements'],e['family']))
assert {e['family'] for e in entries}==selection.keys()
assets = destination/'strips'
assets.mkdir(parents=True)
faint = []
for rank,e in enumerate(entries,1):
    path = images/(e['family']+'.webp')
    target = assets/f'{rank}.webp'
    with Image.open(path) as image:
        assert image.format=='WEBP' and image.size==(768,144), path
        # A stippled surface can fall entirely between thumbnail samples.
        background = Image.new('RGB',image.size,image.getpixel((0,0)))
        diff = ImageChops.difference(image,background).convert('L')
        if any(diff.crop((x,0,x+192,144)).getextrema()[1]<=6 for x in range(0,768,192)):
            faint.append(e['family'])
        else:
            shutil.copyfile(path,target)
    e['rank'] = rank
if faint:
    larger = images/('large-'+destination.name)
    subprocess.run([sys.executable,Path(__file__).with_name('plates.py'),port,
                    fixtures,larger,*faint],check=True)
    for e in entries:
        if e['family'] in faint:
            with Image.open(larger/(e['family']+'.png')) as image:
                image.save(assets/f"{e['rank']}.webp",lossless=True)
with (destination/'backlog.csv').open('w') as file:
    writer = csv.DictWriter(file,['rank',*(k for k in entries[0] if k!='rank')])
    writer.writeheader()
    writer.writerows(entries)
template = Path(__file__).with_suffix('.html').read_text()
data = json.dumps(dict(revision=revision,rows=entries),separators=(',',':')).replace('<','\\u003c')
(destination/'index.html').write_text(template.replace('ATLAS_LEDGER',data))
print(len(entries),'families;',sum(e['score']>0 for e in entries),'with review signals')

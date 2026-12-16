"""Review gate for two capture directories including family patterns."""
import csv
import json
import sys
from pathlib import Path


def load(path):
    with (path/'report.csv').open() as f:
        parts = {(r['set'],r['part']): r for r in csv.DictReader(f)}
    return parts, json.loads((path/'objects.json').read_text())


before, controls = load(Path(sys.argv[1]))
after, trial = load(Path(sys.argv[2]))
assert before.keys() == after.keys() and controls.keys() == trial.keys()
flags = 0
for key, old in before.items():
    new = after[key]
    assert all(old[k] == new[k] for k in ('tag','source','hits')), key
    if ((int(old['mesh']) and not int(new['mesh'])) or
            (old['route'] in ('detail','vehicle') and new['route'] != old['route']) or
            (old['route'] != 'plane' and new['route'] == 'plane')):
        print('Check lost coverage:', *key, old['tag'], old['route'], new['route'])
        flags += 1


def iou(row):
    return row['overlap'] / (row['mesh'] + row['source'] - row['overlap'])


for name, old in controls.items():
    new = trial[name]
    assert old['source'] == new['source'], name
    print(f"{name}: {iou(old):.1%} -> {iou(new):.1%}")
    if iou(old)-iou(new) > 0.02:
        flags += 1
        print('Review whole-object silhouette:', name)


def patterns(path):
    return json.loads((Path(path)/'families/patterns.json').read_text())


reference, candidate = map(patterns, sys.argv[1:])
assert reference.keys() == candidate.keys()
for family, rows in reference.items():
    losses = []
    for old, new in zip(rows, candidate[family], strict=True):
        assert all(old[k] == new[k] for k in ('first','size','parts','count')), family
        assert old['areas'][0] == new['areas'][0], old['first']
        missing = any(a and not b for a,b in zip(old['areas'][1:],new['areas'][1:],strict=True))
        drop = 0
        for a,b in zip(old['cuts'],new['cuts'],strict=True):
            missing |= bool(a[2] and not b[2])
            drop = max(drop, a[0]-b[0], a[1]-b[1])
        if missing or round(drop,6) > .02:
            losses.append((missing,drop,old['first']))
    if losses:
        flags += len(losses)
        print(f'{family}: {len(losses)} patterns, {sum(x[0] for x in losses)} newly blank, '
              f'largest drop {max(x[1] for x in losses):.1%}, example {max(losses)[2]}')
if flags:
    sys.exit(f'{flags} changes require review')

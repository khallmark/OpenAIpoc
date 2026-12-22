"""Direct four-pass comparisons for the named groups and selected discovery probes."""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path

port, fixtures, output, *requested = sys.argv[1:]
fixtures, output = Path(fixtures), Path(output)
index = json.loads((fixtures/'index.json').read_text())
groups = list(json.loads(Path(__file__).with_name('families.json').read_text()))
groups += ['Linked 32F113','Linked 05F175','01L72','01R56','35G41','48F179','15G6','35L21']
atlas = requested == ['--atlas']
output.mkdir(exist_ok=atlas)


def browser(*args):
    return subprocess.check_output(['agent-browser','--session',f'plate{os.getpid()}',*args])


def representative(rows):
    return max(range(len(rows)),key=lambda i:(max(rows[i]['size'])<=10,
               rows[i]['count']*rows[i]['parts']))


def capture_atlas():
    selected = {f:representative(rows) for f,rows in index['variants'].items()
                if sum(r['count']*r['parts'] for r in rows)>=2}
    for path in sorted(fixtures.glob('[0-9][0-9].json')):
        cases = json.loads(path.read_text())
        ids = [i for i,(f,k,_) in enumerate(cases) if selected.get(f)==k]
        targets = {i:output/f'{cases[i][0]}.webp' for i in ids}
        pending = [i for i in ids if not targets[i].exists()]
        if pending:
            browser('eval',f"import(location.origin+'/probes.js').then(async m=>{{window.capture=await m.openAtlas('{path.stem}')}})")
        for start in range(0,len(pending),16):
            batch = pending[start:start+16]
            data = json.loads(browser('eval',f'capture({batch})'))
            for i,(family,idx,image) in zip(batch,data,strict=True):
                assert cases[i][:2]==[family,idx]
                targets[i].write_bytes(base64.b64decode(image,validate=True))
        print(path.stem,len(ids),flush=True)
    assert {p.stem for p in output.glob('*.webp')}==selected.keys()
    (output/'selection.json').write_text(json.dumps(selected))


try:
    browser('open',f'http://127.0.0.1:{port}/')
    browser('set','viewport','1280','720','2')
    if atlas:
        capture_atlas()
        sys.exit()
    for family in requested or groups:
        rows = index['variants'][family]
        # Prefer common, compact examples rather than an entire connected level.
        idx = representative(rows)
        row = rows[idx]
        prefix = row['first'][0][:2]
        fixtures_for_set = json.loads((fixtures/f'{prefix}.json').read_text())
        slots = next(s for f,i,s in fixtures_for_set if f==family and i==idx)
        options = json.dumps(dict(id=prefix,slots=slots),separators=(',',':'))
        data = browser('eval',f"import(location.origin+'/probes.js').then(m=>m.strip({options}))")
        (output/f'{family}.png').write_bytes(base64.b64decode(json.loads(data),validate=True))
        print(family,idx,*row['first'],row['parts'],flush=True)
finally:
    browser('close')

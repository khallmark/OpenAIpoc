#!/bin/bash
# Gate A controls. Private saves and traces stay in ~/private/runs.
cd /home/user/workspace/repo
R="python3 .amp/in/orb-backup/road.py"; O=$HOME/private/runs
python3 - <<'PY'
import re, zipfile
from pathlib import Path
home = Path.home()
src = zipfile.ZipFile(home/'private/ref/start.save')
with zipfile.ZipFile(home/'private/runs/rng-fault.save', 'w', zipfile.ZIP_DEFLATED) as out:
    for n in src.namelist():
        d = src.read(n)
        if n == 'gamestate.xml':
            m = re.search(rb'<rng>.*?</rng>', d, re.S)
            old = m.group(0)
            digits = list(re.finditer(rb'\d+', old))[-1]
            new = old[:digits.start()] + str(int(digits.group()) ^ 1).encode() + old[digits.end():]
            print('rng', old, '->', new)
            d = d.replace(old, new, 1)
        out.writestr(n, d)
PY
$R classic-b --fence 6223218 --fps 7
$R classic-reload --load $O/classic-a-6223218.save --no-order
$R fault-order --target 150,216 --until 6223218
$R fault-rng --load $O/rng-fault.save --until 6223218

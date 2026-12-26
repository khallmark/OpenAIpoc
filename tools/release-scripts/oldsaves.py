#!/usr/bin/env python3
"""Load saves from an earlier played build in the current one: xvfb-run ... python3 oldsaves.py OUT SAVE..."""
import sys, time
from pathlib import Path
REPO = Path('/home/user/workspace/play'); sys.path.insert(0, str(REPO / 'tools'))
import oa_play as p
out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True); bad = 0
for f in map(Path, sys.argv[2:]):
    want = 'BattleView' if 'battle' in f.name else 'CityView'
    name = f'{f.parent.name}-{f.stem}'
    port = p.free_port(17900)
    g = p.GameProcess(REPO, port, out / f'{name}.log', extra=[f'--Game.ModPath={REPO}/build/playmods', f'--Game.Load={f.resolve()}'], seed=1)
    try:
        g.start(wait_s=300); d = p.Driver(p.Harness(port=port), REPO / 'data/forms')
        d.wait_for(want, 240); d.h.key('3'); time.sleep(10)
        print('PASS', name, d.status().stage, d.h.send('gs all')[:220], flush=True)
        d.h.send(f'screenshot {out / name}.png')
    except Exception as e: bad += 1; print('FAIL', name, type(e).__name__, e, flush=True)
    finally: print(g.stop().status)
sys.exit(bool(bad))

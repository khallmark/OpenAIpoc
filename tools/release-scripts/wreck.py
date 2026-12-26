#!/usr/bin/env python3
"""Blow up furniture in a 3D battle and take pictures: before, after, and after a reload. Also shows the whole map.

  REPO=CHECKOUT xvfb-run -a -s '-screen 0 1280x960x24' python3 wreck.py live3d|classic OUT WORD   (such as 51UFO1)
The checkout needs add-blast.py's test-only commands.
"""
import re, sys, time
from pathlib import Path
here = Path(__file__).parent; src = (here / 'onemap.py').read_text()
setup = src[src.index('src ='):src.index("    view(d, 'battle')")]
exec(compile(setup + "    ready = True\nexcept SystemExit: print(g.stop()); raise\n", 'onemap.py', 'exec'))
def spots(): return [tuple(map(int, m)) for m in re.findall(r'at=(\d+),(\d+),(\d+),(\d+)', q(d, 'clusters'))]
def zoom(n):
    d.h.key('t'); time.sleep(2)
    for _ in range(n): d.h.send('scroll 640 300 1'); time.sleep(.6)
def look(prefix, places):
    for i, (x, y, z, _) in enumerate(places):
        q(d, f'centre {x} {y} {z}'); time.sleep(4); shot(d, f'{prefix}-{i}')
        a = q(d, 'view3d')
        if mode == 'live3d': check(f'{prefix} {i} is 3D', 'active=1' in a and 'outdated=0' in a, a)
def errors(tag):
    bad = [l for l in (out / f'{tag}.log').read_text(errors='replace').splitlines() if 'MusicTrack' not in l and re.match(r'[EF] ', l)]
    check(f'{tag}: no errors in the log', not bad, '\n'.join(l[:200] for l in bad[:5]))
try:
    print(q(d, 'reveal'), q(d, 'clusters'), flush=True); time.sleep(3)
    if mode == 'live3d': check('3D', *active(d))
    places = spots(); whole = re.search(r'alive=\d+', q(d, 'clusters'))[0]; print('furniture', places)
    if not places:  # A crash site: look at four points across the map instead.
        size = list(map(int, re.findall(r'\d+', q(d, 'battle_map'))))[:2]; print('map', size)
        places = [(size[0] * i // 6, size[1] * j // 6, 0, 0) for i, j in ((2, 2), (4, 2), (2, 4), (4, 4))]
    shot(d, 'whole'); zoom(2)
    look('before', places)
    for i, (x, y, z, _) in enumerate(places): print(i, q(d, f'blast {x} {y} {z} {(60, 120, 60, 120)[i] if places[i][3] else 250}'), flush=True)
    d.click_id('BUTTON_SPEED2', d.status()); time.sleep(4); print('clock runs', q(d, 'time')); time.sleep(8)
    end = time.time() + 120
    while time.time() < end and re.search(r'moving=[1-9]', q(d, 'view3d')): time.sleep(3)
    d.click_id('BUTTON_SPEED0', d.status()); time.sleep(3); print(q(d, 'clusters'), flush=True); print('was', whole)
    look('after', places); f = save(d, 'blown'); check('game keeps running', g.proc.poll() is None)
finally: print(g.stop())
errors('onemap')
g, d = start('blown-reload', [f'--Game.Load={f}'])
try:
    d.wait_for('BattleView', 300)
    if mode == 'live3d': check('3D after reload', *active(d))
    print(q(d, 'clusters')); zoom(2); look('reloaded', places); check('game keeps running after reload', g.proc.poll() is None)
finally: print(g.stop())
errors('blown-reload')
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))

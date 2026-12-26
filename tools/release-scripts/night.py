#!/usr/bin/env python3
"""Pictures of the same buildings by day and at 21:00, for tube lights, gallery windows and grass banks.

  xvfb-run -a -s '-screen 0 1280x960x24' python3 night.py live3d|classic OUT CITY_SAVE [BUILDING...]
"""
import re, sys, time
from pathlib import Path
src = (Path(__file__).parent / 'play.py').read_text(); save_file = Path(sys.argv[3]).resolve()
places = sys.argv[4:] or ['BUILDING_' + n for n in ('ALDOUS_HUXLEY_EMPORIUM', 'EDEN_MANSIONS', 'NIRVANA_MANSIONS', 'ATLANTIS_APARTMENTS', 'BABYLON_APARTMENTS', 'QUADRAX_TOWER', 'THE_SENATE')]
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
def hour(): m = re.search(r'time=(\d+):(\d+)', q(d, 'time')); return int(m[1]) + int(m[2]) / 60 if m else -1
def pictures(tag):
    for b in places:
        a = q(d, 'centre_on_building ' + b); check(f'{tag} {b} centred', 'centred=1' in a, a)
        time.sleep(4); shot(d, f'{tag}-{b[9:].lower()}')
g, d = start('night', [f'--Game.Load={save_file}'])
try:
    d.wait_for('CityView', 240); d.h.key('0')
    if mode == 'live3d': ok, a = active(d); check('city is drawn in 3D', ok, a)
    pictures('day'); end = time.time() + 900
    while hour() < 21 and time.time() < end:
        if d.status().stage != 'CityView': d.pump(1)
        d.h.key('5'); time.sleep(1)
    d.pump(2); d.h.key('0'); time.sleep(4); check('it is 21:00', 21 <= hour() < 23, q(d, 'time'))
    pictures('night'); check('game keeps running', g.proc.poll() is None)
finally: print(g.stop())
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))

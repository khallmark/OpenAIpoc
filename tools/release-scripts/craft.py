#!/usr/bin/env python3
"""Whole, damaged, stunned and crashed craft in rows above the city, in 3D and in Classic.

  REPO=CHECKOUT xvfb-run -a -s '-screen 0 1280x960x24' python3 craft.py live3d|classic OUT CITY_SAVE
The checkout needs add-craft.py's test-only command.
"""
import re, sys, time
from pathlib import Path
here = Path(__file__).parent; src = (here / 'play.py').read_text()
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
g, d = start('craft', [f'--Game.Load={Path(sys.argv[3]).resolve()}'])
try:
    d.wait_for('CityView', 240); d.h.key('0'); time.sleep(2)
    print(q(d, 'centre_on_base')); r = q(d, 'craft_rows'); check('craft made', 'made=40' in r, r); time.sleep(5)
    if mode == 'live3d': check('3D', *active(d))
    print(q(d, 'view3d')); shot(d, 'rows')
    for _ in range(3): d.h.send('scroll 640 300 1'); time.sleep(1.5)
    shot(d, 'rows-close'); a = q(d, 'view3d'); print(a)
    f = save(d, 'craft'); d.click_id('BUTTON_SPEED1', d.status()); time.sleep(8); shot(d, 'later'); check('game keeps running', g.proc.poll() is None)
finally: print(g.stop())
bad = [l for l in (out / 'craft.log').read_text(errors='replace').splitlines() if 'MusicTrack' not in l and re.match(r'[EF] ', l)]
check('no errors in the log', not bad, '\n'.join(l[:200] for l in bad[:5]))
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))

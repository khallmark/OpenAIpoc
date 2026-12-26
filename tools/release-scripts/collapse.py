#!/usr/bin/env python3
"""Make a city building collapse in the running game and take pictures: before, during, after, turned.

  xvfb-run -a -s '-screen 0 1280x960x24' python3 collapse.py live3d|classic OUT CITY_SAVE [BUILDING NAME]
Uses the game's own debug collapse (F1, then Ctrl+Shift+Alt+right click on the building).
"""
import re, sys, time
from pathlib import Path
src = (Path(__file__).parent / 'play.py').read_text()
save_file = Path(sys.argv[3]).resolve(); name = ' '.join(sys.argv[4:]) or 'BUILDING_GEORGE_ORWELL_BLOCK'
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
def falling():
    a = q(d, 'view3d'); m = re.search(r'falling=(\d+)', a); return int(m[1]) if m else -1, a
g, d = start('collapse', [f'--Game.Load={save_file}', '--OpenApoc.NewFeature.DebugCommandsVisible=1'])
try:
    d.wait_for('CityView', 240); d.h.key('0')
    if mode == 'live3d': ok, a = active(d); check('city is drawn in 3D', ok, a)
    where = q(d, 'centre_on_building ' + name); print(where); time.sleep(4)
    m = re.search(r'at=(-?\d+),(-?\d+)', where); w, h = 1280, 720
    x, y = (int(m[1]), int(m[2])) if m and 0 < int(m[1]) < w and 0 < int(m[2]) < h - 130 else (w // 2, h // 2)
    if 'CLICK' in __import__('os').environ: x, y = map(int, __import__('os').environ['CLICK'].split(','))
    shot(d, 'collapse-0-before')
    raw = d.h.send
    def send(line, limit=300):  # Keys, moves and pictures may be repeated while the game is busy. A click may not.
        t = time.time()
        while True:
            try: r = raw(line); break
            except (TimeoutError, OSError):
                if g.proc.poll() is not None or time.time() - t > limit or line.startswith('click'): raise
                time.sleep(1)
        if time.time() - t > 3: print(f'   waited {time.time() - t:.1f} s for: {line}', flush=True)
        return r
    d.h.send = send
    send('key F1'); time.sleep(.5); shot(d, 'collapse-0-debug')
    keys = ('Left Shift', 'Left Ctrl', 'Left Option' if sys.platform == 'darwin' else 'Left Alt')  # SDL's names
    for k in keys: print(k, send('keydown ' + k))
    print(send(f'click {x} {y} right'), x, y, flush=True)
    for k in keys: send('keyup ' + k)
    send('key F1'); send('move 1270 10'); t0 = q(d, 'time')
    q(d, 'view3d'); d.h.key('1'); most = 0
    ticks = lambda: int(re.search(r'ticks=(\d+)', q(d, 'time'))[1])
    begin = last = ticks(); end = time.time() + 900; pictures = 0; quiet = 0; seen = begin
    while time.time() < end and quiet < 3:  # Until nothing has fallen for three looks. A slow machine needs minutes.
        n, a = falling(); most = max(most, n); now = ticks()
        quiet = quiet + 1 if most and not n and now > seen else 0 if n else quiet; seen = now
        if now - last >= 40 or not pictures:
            last = now; pictures += 1; print(now - begin, 'ticks', n, 'falling', flush=True)
            if pictures <= 40: shot(d, f'collapse-1-{pictures:02}-{now - begin:04}')
        if mode == 'live3d' and not most and now - begin >= 300: check('the click made the building fall', False); break
        if mode == 'classic' and now - begin >= 900: break  # Classic does not count falling parts.
        time.sleep(.2)
    if mode == 'live3d': check('collapse ends', quiet >= 3, f'{last - begin} ticks, {falling()[0]} still falling')
    d.h.key('0'); time.sleep(3); print('time', t0, '->', q(d, 'time'))
    if mode == 'live3d': check('3D view saw falling parts', most > 0, str(most))
    shot(d, 'collapse-2-after')
    if mode == 'live3d':
        for i in range(3):
            send('keydown q'); time.sleep(3); send('keyup q'); time.sleep(3); shot(d, f'collapse-3-turned-{i}')
        for i in range(4): send(f'scroll {w // 2} {h // 2} 1'); time.sleep(.5)
        time.sleep(3); shot(d, 'collapse-4-close')
        check('still 3D', 'active=1' in q(d, 'view3d'))
    d.h.key('3'); time.sleep(60); d.pump(3); d.h.key('0'); time.sleep(3)
    check('game keeps running', d.status().stage == 'CityView' and g.proc.poll() is None, q(d, 'time')); shot(d, 'collapse-5-later')
finally: print(g.stop())
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))

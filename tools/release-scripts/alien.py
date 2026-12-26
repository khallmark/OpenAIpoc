#!/usr/bin/env python3
"""Break alien buildings in the native game and take pictures: before, falling, after, and after a reload.

  REPO=CHECKOUT xvfb-run -a -s '-screen 0 1280x960x24' python3 alien.py live3d|classic OUT ALIEN_SAVE
The checkout needs add-break.py's test-only command.
"""
import re, sys, time
from pathlib import Path
here = Path(__file__).parent; src = (here / 'play.py').read_text(); save_file = Path(sys.argv[3]).resolve()
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
aim = (here / 'aliencrash/shoot.py').read_text(); aim = aim[aim.index('def h(s):'):aim.index('for a in sys.argv[2:]')]
PLACES = {  # Map cells, as cuts.md lists them. Game tiles are these plus 20, 20 and 1.
    'pod': [(83, 49, 5), (82, 49, 6)], 'gate': [(75, 26, 5), (76, 26, 4)],
    'rock': [(92, 83, 7), (92, 83, 6), (93, 83, 6), (93, 83, 5), (93, 84, 6), (93, 84, 5), (93, 82, 6)],
    'plants': [(52, 29, 1), (53, 29, 1), (52, 30, 1), (53, 30, 1)]}
def middle(cells): return [sum(c[i] for c in cells) / len(cells) + (20.5, 20.5, 1.5)[i] for i in range(3)]
def patient(d):
    raw = d.h.send
    def send(line):  # Keys, wheel, pictures and questions may be repeated while the game is busy. A break may not.
        end = time.time() + 240
        while True:
            try: return raw(line)
            except (TimeoutError, OSError):
                if g_proc[0].poll() is not None or time.time() > end or ' break ' in line: raise
                time.sleep(1)
    d.h.send = send
g_proc = [None]
def aim_at(d, prefix, name):
    space = {'time': time, 'random': __import__('random'), 'send': lambda _h, _p, s, _t: d.h.send(s)}; exec(aim, space)
    try: space['shot'](f'{out}/{prefix}-', name, *middle(PLACES[name]), 45, 30, 4)
    except SystemExit as e: check(f'{prefix} {name} pictured', False, str(e))
def falling(d): m = re.search(r'falling=(\d+)', q(d, 'view3d')); return int(m[1]) if m else -1
def opened(tag, load):
    g, d = start(tag, [f'--Game.Load={load}']); g_proc[0] = g.proc; patient(d); d.wait_for('CityView', 240); d.h.key('0')
    if mode == 'live3d': ok, a = active(d); check(f'{tag}: Alien Dimension is drawn in 3D', ok, a)
    else: time.sleep(5); check(f'{tag}: Classic', 'active=0' in q(d, 'view3d'))
    shot(d, tag + '-wide'); return g, d
def closed(g, tag):
    check(f'{tag}: game keeps running', g.proc.poll() is None); print(g.stop())
    bad = [l for l in (out / f'{tag}.log').read_text(errors='replace').splitlines() if 'MusicTrack' not in l and (re.match(r'[EF] ', l) or 'No paint for damage' in l)]
    check(f'{tag}: no errors in the log', not bad, '\n'.join(l[:200] for l in bad[:5]))
def break_all():
    g, d = opened('whole', save_file)
    for name, cells in PLACES.items():
        if mode == 'live3d': aim_at(d, 'before', name)
        hits = [q(d, 'break %d %d %d' % (x + 20, y + 20, z + 1)) for x, y, z in cells]
        check(f'{name} broke', any(re.search(r'broken=[1-9]', r) for r in hits), ' '.join(r.replace('OK ', '') for r in hits))
        d.h.key('1'); counts = []
        for i in range(5):
            time.sleep(.4); a = q(d, 'view3d'); counts.append((falling(d), re.findall(r'sprites=\d+', a))); shot(d, f'fall-{name}-{i}')
        end = time.time() + 200
        while time.time() < end and falling(d) > 0: time.sleep(2)
        time.sleep(4); d.h.key('0'); time.sleep(3); print(name, 'falling', counts, flush=True)
        a = q(d, 'view3d'); shot(d, f'after-{name}'); check(f'{name}: settled', falling(d) == 0, a)
        if mode == 'live3d': check(f'{name}: still 3D', 'active=1' in a)
    f = save(d, 'broken'); closed(g, 'whole'); return f
f = break_all(); g, d = opened('reload', f)
if mode == 'live3d': aim_at(d, 'reloaded', 'pod'); aim_at(d, 'reloaded', 'rock')
closed(g, 'reload')
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))

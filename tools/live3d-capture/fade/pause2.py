"""pause2.py NAME YAW PITCH ZOOM X Y [diag]: hit a building, pause once the blast has cleared and before the fall, wait 25 s, then let time run."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
name, yaw, pitch, z, x, y = sys.argv[1], *map(int, sys.argv[2:7]); d = OUT/f'pause2-{name}'; d.mkdir(exist_ok=True)
for f_ in d.glob('*.png'): f_.unlink()
p = start('corner.save', 8)
try:
    h('click 345 568'); time.sleep(.5); h('keydown l'); h('keyup l'); aim(yaw, pitch, z); print(h('gs view3d')); h(f'screenshot {d}/000.png'); n = LOG.stat().st_size
    for k in ('left alt', 'left ctrl', 'left shift'): h('keydown '+k)
    h(f'click {x} {y} right')
    for k in ('left alt', 'left ctrl', 'left shift'): h('keyup '+k)
    h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(n); print(re.findall(r'CLICKED \w+ SCENERY \S+ at .{0,60}', g.read())[:1])
    h('control BUTTON_SPEED1 click')
    for i in range(1, 41): h(f'screenshot {d}/a{i:02}.png')
    h('control BUTTON_SPEED0 click'); h(f'screenshot {d}/hit.png'); print(h('gs view3d')); time.sleep(25); h(f'screenshot {d}/waited.png'); print(h('gs view3d'))
    h('control BUTTON_SPEED1 click')
    for i in range(1, 101): h(f'screenshot {d}/{i:03}.png')
    time.sleep(12); h(f'screenshot {d}/999.png'); print(h('gs view3d'))
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

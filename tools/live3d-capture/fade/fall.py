"""fall.py: bring down the building in the cutaway, in front of the car, and watch it fall from a low view."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
p = start('corner.save', 4); d = Path('/tmp/fall'); d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
try:
    h('click 345 568'); time.sleep(.5); h('keydown l'); h('keyup l'); aim(45, 15, 6); h(f'screenshot {d}/00.png'); at = LOG.stat().st_size
    for k in ('left alt', 'left ctrl', 'left shift'): h('keydown '+k)
    h('click 790 478 right')
    for k in ('left alt', 'left ctrl', 'left shift'): h('keyup '+k)
    h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(at); print(re.findall(r'CLICKED \w+ SCENERY \S+ at .{0,60}', g.read())[:2])
    h('control BUTTON_SPEED1 click')
    for i in range(1, 24): time.sleep(.25); h(f'screenshot {d}/{i:02}.png')
    time.sleep(15); h(f'screenshot {d}/24.png'); print(h('gs view3d')[:60], h('status')[:40])
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

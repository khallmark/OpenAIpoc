"""fall2.py NAME YAW PITCH ZOOM X Y [X Y ...]: bring down the building at each point, watch it fall, write ~/private/runs/fall-NAME/."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
name, yaw, pitch, z = sys.argv[1], *map(int, sys.argv[2:5]); at = sys.argv[5:]  # X Y on the screen, or x,y,z of a tile
p = start('corner.save', 12); d = OUT/f'fall-{name}'; d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
try:
    h('click 345 568'); time.sleep(.5); h('keydown l'); h('keyup l'); aim(yaw, pitch, z)
    if os.environ.get('YAW'):
        # step back and forth until the view is near enough to compare
        for _ in range(60):
            e = (view()[0] - float(os.environ['YAW']) + 180) % 360 - 180
            if abs(e) < 1.2: break
            k = YAW[1] if e > 0 else YAW[0]; h('keydown '+k); time.sleep(.12); h('keyup '+k); time.sleep(.4)
        h('gs centre_on_selected'); time.sleep(2)
    print(h('gs view3d')); h(f'screenshot {d}/000.png'); n = LOG.stat().st_size
    for k in ('left alt', 'left ctrl', 'left shift'): h('keydown '+k)
    if ',' in at[0]: at = [round(v) for t in at for v in screen(*map(float, t.split(',')))]
    print('click', at)
    for x, y in zip(at[::2], at[1::2]): h(f'click {x} {y} right')
    for k in ('left alt', 'left ctrl', 'left shift'): h('keyup '+k)
    h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(n); print(re.findall(r'CLICKED \w+ SCENERY \S+ at .{0,60}', g.read())[:4])
    h(f'screenshot {d}/click.png'); print(h('status')[:90])
    if 'MessageBox' in h('status'): h('key return'); time.sleep(1); print(h('status')[:60])
    time.sleep(.3); h(f'screenshot {d}/paused.png')
    h('control BUTTON_SPEED1 click')
    for i in range(1, 131): h(f'screenshot {d}/{i:03}.png')
    time.sleep(15); h(f'screenshot {d}/999.png')
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

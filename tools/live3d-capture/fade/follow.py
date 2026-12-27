"""follow.py NAME SAVE ICONX YAW PITCH ZOOM GX GY FRAMES [diag-pause-frame]: order the car to a tile, follow it, one picture per small step.
Writes ~/private/runs/follow-NAME/NNN.png and track.json (place of the car, view) for matching two builds."""
import sys, json; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live, os
if sys.argv[1] == 'gate-fade': os.environ.setdefault('EXACT', '-2.628503639999998 9 4.695358')
from live import *
name, save, icon, yaw, pitch, z, gx, gy, frames = sys.argv[1:10]; d = OUT/f'follow-{name}'; d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
p = live.start(save, 30); track = []
try:
    h(f'click {icon} 568'); time.sleep(.4); h('keydown l'); h('keyup l')
    # In Classic any tile can be reached with a click after moving the view there.
    if gx != '-':  # else it keeps the order of the save
        aim(45, 30, 0)
        for _ in range(20):
            x, y = screen(float(gx)+.5, float(gy)+.5, 2.1); k = 'down' if y > 400 else 'up' if y < 100 else 'left' if x < 60 else 'right' if x > 960 else ''
            if not k: break
            hold(k, .3)
        h('control BUTTON_GOTO_LOCATION click')
        print('order at', x, y); h(f'click {int(x)} {int(y)}'); print(h('gs selected'))
    if os.environ.get('LIT'): h('keydown l'); h('keyup l')
    aim(int(yaw), int(pitch), int(z)); os.environ.get('EXACT') and (h('gs view3d '+os.environ['EXACT']), wait_frame(3)); print(h('gs view3d')); h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(1); h(f'screenshot {d}/start.png')
    # STEP ticks of the game (144 a second) for each picture. TURN=a,b: hold the turn key for these pictures.
    tick = lambda: int(re.search(r'ticks=(\d+)', h('gs time'))[1]); t = tick(); step = int(os.environ.get('STEP', 43)); turn = [int(v) for v in os.environ.get('TURN', '-1,-1').split(',')]
    if skip := int(os.environ.get('SKIP', 0)):
        t += skip; h(f'gs fence {t}'); h('control BUTTON_SPEED4 click')
        while tick() < t: time.sleep(.2)
        print('at', tick())
    
    for i in range(int(frames)):
        if i == turn[0]: h('keydown q')
        if i == turn[1]: h('keyup q')
        t += step; h(f'gs fence {t}'); h('control BUTTON_SPEED4 click')
        for _ in range(100):
            if tick() >= t: break
            time.sleep(.03)
        h(f'screenshot {d}/{i:03}.png')
        if i % 10: continue
        c = f(h('gs camera')); v = f(h('gs view3d'))
        track.append([float(c[k]) for k in 'xyz']+[float(v['yaw']), int(v.get('faded', 0))])
    h('control BUTTON_SPEED0 click'); time.sleep(1.5); h(f'screenshot {d}/paused.png'); print('paused', h('gs view3d'), h('gs selected'))
    (d/'track.json').write_text(json.dumps(track)); print(track)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

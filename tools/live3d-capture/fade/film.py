"""film.py NAME SCENE: matched clips. Exact camera angles from the private hook (OA_EXE), exact game ticks from the fence.
SCENE: drive (fade.save, follow), turn (w-34.save, paused, follow on then off), hill, fall (corner.save, classic angle), falllow."""
import sys, math; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
name, scene = sys.argv[1:3]; d = OUT/f'film-{scene}-{name}'; d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
save = {'drive': 'fade.save', 'turn': 'w-34.save', 'hill': 'corner.save', 'fall': 'corner.save', 'falllow': 'corner.save'}[scene]
p = live.start(save, 30); n = 0
C = math.sqrt(2)
def cam(yaw, pitch, zoom, at=None): h(f'gs view3d {yaw} {pitch} {C*zoom}' + (' '+' '.join(map(str, at)) if at else ''))
def snap(wait=.35):
    global n
    time.sleep(wait); h(f'screenshot {d}/{n:03}.png'); n += 1
tick = lambda: int(re.search(r'ticks=(\d+)', h('gs time'))[1])
def run(t):
    h(f'gs fence {t}'); h('control BUTTON_SPEED4 click')
    for _ in range(400):
        if tick() >= t: return
        time.sleep(.03)
    raise SystemExit('clock did not reach the fence')
try:
    h('click 345 568'); time.sleep(.5); print(h('gs selected'))
    h('gs centre_on_selected'); time.sleep(1)
    if scene == 'drive':
        cam(45, 14, 2.2); h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(2); t = tick()
        for _ in range(72): t += 30; run(t); snap(.15)
        print(h('gs camera'), h('gs selected'))
    elif scene == 'turn':
        h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(1)
        for i in range(37): u = i/36; cam(45+180*u, 30-18*u, 1+1.35*u); snap()
        h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(1)
        for i in range(37): u = 1-i/36; cam(45+180*u, 30-18*u, 1+1.35*u); snap()
    elif scene == 'hill':
        at = list(map(float, os.environ['AT'].split(',')))
        for i in range(37): u = i/36; cam(45+120*u, 30-18*u, 1+1.35*u, at); snap()
    else:
        cam(*((45, 30, 1) if scene == 'fall' else (45, 14, 2.2))); time.sleep(1); snap()
        for k in ('left alt', 'left ctrl', 'left shift'): h('keydown '+k)
        x, y = (int(v) for v in screen(*map(float, os.environ.get('AT', '103,89.5,2.3').split(','))))
        m = LOG.stat().st_size; h(f'click {x} {y} right')
        for k in ('left alt', 'left ctrl', 'left shift'): h('keyup '+k)
        h('key F1'); h('key F1')
        with open(LOG, errors='replace') as g: g.seek(m); print('hit', (x, y), re.findall(r'CLICKED \w+ SCENERY \S+ at .{0,40}', g.read())[:2])
        if 'MessageBox' in h('status'): h('key return'); time.sleep(1)
        snap(); t = tick()
        for _ in range(60): t += 12; run(t); snap(.15)
        time.sleep(25); t += 200; run(t); snap(3)
    print(n, h('gs view3d'))
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

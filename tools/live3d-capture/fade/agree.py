"""agree.py SAVE ICONX NAME [views]: at each camera angle, compare what a pixel shows (diag module) with what a click hits.
OA_MODS names the diag mods folder, OA_WHICH=base the unchanged game."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live, json
from live import *
from PIL import Image
save, icon, name = sys.argv[1:4]; only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
mods = Path(os.environ.get('OA_MODS', str(REF/'data/mods-diag')))
_popen = subprocess.Popen
def popen(cmd, **k): return _popen([f'--Game.ModPath={mods}' if c.startswith('--Game.ModPath') else c for c in cmd], **k)
live.subprocess.Popen = popen
VIEWS = {'classic': (45, 30, 0), 'near': (45, 30, 6), 'left': (0, 30, 6), 'right': (90, 30, 6), 'behind': (225, 30, 6), 'side': (135, 30, 6),
  'low': (45, 15, 6), 'lowturned': (0, 15, 6), 'lowbehind': (225, 15, 6), 'lowest': (90, 9, 6), 'steep': (45, 60, 6), 'street': (45, 15, 10)}
def clicked(x, y):
    h('control BUTTON_GOTO_LOCATION click'); at = LOG.stat().st_size; h(f'click {x} {y}')
    if 'stage=CityView' not in h('status'): print('    dialog after', x, y, h('status')); key('escape')
    h('key F1'); h('key F1')  # a warning flushes the log, which holds back info lines
    with open(LOG, errors='replace') as g: g.seek(at); s = g.read()
    v = re.search(r'CLICKED VEHICLE (.+?) at', s); w = re.search(r'SECONDARY CLICK ON VEHICLE (.+?) at', s)
    t = re.search(r'CLICKED \w+ SCENERY (\S+) at \D*(-?\d+)\D+(-?\d+)\D+(-?\d+)', s)
    return (v or w) and (v or w)[1], t and tuple(int(t[i]) for i in (2, 3, 4)), bool(w)
p = live.start(save, 1); total = []; CAR = int(os.environ.get('CAR', 12))
try:
    h(f'click {icon} 568'); time.sleep(.4); print(h('gs selected'), flush=True); h('keydown l'); h('keyup l')
    for v, place in VIEWS.items():
        if only and v not in only: continue
        if v != list(VIEWS)[0] and os.environ.get('FOLLOW') and total: h('control BUTTON_FOLLOW_VEHICLE toggle')
        aim(*place)
        if os.environ.get('FOLLOW'): h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(12); print(h('gs view3d'))
        a = view(); im = Image.open(shot(f'agree-{name}-{v}')).convert('RGB'); px = im.load()
        cam = f(h('gs camera')); good = bad = 0; off = []; car = []; miss = []
        for y in range(30, 500, 47) if 'CARONLY' not in os.environ else ():
            for x in range(40, 1000, 107):
                r, g, b = px[x, y]
                same = [px[x+i, y+j] for i in (-2, 0, 2) for j in (-2, 0, 2)]
                if (r, g, b) == (255, 0, 255) or r > 99 or g > 99 or len({(q[0], q[1]) for q in same}) > 1 or max(q[2] for q in same)-min(q[2] for q in same) > 12: continue
                veh, t, second = clicked(x, y); see = (r+20, g+20, b/16+1)
                ok = t is not None and max(abs(t[0]-see[0]), abs(t[1]-see[1])) <= 1 and abs(t[2]+.5-see[2]) <= 1.6
                good += ok; bad += not ok
                if not ok: off.append(((x, y), tuple(round(q, 1) for q in see), t, veh))
        body = [(x, y) for y in range(20, 500) for x in range(20, 1004) if px[x, y] == (255, 0, 255) and all(px[x+i, y+j] == (255, 0, 255) for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)))]
        near = [q for q in body if abs(q[0]-512) < 150 and abs(q[1]-320) < 150]
        at = [near[int((i+.5)*len(near)/CAR)] for i in range(CAR)] if near else []
        hit = [clicked(*q) for q in at]
        for q, c in zip(at, hit):
            if not c[0]: print('     car missed at', q, 'got', c, flush=True)
        n = sum(bool(c[0]) for c in hit)
        r = dict(view=v, yaw=round(a[0]), pitch=round(a[1], 1), zoom=round(a[2], 1), scenery=[good, good+bad], vehicle=[n, len(hit)], pixels=len(near), cam=cam, off=off[:12]); total.append(r)
        print(v, 'yaw', r['yaw'], 'pitch', r['pitch'], 'zoom', r['zoom'], 'scenery ok', good, 'of', good+bad, 'vehicle hit', n, 'of', len(hit), 'pixels', len(near), h('status')[:22], flush=True)
        for o in off[:6]: print('    ', *o, flush=True)
    (OUT/f'agree-{name}.json').write_text(json.dumps(total, default=str))
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

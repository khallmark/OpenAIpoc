"""miss.py SAVE ICONX VIEW...: what the clicks on the drawn car hit when they miss it."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
from PIL import Image
save, icon, *views = sys.argv[1:]
def hit(x, y):
    h('control BUTTON_GOTO_LOCATION click'); at = LOG.stat().st_size; h(f'click {x} {y}'); h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(at); s = g.read()
    if 'VEHICLE Stormdog' in s: return '#', None
    t = re.search(r'CLICKED \w+ SCENERY (\S+) at (\{[\d,]+\})', s); return 'o', t and t.groups()
p = live.start(save, 1)
try:
    h(f'click {icon} 568'); time.sleep(.4); h('keydown l'); h('keyup l'); print(h('gs selected'), h('gs camera'))
    for v in views:
        aim(*map(float, v.split(',')[:2]), int(v.split(',')[2])); px = Image.open(shot('miss-'+v.replace(',', '_'))).convert('RGB').load()
        body = [(x, y) for y in range(200, 440) for x in range(380, 650) if px[x, y] == (255, 0, 255)]
        X0, X1, Y0, Y1 = min(b[0] for b in body), max(b[0] for b in body), min(b[1] for b in body), max(b[1] for b in body); why = {}
        print(v, 'box', X0, Y0, X1, Y1, view()); tot = good = 0
        for y in range(Y0, Y1+1, max(2, (Y1-Y0)//9)):
            row = ''
            for x in range(X0, X1+1, max(3, (X1-X0)//13)):
                if px[x, y] != (255, 0, 255): row += '.'; continue
                c, w = hit(x, y); row += c; tot += 1; good += c == '#'
                if w: why.setdefault(w, []).append((x, y))
            print('  ', y, row, flush=True)
        print('  hit', good, 'of', tot, {k: len(q) for k, q in why.items()}, flush=True)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

"""body.py SAVE ICONX VIEW...: map which pixels of the drawn car take the click. # hit, o drawn but missed, + not drawn but hit."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
from PIL import Image
save, icon, *views = sys.argv[1:]
def veh(x, y):
    h('control BUTTON_GOTO_LOCATION click'); at = LOG.stat().st_size; h(f'click {x} {y}'); h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(at); return 'VEHICLE Stormdog' in g.read()
p = live.start(save, 1)
try:
    h(f'click {icon} 568'); time.sleep(.4); h('keydown l'); h('keyup l')
    for v in views:
        aim(*map(float, v.split(',')[:2]), int(v.split(',')[2])); px = Image.open(shot('body')).convert('RGB').load()
        body = [(x, y) for y in range(200, 440) for x in range(380, 650) if px[x, y] == (255, 0, 255)]
        X0, X1, Y0, Y1 = min(b[0] for b in body)-8, max(b[0] for b in body)+8, min(b[1] for b in body)-10, max(b[1] for b in body)+10
        sx, sy = max(4, (X1-X0)//14), max(3, (Y1-Y0)//12); tot = hit = extra = 0
        print(v, 'box', X0, Y0, X1, Y1, view())
        for y in range(Y0, Y1, sy):
            row = ''
            for x in range(X0, X1, sx):
                seen, got = px[x, y] == (255, 0, 255), veh(x, y); row += '#' if seen and got else 'o' if seen else '+' if got else '.'
                tot += seen; hit += seen and got; extra += got and not seen
            print('  ', row, flush=True)
        print('  body', hit, 'of', tot, 'extra', extra, 'step px', sx, sy, flush=True)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

"""orders.py SAVE ICONX: Go To clicks on street from turned and low angles. Shown tile, tile the game logged as clicked, its mission target, and the target Classic gives for that same tile."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup/street-kit')
import live
from live import *
from PIL import Image
save, icon = sys.argv[1:3]
def order(x, y):
    h('control BUTTON_GOTO_LOCATION click'); at = LOG.stat().st_size; h(f'click {x} {y}'); m = re.search(r'mission=(\S+)', h('gs selected'))[1]
    h('key F1'); h('key F1')
    with open(LOG, errors='replace') as g: g.seek(at); s = g.read()
    c = re.search(r'CLICKED \w+ SCENERY \S+ at \{(\d+),(\d+),(\d+)\}', s)
    return c and tuple(map(int, c.groups())), m
p = live.start(save, 1); done = []
try:
    h(f'click {icon} 568'); time.sleep(.4); h('keydown l'); h('keyup l')
    for place in ((45, 30, 6), (225, 30, 6), (135, 30, 6), (225, 15, 6), (0, 15, 6), (90, 9, 6)):
        aim(*place); px = Image.open(shot('orders')).convert('RGB').load(); n = same = 0
        for y in range(120, 480, 60):
            for x in range(100, 960, 140):
                r, g, b = px[x, y]
                # level street only: a click on a building orders a visit to it
                if not 15 <= b <= 22 or r > 99 or g > 99 or any(px[x+i, y+j][:2] != (r, g) for i in (-3, 3) for j in (-3, 3)): continue
                c, m = order(x, y)
                if c is None: continue
                n += 1; same += max(abs(c[0]-r-20), abs(c[1]-g-20)) <= 1; done.append((c, m))
        print('yaw %d pitch %.1f zoom %.1f' % view(), 'clicked the tile shown', same, 'of', n, flush=True)
    h('keydown t'); h('keyup t'); time.sleep(2); h('keydown g'); h('keyup g'); time.sleep(3); print(h('gs view3d')[:60]); h('gs centre_on_selected'); time.sleep(2)
    good = bad = skipped = 0; seen = {}
    for c, m in done:
        if (c, m) in seen: continue
        seen[c, m] = 1; got = None
        for dz in (.15, .3, .5, 0):
            x, y = screen(c[0]+.5, c[1]+.5, c[2]+dz)
            if not (5 < x < 1019 and 25 < y < 500): break
            got, k = order(int(x), int(y))
            if got == c: break
        if got != c: skipped += 1; continue
        good += k == m; bad += k != m
        if k != m: print('   differs', c, '3D', m, 'Classic', k)
    print('distinct orders repeated in Classic on the same tile: same', good, 'different', bad, 'tile not reachable there', skipped, flush=True)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

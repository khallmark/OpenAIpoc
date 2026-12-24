"""collapse.py: destroy building parts behind and inside the cutaway. The picture right away (parts hidden by cityDepth) against the city built again."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
from PIL import Image
import numpy as np
def pic(n): return np.asarray(Image.open(shot('collapse-'+n)).convert('RGB')).astype(int)[24:500]
p = start('corner.save', 2)
try:
    h('click 345 568'); time.sleep(.5); h('keydown l'); h('keyup l'); aim(45, 15, 6); A = pic('before')
    for n, (x, y) in {'behind': (200, 110), 'front': (120, 260)}.items():
        at = LOG.stat().st_size
        for k in ('left alt', 'left ctrl', 'left shift'): h('keydown '+k)
        for dx in (0, 25, 50): h(f'click {x+dx} {y}')
        for k in ('left alt', 'left ctrl', 'left shift'): h('keyup '+k)
        time.sleep(.6); B = pic(n+'-gone'); v = h('gs view3d'); time.sleep(20); C = pic(n+'-built'); h('key F1'); h('key F1')
        with open(LOG, errors='replace') as g: g.seek(at); s = g.read()
        print(n, re.findall(r'CLICKED \w+ SCENERY \S+ at .{0,20}', s)[:3], 'changed', ((np.abs(A-B).max(2) > 8).mean()*100).round(3), '% ; gone against rebuilt', ((np.abs(B-C).max(2) > 8).mean()*100).round(3), '%', v[:40], flush=True); A = C
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

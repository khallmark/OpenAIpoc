"""reuse.py: the city picture is reused while camera and light hold still. After a pan, a turn, a zoom and a pause it must match a fresh drawing of the same view."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
from PIL import Image, ImageChops
import numpy as np
def pic(n): return np.asarray(Image.open(shot('reuse-'+n)).convert('RGB')).astype(int)[24:500]
def diff(a, b): d = np.abs(a-b).max(2); return f'{(d>8).mean()*100:.3f}% of pixels differ, max {d.max()}'
p = start('corner.save', 2)
try:
    h('click 345 568'); time.sleep(.5)
    for light in ('plain', 'dynamic'):
        if light == 'plain': h('keydown l'); h('keyup l')
        else: h('keydown l'); h('keyup l')
        aim(225, 15, 6); A = pic(light+'-A'); va = view(), h('gs camera'); time.sleep(4); print(light, 'pause', diff(A, pic(light+'-pause')))
        hold('right', 1.5); wait_frame(); P = pic(light+'-panned'); print(light, 'panned from A', h('gs camera'), diff(A, P)); time.sleep(3); print(light, '  held', diff(P, pic(light+'-panheld')))
        h('gs centre_on_selected'); wait_frame(3); print(light, 'back from pan', (view(), h('gs camera')) == va, diff(A, pic(light+'-back')))
        hold('e', 1.2); wait_frame(); T = pic(light+'-turned'); vt = view(); print(light, 'turned', vt, diff(A, T)); time.sleep(3); print(light, '  held', diff(T, pic(light+'-turnheld')))
        for _ in range(3): h('scroll 511 320 1')
        wait_frame(3); print(light, 'zoomed', view(), diff(T, pic(light+'-zoomed')))
        for _ in range(3): h('scroll 511 320 -1')
        wait_frame(3); h('gs centre_on_selected'); wait_frame(2); print(light, 'zoomed back', view() == vt, diff(T, pic(light+'-unzoomed')), flush=True)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

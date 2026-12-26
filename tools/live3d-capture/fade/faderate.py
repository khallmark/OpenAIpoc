"""faderate.py: seconds per picture while a followed car drives behind the towers (software OpenGL). OA_WHICH=base for the build without the fade."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
p = live.start('f-tower.save', 1000)
try:
    h('click 345 568'); time.sleep(.4); aim(45, 20, 5); 
    for on in (0, 1):
        if on: h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(4)
        t = []
        for i in range(24):
            h('keydown e' if i % 2 else 'keydown q'); time.sleep(.02); a = time.time(); h('screenshot /tmp/rate.png'); t.append(time.time()-a); h('keyup e' if i % 2 else 'keyup q')
        t.sort(); print('follow' if on else 'free', 'median %.3f s, slowest %.3f s' % (t[12], t[-1]), h('gs view3d'), flush=True)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

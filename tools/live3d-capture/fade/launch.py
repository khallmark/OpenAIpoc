"""launch.py: order the Valkyrie (icon 313,568) out of Heavenly Towers and save it in the air at three moments."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
p = start('start.save', 30)
try:
    h('click 313 568'); time.sleep(.5)
    x, y = screen(96, 78, 4); h('control BUTTON_GOTO_LOCATION click'); h(f'click {x:.0f} {y:.0f}'); time.sleep(.5); print(h('gs selected'))
    key('g'); t0 = int(f(h('gs time'))['ticks'])
    for i, dt in enumerate((60, 400, 900)):
        h(f'gs fence {t0+dt}'); h('control BUTTON_SPEED3 click'); last = None
        for _ in range(100):
            time.sleep(.5); t = int(f(h('gs time'))['ticks'])
            if t >= t0+dt and t == last: break
            last = t
        h('control BUTTON_SPEED0 click'); h('gs centre_on_selected'); print(dt, t, h('gs camera'), h('gs selected')); h(f'save {REF}/launch-{i}.save')
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

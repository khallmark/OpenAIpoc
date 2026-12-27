"""simsame.py: drive the same 1200 ticks from ramp-down.save in Classic and in the 3D view at a low, turned, close camera; compare every update and the final save."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import os; os.environ.pop("OA_MODS", None)
from live import *
for name in ('classic', '3d'):
    p = start('ramp-down.save', 2)
    try:
        h('click 345 568'); time.sleep(.5); t0 = int(f(h('gs time'))['ticks'])
        if name == 'classic': h('keydown g'); h('keyup g'); time.sleep(2)
        else:
            aim(225, 15, 6)
        print(name, h('gs view3d')[:60]); h(f'gs trace {OUT}/sim-{name}.trace'); h(f'gs fence {t0+1200}'); h('control BUTTON_SPEED3 click'); last = None
        for _ in range(200):
            time.sleep(1); t = int(f(h('gs time'))['ticks'])
            if t >= t0+1200 and t == last: break
            last = t
        h(f'save {OUT}/sim-{name}.save'); h('gs trace off'); print(name, 'stopped at', t-t0, h('gs view3d')[:60], flush=True)
    finally:
        try: h('quit', False)
        except OSError: pass
        time.sleep(2); p.kill()
c = REPO/'tools/oa_city_compare.py'
for kind, ext in (('traces', 'trace'), ('saves', 'save')):
    r = subprocess.run(['python3', str(c), kind, str(OUT/f'sim-classic.{ext}'), str(OUT/f'sim-3d.{ext}')], capture_output=True, text=True); print(kind, 'exit', r.returncode, (r.stdout+r.stderr)[-500:])

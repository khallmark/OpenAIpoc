"""see.py SAVE NAME ICONX: the views that show the cutaway, for the selected vehicle at ICONX,568."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
save, name, icon = sys.argv[1:4]
p = start(save)
try:
    h(f'click {icon} 568'); time.sleep(.5); print(h('gs selected')); h('gs centre_on_selected'); print(h('gs camera'))
    def go(tag, z, keys):
        key('t'); h('gs centre_on_selected'); time.sleep(.5); zoom(z)
        for k in keys: hold(*k)
        h('gs centre_on_selected'); time.sleep(1.2); shot(f'{name}-{tag}'); print(tag, view(), flush=True)
    go('classic', 0, []); go('near', 6, []); go('turned', 6, [('q', 2)]); go('low', 6, [('f', 1.2)]); go('lowturned', 6, [('e', 2), ('f', 1.2)]); go('street', 9, [('f', 1.2)])
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

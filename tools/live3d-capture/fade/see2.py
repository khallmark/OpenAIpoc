"""see2.py SAVE NAME ICONX VIEW...: pictures at chosen angles; a view is yaw,pitch,zoomsteps."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
save, name, icon, *views = sys.argv[1:]
p = start(save, 1)
try:
    if icon != '-': h(f'click {icon} 568'); time.sleep(.5); print(h('gs selected'))
    names = []
    for v in views:
        y, t, z = v.split(','); aim(float(y), float(t), int(z)); names.append(str(shot(f'{name}-{v.replace(",","_")}'))); print(v, view(), h('gs camera'), flush=True)
    subprocess.run(['magick', 'montage', *names, '-tile', '2x', '-geometry', '760x+4+4', '-quality', '86', f'/tmp/{name}.jpg'])
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()

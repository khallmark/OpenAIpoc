"""hall.py NAME: drive the car past Warehouse Three (layout 63,56 to 64,58), follow it, and turn, for parts that stay solid."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
name=sys.argv[1]; d=OUT/f'hall-{name}'; d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
p=live.start(sys.argv[2] if len(sys.argv)>2 else 'corner.save',30)
try:
    h('click 345 568'); time.sleep(.4); h('keydown l'); h('keyup l'); aim(45,30,0); gx,gy=81.5,77.5
    for _ in range(25):
        x,y=screen(gx,gy,2.1); k='down' if y>400 else 'up' if y<100 else 'left' if x<60 else 'right' if x>960 else ''
        if not k: break
        hold(k,.3)
    h('control BUTTON_GOTO_LOCATION click'); h(f'click {int(x)} {int(y)}'); print(h('gs selected'),flush=True)
    h('control BUTTON_SPEED4 click')
    for i in range(400):
        time.sleep(.5)
        if 'mission=none' in h('gs selected'): break
    h('control BUTTON_SPEED0 click'); print(i,h('gs selected')); h('keydown l'); h('keyup l')
    first=True
    for yaw,pitch,z in ((45,30,5),(0,30,5),(45,15,5),(-45,30,5),(0,12,6)):
        if not first: h('control BUTTON_FOLLOW_VEHICLE toggle')
        aim(yaw,pitch,z); h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(6); first=False
        h(f'screenshot {d}/{yaw}-{pitch}.png'); print(yaw,pitch,h('gs view3d'),h('gs camera'),flush=True)
finally:
    try: h('quit',False)
    except OSError: pass
    time.sleep(1); p.kill()

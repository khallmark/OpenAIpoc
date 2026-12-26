"""spot.py NAME SAVE...: follow the car in each save and take pictures at a normal and a low angle, for parts that stay solid."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
name=sys.argv[1]; d=OUT/f'spot-{name}'; d.mkdir(exist_ok=True)
for save in sys.argv[2:]:
    p=live.start(save,30)
    try:
        h('click 345 568'); time.sleep(.4); h('keydown l'); h('keyup l')
        for n,(yaw,pitch,z) in enumerate(((45,30,6),(45,15,6))):
            if n: h('control BUTTON_FOLLOW_VEHICLE toggle')
            aim(yaw,pitch,z); h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(8)
            h(f'screenshot {d}/{save[:-5]}-{pitch}.png'); print(save,pitch,h('gs view3d'),flush=True)
    finally:
        try: h('quit',False)
        except OSError: pass
        time.sleep(1); p.kill()

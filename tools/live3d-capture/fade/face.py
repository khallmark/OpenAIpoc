"""face.py NAME [SAVE] [yaw:pitch:zoom,...]: follow the car at the city wall gate and take one picture per view, with and without Follow Vehicle's fade."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
import live
from live import *
def fine(yaw,pitch):
    """Set the exact angle. Needs the private game of hook.sh (OA_EXE)."""
    h(f'gs view3d {yaw} {pitch}'); wait_frame(3); h('gs centre_on_selected'); wait_frame(3)
name=sys.argv[1]; save=sys.argv[2] if len(sys.argv)>2 else 'f-gate.save'; views=(sys.argv[3] if len(sys.argv)>3 else '105:12:6').split(',')
d=OUT/f'face-{name}'; d.mkdir(exist_ok=True); p=live.start(save,30)
try:
    h('click 345 568'); time.sleep(.4); 
    if not os.environ.get('LIT'): h('keydown l'); h('keyup l')
    for _ in range(int(os.environ.get('WEATHER',0))): h('keydown k'); h('keyup k'); time.sleep(.3)
    for n,v in enumerate(views):
        yaw,pitch,z=map(int,v.split(':'))
        off='NOFOLLOW' in os.environ
        if n and not off: h('control BUTTON_FOLLOW_VEHICLE toggle')
        aim(45,30,z); fine(yaw,pitch); off or h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(8)
        h(f'screenshot {d}/{yaw}-{pitch}-{z}.png'); print(v,h('gs view3d'),h('gs camera'),flush=True)
finally:
    try: h('quit',False)
    except OSError: pass
    time.sleep(1); p.kill()

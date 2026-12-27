"""ramp.py X Y Z [until]: from the arrival save, order the Stormdog there in Classic and list where it climbs."""
import subprocess, sys, time, re, os
from pathlib import Path
sys.path.insert(0,'/home/user/workspace/repo/tools'); from oa_harness import send
R=Path.home()/'private/ref'; O=Path.home()/'private/runs'
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
save=O/'classic-a-6238800.save'

subprocess.run(['amp','orb','service','stop','oa-game'],capture_output=True)
subprocess.run(['amp','orb','service','start','oa-game','--command',f'env OA_DISPLAY=:87 OA_FPS=5 /home/user/workspace/repo/.amp/in/orb-backup/game.sh {save}'],capture_output=True)
for _ in range(90):
    time.sleep(.5)
    try:
        if 'stage=CityView' in send('127.0.0.1',17321,'status',9): break
    except OSError: pass
h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click'); h('keydown G'); h('keyup G'); time.sleep(.5)
h('click 345 568'); time.sleep(.4); print(h('gs selected'))
h('control BUTTON_GOTO_LOCATION click')
f=dict(p.split('=',1) for p in h('gs screen '+' '.join(sys.argv[1:4])).split() if '=' in p); print(f)
h(f"click {round(float(f['x']))} {round(float(f['y']))}"); time.sleep(.5); print(h('gs selected'))
t0=6238800; until=t0+int(sys.argv[4]) if len(sys.argv)>4 else t0+16000
h(f'gs trace {O}/ramp.trace'); h(f'gs fence {until}'); h('control BUTTON_SPEED4 click')
last=None; end=time.time()+110
while time.time()<end:
    time.sleep(.5); t=int(re.search(r'ticks=(\d+)',h('gs time'))[1])
    if t==last and t>=until: break
    last=t
h('gs trace off'); n=0
for l in open(O/'ramp.trace'):
    m=re.search(r' VEHICLE_1=([\d.]+),([\d.]+),([\d.]+);',l); x,y,z=map(float,m.groups())
    if n%150==0 or (abs(z-round(z))>.02 and n%8==0): print(l[5:12],round(x,2),round(y,2),round(z,2))
    n+=1

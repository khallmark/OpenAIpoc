"""cutviews.py TAG old|new : same places along the reload drive, street view. Saves PNGs."""
import subprocess,sys,time,os
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
from oa_harness import send
tag,which=sys.argv[1:3]; S=Path.home()/'private/runs'
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
f=lambda r: dict(x.split('=',1) for x in r.split() if '=' in x)
game=R/'.amp/in/orb-backup/game.sh'
if which=='old':
    t=game.read_text().replace('exec ./build/bin/OpenApoc','exec /tmp/OpenApoc-old').replace('$REF/data/mods','/tmp/oldmods')
    game=R/'.amp/in/orb-backup/game-old.sh'; game.write_text(t); game.chmod(0o755)
subprocess.run('amp orb service stop oa-game; sleep 1; amp orb service start oa-game --command "env OA_FPS=20 %s %s"'%(game,S/'demo-6223218.save'),shell=True,capture_output=True)
for _ in range(120):
    time.sleep(.5)
    try:
        if 'stage=CityView' in send('127.0.0.1',17321,'status',9): break
    except OSError: pass
h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click')
while 'active=1' not in h('gs view3d'): time.sleep(.3)
h('gs centre_on_selected'); h('control BUTTON_FOLLOW_VEHICLE toggle'); h('move 511 320')
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.3)
def aim(key,target,up,down):
    for _ in range(60):
        v=float(f(h('gs view3d'))[key]); d=target-v
        if key=='yaw': d=(d+180)%360-180
        if abs(d)<4: return
        hold(up if d>0 else down,min(.5,abs(d)/120))
keys=[]
v0=float(f(h('gs view3d'))['yaw']); hold('q',.2); q=(float(f(h('gs view3d'))['yaw'])-v0+180)%360-180
p0=float(f(h('gs view3d'))['pitch']); hold('f',.15); d=float(f(h('gs view3d'))['pitch'])-p0
Y=('q','e') if q>0 else ('e','q'); P=('f','r') if d>0 else ('r','f')
for n,(tick,yaw,pitch,zoom) in enumerate([(6223800,0,12,6),(6229000,20,20,1.6),(6231500,20,20,1.6),(6231500,110,14,2.5),(6234000,20,20,1.6),(6234000,200,16,2.5),(6236500,20,20,1.6),(6238500,290,25,1.6)]):
    if int(f(h('gs time'))['ticks'])<tick:
        h(f'gs fence {tick}'); h('control BUTTON_SPEED4 click')
        while int(f(h('gs time'))['ticks'])<tick: time.sleep(.3)
    h('control BUTTON_SPEED0 click')
    if which=='new' and not (S/f'cut-{tick}.save').exists(): h(f'save {S}/cut-{tick}.save')
    for _ in range(30):
        z=float(f(h('gs view3d'))['zoom'])
        if abs(z/zoom-1)<.15: break
        h(f'scroll 511 320 {1 if z<zoom else -1}'); time.sleep(.3)
    aim('yaw',yaw,*Y); aim('pitch',pitch,*P); time.sleep(1)
    h(f'screenshot {S}/{tag}-{n}.png'); print(n,h('gs time')[:18],h('gs view3d')[:60],flush=True)
print('VIEWSDONE',flush=True)

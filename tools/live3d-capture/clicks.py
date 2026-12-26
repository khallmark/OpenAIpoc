"""Clicks on the current build. 1: classic angle, 3D against Classic. 2: street view, the ordered tile projected back."""
import subprocess,sys,time,re,math
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
from oa_harness import send
S=Path.home()/'private/runs'; h=lambda s: send('127.0.0.1',17321,s,60); f=lambda r: dict(x.split('=',1) for x in r.split() if '=' in x)
def start(save):
    subprocess.run('amp orb service stop oa-game; sleep 1; amp orb service start oa-game --command "env OA_FPS=8 %s %s"'%(R/'.amp/in/orb-backup/game.sh',save),shell=True,capture_output=True)
    for _ in range(120):
        time.sleep(.5)
        try:
            if 'stage=CityView' in h('status'): break
        except OSError: pass
    h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click')
    while 'active=1' not in h('gs view3d'): time.sleep(.3)
    h('gs centre_on_selected'); time.sleep(1)
def key(k): h('keydown '+k); h('keyup '+k); time.sleep(.6)
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.4)
def order(p):
    h('control BUTTON_GOTO_LOCATION click'); h('click %d %d'%p); time.sleep(.35)
    m=re.search(r'\{(\d+),(\d+),(\d+)\}',h('gs selected')); return tuple(map(int,m.groups())) if m else None
pts=[(x,y) for x in range(120,960,105) for y in range(90,480,65) if abs(x-511)>40 or abs(y-320)>40]
start(S/'cut-6231500.save'); key('t')
three=[order(p) for p in pts]; key('g'); time.sleep(.5); v=h('gs view3d'); assert 'active=0' in v,v
classic=[order(p) for p in pts]; key('g'); time.sleep(1)
same=sum(a==b for a,b in zip(three,classic)); print('classic angle: same order in 3D and Classic',same,'of',len(pts)); print([(p,a,b) for p,a,b in zip(pts,three,classic) if a!=b],flush=True)
for tick,keys in ((6231500,[('q',.8),('f',.6)]),(6234000,[('q',2),('f',.6)]),(6229000,[('e',1.2),('f',.9)])):
    start(S/f'cut-{tick}.save')
    for _ in range(3): h('scroll 511 320 1'); time.sleep(.4)
    for k in keys: hold(*k)
    h('gs centre_on_selected'); time.sleep(1); print(tick,h('gs view3d')[:60]); h(f'screenshot {S}/clicks-{tick}.png'); out=[]
    for p in pts:
        t=order(p)
        if not t: out.append((p,None,None)); continue
        s=f(h('gs screen %s %s %s'%(t[0]+.5,t[1]+.5,t[2]))); u=f(h('gs screen %s %s %s'%(t[0]+1.5,t[1]+.5,t[2]))); w=f(h('gs screen %s %s %s'%(t[0]+.5,t[1]+1.5,t[2])))
        x,y=float(s['x']),float(s['y']); a=(float(u['x'])-x,float(u['y'])-y); b=(float(w['x'])-x,float(w['y'])-y); d=(p[0]-x,p[1]-y)
        k=a[0]*b[1]-a[1]*b[0]; i=(d[0]*b[1]-d[1]*b[0])/k; j=(a[0]*d[1]-a[1]*d[0])/k
        out.append((p,t,round(max(abs(i),abs(j)),2)))
    got=[o for o in out if o[1]]; near=[o for o in got if o[2]<=1.05]
    print('  ordered',len(got),'of',len(out),'; within a tile of the pointer',len(near)); print('  others',[o for o in got if o[2]>1.05],flush=True)
print('CLICKSDONE')

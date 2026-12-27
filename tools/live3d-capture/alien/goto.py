"""goto.py X Y Z YAW PITCH ZOOM OUT.png: point the paused 3D view at a tile and save a picture."""
import sys,time
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
x,y,z,yaw,pitch,zoom=map(float,sys.argv[1:7]); out=sys.argv[7]
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
f=lambda r: dict(w.split('=',1) for w in r.split() if '=' in w)
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.25)
def at(): r=f(h(f'gs screen {x} {y} {z}')); return float(r['x']),float(r['y'])
def view(k): return float(f(h('gs view3d'))[k])
CX,CY=511,250
def centre(tol):
    for _ in range(80):
        u,v=at(); dx,dy=u-CX,v-CY
        if abs(dx)<tol and abs(dy)<tol: return
        for d,pos,neg,i in ((dx,'right','left',0),(dy,'down','up',1)):
            if abs(d)>=tol:
                b=at()[i]; t=min(1.5,max(.05,abs(d)/rate[i])); hold(pos if d>0 else neg,t)
                g=abs(at()[i]-b)/t
                if g>1: rate[i]=g
rate=[600,600]
h('move 511 250')
centre(120)
def turn(key,target,up,down):
    for _ in range(40):
        d=target-view(key)
        if key=='yaw': d=(d+180)%360-180
        if abs(d)<3: return
        b=view(key); hold(up if d>0 else down,min(.6,max(.04,abs(d)/120)))
v=view('yaw'); hold('q',.15); q=(view('yaw')-v+180)%360-180
p=view('pitch'); hold('f',.12); d=view('pitch')-p
turn('yaw',yaw,*(('q','e') if q>0 else ('e','q'))); turn('pitch',pitch,*(('f','r') if d>0 else ('r','f')))
centre(120)
for _ in range(30):
    c=view('zoom')
    if abs(c/zoom-1)<.15: break
    h(f'scroll 511 250 {1 if c<zoom else -1}'); time.sleep(.3)
centre(40); time.sleep(1); h('screenshot '+out); print(h('gs view3d'),at())

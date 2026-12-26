"""shoot.py OUT_PREFIX NAME:X,Y,Z,YAW,PITCH,ZOOM ...: pictures of game tiles from the paused native 3D view.

Aims with the wheel, because one slow frame of the software renderer pans too far to settle."""
import random,sys,time
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return dict(w.split('=',1) for w in r.split() if '=' in w)
view=lambda k: float(h('gs view3d')[k])
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.3)
def shot(prefix,name,x,y,z,yaw,pitch,zoom):
    at=lambda: tuple(float(h(f'gs screen {x} {y} {z}')[k]) for k in 'xy')
    for _ in range(40):
        if view('zoom')<=.8: break
        h('scroll 511 250 -1'); time.sleep(.15)
    for name_,keys,target in (('yaw','qe',yaw),('pitch','rf',pitch)):
        sign=None
        for n in range(60): # a slow frame turns 9 degrees, so accept a near miss after a few tries
            now=view(name_); d=target-now
            if name_=='yaw': d=(d+180)%360-180
            if abs(d)<(4 if n<12 else 10): break
            key=keys[0] if sign is None else keys[0] if d*sign>0 else keys[1]
            hold(key,min(.6,abs(d)/150) if abs(d)>20 else random.uniform(.01,.12))
            if sign is None:
                moved=view(name_)-now
                if name_=='yaw': moved=(moved+180)%360-180
                sign=1 if moved>0 else -1
                if not moved: sign=None; keys=keys[::-1]
    for _ in range(60): # one slow frame pans about 120 pixels, so only bring the point well into view
        u,v=at(); dx,dy=u-511,v-250
        if abs(dx)<330 and abs(dy)<130: break
        for d,most,a,b in ((dx,330,'right','left'),(dy,130,'down','up')):
            if abs(d)>=most: hold(a if d>0 else b,min(1,max(.03,abs(d)/900)))
    # The wheel keeps what is under the pointer in place. From this pointer the zoom ends with the point in the middle.
    time.sleep(.6); u,v=at(); grow=zoom/view('zoom')
    if grow>1.05:
        px,py=round(u+(u-511)/(grow-1)),round(v+(v-250)/(grow-1))
        for _ in range(60):
            if view('zoom')>=zoom*.95: break
            h(f'scroll {px} {py} 1'); time.sleep(.25)
    time.sleep(1.2); s=h('gs view3d'); h(f'screenshot {prefix}{name}.png')
    print(name,'active='+s['active'],'yaw',s['yaw'][:6],'pitch',s['pitch'][:5],'zoom',s['zoom'][:5],'target at',[round(a) for a in at()],flush=True)
    if s['active']!='1' and 'classic' not in prefix: raise SystemExit('NOT LIVE 3D')
for a in sys.argv[2:]:
    name,rest=a.split(':'); t=time.time(); shot(sys.argv[1],name,*map(float,rest.split(','))); print(f'  {time.time()-t:.0f} s',flush=True)

"""Demolish the building under a point on the desktop game and log the 3D view through it.
collapse.py NAME X Y [SECONDS]  Records ~/private/runs/NAME.mp4 and stills."""
import os,subprocess,sys,time
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
from oa_harness import send
name,x,y=sys.argv[1:4]; secs=float(sys.argv[4]) if len(sys.argv)>4 else 14
O=Path.home()/'private/runs'
h=lambda s: send('127.0.0.1',17321,s,60)
win=subprocess.run('xdotool search --onlyvisible --name OpenApoc | tail -1',shell=True,capture_output=True,text=True,env=dict(os.environ,DISPLAY=':0')).stdout.strip()
print(h('gs view3d')); h(f'screenshot {O}/{name}-before.png')
rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','12','-window_id',win,'-i',':0','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',str(O/f'{name}.mp4')],stdin=subprocess.PIPE)
time.sleep(1)
h(f'gs trace {O}/{name}.trace'); T=int(h('gs time').split('ticks=')[1].split()[0]); h(f'gs fence {T+720}')
for k in ('Left Ctrl','Left Alt','Left Shift'): print(k,h('keydown '+k))
print(h(f'click {x} {y} right'))
for k in ('Left Ctrl','Left Alt','Left Shift'): h('keyup '+k)
h('control BUTTON_SPEED1 click')
t0=time.time(); shots=0; last=None; worst=0; off=0; prev=t0
while time.time()-t0<secs*4 and int(h('gs time').split('ticks=')[1].split()[0])<T+720:
    v=h('gs view3d'); now=time.time(); worst=max(worst,now-prev); prev=now
    f=dict(p.split('=',1) for p in v.split() if '=' in p); key=(f.get('active'),f.get('falling'))
    if key!=last: print(round(now-t0,2),'active',key[0],'falling',key[1],flush=True); last=key
    off+=f.get('active')!='1'
    if int(f.get('falling','0'))>0 and shots<3: shots+=1; h(f'screenshot {O}/{name}-fall{shots}.png'); time.sleep(.4)
    time.sleep(.05)
h('gs trace off'); print(h('gs time')); h(f'save {O}/{name}.save'); time.sleep(1); h(f'screenshot {O}/{name}-after.png'); print(h('gs view3d'),'polls without 3D',off,'longest gap',round(worst,2))
rec.communicate(b'q')

"""The 3D road demo on the orb desktop. Private scratch driver.
demo.py drive|reload|classic   (traces and saves go to ~/private/runs/demo-*)"""
import os, re, subprocess, sys, time, threading
from pathlib import Path
REPO=Path('/home/user/workspace/repo'); sys.path.insert(0,str(REPO/'tools'))
from oa_harness import send
REF=Path.home()/'private/ref'; OUT=Path.home()/'private/runs'; mode=sys.argv[1]
MID,END=6223218,6238800
if mode=='clip': END=6225066
save={'clip':OUT/f'demo-{MID}.save','drive':REF/'start.save','reload':OUT/f'demo-{MID}.save'}[mode]
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
f=lambda r: dict(x.split('=',1) for x in r.split() if '=' in x)
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k)
def key(k): hold(k,0)
def show(t): print(t,h('gs view3d')[3:],h('gs time')[3:],h('gs selected')[3:],flush=True)
def zoom(n,step=.25):
    for _ in range(abs(n)): h(f'scroll 511 320 {1 if n>0 else -1}'); time.sleep(step)
def shot(n): h(f'screenshot {OUT}/{mode}-{n}.png')
subprocess.run(['amp','orb','service','stop','oa-game'],capture_output=True); time.sleep(1)
subprocess.run(['amp','orb','service','start','oa-game','--command',f'{REPO}/.amp/in/orb-backup/game.sh {save}'],capture_output=True)
for _ in range(120):
    time.sleep(.5)
    try:
        if 'stage=CityView' in send('127.0.0.1',17321,'status',9): break
    except OSError: pass
h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click')
t0=time.time()
while 'active=1' not in h('gs view3d'): time.sleep(.3)
print('3D after',round(time.time()-t0,1),'s')
rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','12','-window_id',subprocess.run('xdotool search --onlyvisible --name OpenApoc | tail -1',shell=True,capture_output=True,text=True,env=dict(os.environ,DISPLAY=':0')).stdout.strip(),'-i',':0',
  '-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',str(OUT/f'{mode}.mkv')],stdin=subprocess.PIPE)
def wait(tick,each=lambda t:None):
    last=None
    while True:
        time.sleep(.25); t=int(f(h('gs time'))['ticks']); each(t)
        if t>=tick and t==last: return t
        last=t
try:
    time.sleep(1.5)
    if mode=='drive':
        h('click 345 568'); time.sleep(1); shot('0-selected')
        h('control BUTTON_GOTO_LOCATION click'); p=f(h('gs screen 82.5 91.5 2.25')); x,y=(round(float(p[k])) for k in 'xy')
        print('target on screen',x,y); h(f'move {x} {y}'); time.sleep(1); h(f'click {x} {y}'); time.sleep(1)
        show('ordered'); shot('1-ordered')
    else: show('loaded'); shot('0-loaded')
    h(f'gs trace {OUT}/demo-{mode}.trace')
    h('gs centre_on_selected'); h('control BUTTON_FOLLOW_VEHICLE toggle'); zoom(3); time.sleep(.5)
    if mode=='drive':
        h(f'gs fence {MID}'); h('control BUTTON_SPEED4 click'); time.sleep(2); hold('q',.6); time.sleep(1); zoom(3)
        wait(MID); show('fence'); shot('2-mid'); h(f'save {OUT}/demo-{MID}.save'); time.sleep(1.5)
    else:
        h(f'gs fence {END}'); h('control BUTTON_SPEED4 click'); time.sleep(3); h('move 511 320'); hold('q',.7); hold('f',.35); zoom(6); time.sleep(2)
        h('control BUTTON_SPEED0 click'); time.sleep(.6); show('paused at street level'); shot('1-street'); hold('e',.5); time.sleep(1); shot('2-street-turned')
        h('control BUTTON_SPEED4 click'); mode=='reload' and (time.sleep(8),zoom(-6))
        wait(END); show('arrived'); shot('3-arrived'); h(f'save {OUT}/demo-{END}.save'); time.sleep(1.5)
    h('gs trace off')
finally:
    rec.communicate(b'q'); 

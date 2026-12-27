"""Order an aircraft on the desktop while the Stormdog is mid-route, then compare Classic with 3D.
flight.py order | run 3d|classic    Files go to ~/private/runs/flight-*"""
import os,subprocess,sys,time
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
from oa_harness import send
O=Path.home()/'private/runs'; h=lambda s: send('127.0.0.1',17321,s,60)
f=lambda r: dict(x.split('=',1) for x in r.split() if '=' in x)
mode=sys.argv[2] if sys.argv[1]=='run' else '3d'
START=O/'flight-start.save'; LEN=900
env=dict(os.environ,OA_FPS='20')
if mode=='classic': env['OA_MODS']='base'
subprocess.run(['amp','orb','service','stop','oa-game'],capture_output=True); time.sleep(1)
save=O/'demo-6223218.save' if sys.argv[1]=='order' else START
subprocess.run(['amp','orb','service','start','oa-game','--command',f"env OA_FPS=20 {'OA_MODS=base' if mode=='classic' else ''} {R}/.amp/in/orb-backup/game.sh {save}"],capture_output=True)
for _ in range(120):
    time.sleep(.5)
    try:
        if 'stage=CityView' in h('status'): break
    except OSError: pass
h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click')
if mode=='3d':
    while 'active=1' not in h('gs view3d'): time.sleep(.3)
if sys.argv[1]=='order':
    for x in (310,):
        h(f'click {x} 568'); time.sleep(.4); p=f(h('gs screen 96 78 4'))
        h('control BUTTON_GOTO_LOCATION click'); h('click %d %d'%(float(p['x']),float(p['y']))); time.sleep(.5); print(h('gs selected'))
    h(f'screenshot {O}/flight-order.png'); print(h(f'save {START}')); time.sleep(1.5); sys.exit()
h('click 310 568'); time.sleep(.4); print(mode,h('gs selected'),h('gs time'),h('gs view3d'))
T=int(f(h('gs time'))['ticks']); h(f'gs trace {O}/flight-{mode}.trace'); h(f'gs fence {T+LEN}')
h('gs centre_on_selected'); h('control BUTTON_FOLLOW_VEHICLE toggle')
for _ in range(3 if mode=='3d' else 0): h('scroll 511 260 1'); time.sleep(.25)
win=subprocess.run('xdotool search --onlyvisible --name OpenApoc | tail -1',shell=True,capture_output=True,text=True,env=dict(os.environ,DISPLAY=':0')).stdout.strip()
rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','15','-window_id',win,'-i',':0','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',str(O/f'flight-{mode}.mp4')],stdin=subprocess.PIPE)
time.sleep(1); h('control BUTTON_SPEED1 click'); t0=time.time(); n=0; t=T
while t<T+LEN and time.time()-t0<300:
    time.sleep(.5); t=int(f(h('gs time'))['ticks'])
    if t>=T+(n+1)*LEN//5: n+=1; h(f'screenshot {O}/flight-{mode}-{n}.png'); print(t,h('gs view3d')[3:],flush=True)
time.sleep(1); print(h('gs time'),h('gs selected')); h('gs trace off'); h(f'save {O}/flight-{mode}-end.save'); time.sleep(1.5); rec.communicate(b'q')

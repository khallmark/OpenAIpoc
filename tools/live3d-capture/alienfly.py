"""alienfly.py NAME X Y Z SECONDS TICKS: order the first craft to a tile by a click, trace it, film it, save at a fence."""
import sys,time,subprocess
sys.path.insert(0,'/home/user/workspace/repo/tools'); from oa_harness import send
R='/home/user/private/runs/alien/'; name,X,Y,Z,secs,ticks=sys.argv[1:]
def h(s):
    r=send('127.0.0.1',17321,s,60)
    if not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
f=lambda r: dict(w.split('=',1) for w in r.split() if '=' in w)
h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click'); time.sleep(.3); h('click 310 568'); time.sleep(.3)
h('gs centre_on_selected'); time.sleep(.5)
print(h('gs view3d'),h('gs time'),h('gs selected'))
p=f(h(f'gs screen {X} {Y} {Z}')); x,y=round(float(p['x'])),round(float(p['y'])); print('click at',x,y)
if not(0<x<1024 and 0<y<505): raise SystemExit('target off screen')
h('control BUTTON_GOTO_LOCATION click'); h(f'move {x} {y}'); time.sleep(.4); h(f'click {x} {y}'); time.sleep(.6)
print('ordered',h('gs selected')); h(f'screenshot {R}{name}-ordered.png')
end=int(f(h('gs time'))['ticks'])+int(ticks); h(f'gs trace {R}{name}.trace'); h(f'gs fence {end}')
h('move 511 250')
rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-draw_mouse','0','-framerate','20','-video_size','1024x640','-i',':87.0+0,0','-t',secs,'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',R+name+'.mp4'])
time.sleep(.7); h('control BUTTON_SPEED2 click'); last=-1
while True:
    time.sleep(.5); t=int(f(h('gs time'))['ticks'])
    if t>=end and t==last: break
    last=t
print('end',h('gs time'),h('gs selected')); h(f'screenshot {R}{name}-end.png'); h(f'save {R}{name}.save'); time.sleep(2); h('gs trace off'); rec.wait()

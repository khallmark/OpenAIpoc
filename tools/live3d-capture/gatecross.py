"""gatecross.py ICON NAME X Y Z SPEED SECONDS YAW PITCH ZOOM: order a craft through a gate by
clicking the gate, point the camera at it and film on :87 until SECONDS have passed."""
import sys,time,subprocess
sys.path.insert(0,'/home/user/workspace/repo/tools'); from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60); R='/home/user/private/runs/'
f=lambda r: dict(w.split('=',1) for w in r.split() if '=' in w)
icon,name,X,Y,Z,speed,secs,*view=sys.argv[1:]
goto=lambda out: print(subprocess.run(['python3','.amp/in/orb-backup/goto.py',X,Y,Z,*view,R+out],capture_output=True,text=True).stdout.strip())
def craft(): return ' '.join(w for w in next(p for p in h('gs interceptors').split('|') if 'Valkyrie' in p).replace(',',' ').split() if w.split('=')[0] in('city','transit','portal','at'))
if icon!='-':
    h('control BUTTON_TAB_2 click'); time.sleep(.3); h(f'click {icon} 568'); time.sleep(.5)
    goto(name+'-order.png')
    p=f(h(f'gs screen {X} {Y} {Z}')); x,y=float(p['x']),float(p['y'])
    h('control BUTTON_GOTO_LOCATION click'); h('click %d %d'%(x,y)); time.sleep(.5); print('gate clicked at',x,y,h('gs selected'),craft())
goto(name+'-start.png'); h('move 511 250')
rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-draw_mouse','0','-framerate','20','-video_size','1024x504','-i',':87.0+0,0','-t',secs,'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',R+name+'.mp4'])
time.sleep(1); h(f'control BUTTON_SPEED{speed} click'); t=time.time(); last=''
while rec.poll() is None:
    try: s=craft()+' '+h('gs view3d').split()[1]
    except Exception as e: s=repr(e)
    if s!=last: print(round(time.time()-t,1),s,flush=True); last=s
    time.sleep(.2)
h('control BUTTON_SPEED0 click')

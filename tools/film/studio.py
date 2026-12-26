# The film studio: starts the film copy of the game in the background and shoots scripted cameras.
import subprocess,os,time,math,json,sys
F='/Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/gamepr'; FF='/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0'
REEL=F+'/.amp/in/reel'
QUIET=['--Notifications.City.UfoSpotted=0','--Notifications.City.VehicleLightDamage=0','--Notifications.City.VehicleModerateDamage=0','--Notifications.City.VehicleHeavyDamage=0','--Notifications.City.VehicleDestroyed=0','--Notifications.City.VehicleEscaping=0','--Notifications.City.VehicleNoAmmo=0','--Notifications.City.VehicleLowFuel=0','--Notifications.City.AgentDiedCity=0','--Notifications.City.AgentArrived=0','--Notifications.City.CargoArrived=0','--Notifications.City.TransferArrived=0','--Notifications.City.RecoveryArrived=0','--Notifications.City.VehicleRepaired=0','--Notifications.City.VehicleRearmed=0','--Notifications.City.NotEnoughAmmo=0','--Notifications.City.VehicleRefuelled=0','--Notifications.City.NotEnoughFuel=0','--Notifications.City.UnauthorizedVehicle=0','--Notifications.City.BaseDestroyed=0','--Notifications.Battle.HostileSpotted=0','--Notifications.Battle.HostileDied=0','--Notifications.Battle.UnknownDied=0','--Notifications.Battle.AgentDiedBattle=0','--Notifications.Battle.AgentBrainsucked=0','--Notifications.Battle.AgentCriticallyWounded=0','--Notifications.Battle.AgentBadlyInjured=0','--Notifications.Battle.AgentInjured=0','--Notifications.Battle.AgentUnderFire=0','--Notifications.Battle.AgentUnconscious=0','--Notifications.Battle.AgentLeftCombat=0','--Notifications.Battle.AgentFrozen=0','--Notifications.Battle.AgentBerserk=0','--Notifications.Battle.AgentPanicked=0','--Notifications.Battle.AgentPanicOver=0','--Notifications.Battle.AgentPsiAttacked=0','--Notifications.Battle.AgentPsiControlled=0','--Notifications.Battle.AgentPsiOver=0']
class Game:
    def __init__(s,start='easy',port=17850,w=1280,h=720,extra=()):
        s.port=port; s.prof=f'{F}/../profile-{port}'; os.makedirs(s.prof+'/saves',exist_ok=True); s.file=f'{REEL}/shot-{port}.txt'
        if os.path.exists(s.file): os.remove(s.file)
        for q in subprocess.run(['pgrep','-f',f'gamepr/build.*Harness.Port={port}'],capture_output=True,text=True).stdout.split(): os.kill(int(q),9); time.sleep(.3)
        s.log=f'{REEL}/game-{port}.log'
        env=dict(os.environ,SDL_MAC_BACKGROUND_APP='1',OA_FILM=s.file,OA_SOUNDS=REEL+'/snd'); os.makedirs(REEL+'/snd',exist_ok=True)
        a=[F+'/build/bin/OpenApoc.app/Contents/MacOS/OpenApoc','--Config.Read=0','--Config.Save=0',f'--Framework.Data={F}/data',f'--Framework.CD={F}/data/cd.iso',f'--Game.ModPath={F}/build/mods',f'--Game.Save.Directory={s.prof}/saves','--Game.SkipIntro=1','--Framework.Audio.GlobalGain=0','--Framework.Harness.Enable=1',f'--Framework.Harness.Port={port}','--Framework.Harness.WarpCursor=0',f'--Framework.Screen.Width={w}',f'--Framework.Screen.Height={h}','--Framework.Screen.Mode=windowed','--Game.Mods=base:live3d','--Game.TileRenderer=live3d','--Options.Misc.AutoScroll=0','--Logger.dialogLevel=0','--Logger.FileLevel=0',*QUIET,*extra]
        level={'novice':1,'easy':2,'medium':3,'hard':4,'superhuman':5}.get(start)
        if not level and start!='menu': a.append('--Game.Load='+start)
        s.p=subprocess.Popen(a,cwd=s.prof,env=env,stdout=open(s.log,'w'),stderr=subprocess.STDOUT)
        for _ in range(80):
            time.sleep(.5)
            if s.h('status'): break
        time.sleep(2)
        if level: s.h('control','BUTTON_NEWGAME','click'); time.sleep(1.5); s.h('control',f'BUTTON_DIFFICULTY{level}','click'); time.sleep(5)
        if start!='menu': s.h('control','BUTTON_SPEED0','click')
    def h(s,*a):
        r=subprocess.run(['python3',F+'/tools/oa_harness.py','--port',str(s.port),*map(str,a)],capture_output=True,text=True); return '' if r.returncode else r.stdout
    def shoot(s,name,keys,sec,events=(),preview=0,rate=144,follow=None,swing=0,subject=None,warm=0,fps=60,passes=None,size=(3840,2160),ease='s',wait=240,classic=0,ui=0,fly=0,aim=None):
        """keys: (x,y,z,yaw,pitch,scale,hour) spread evenly, or [(t,(...))]. preview=n makes a strip of n stills."""
        n=round(sec*fps); K=[k if isinstance(k[1],(tuple,list)) else (i/max(1,len(keys)-1),k) for i,k in enumerate(keys)]
        W,H=(1280,720) if preview else size; sc=W/3840; every=max(1,n//preview) if preview else 1
        out=f'{REEL}/{"p-" if preview else ""}{name}'; out+='.jpg' if preview else '.mov'
        if os.path.exists(out): os.remove(out)
        enc=f'-vf scale=768:-1,tile={min(preview,4)}x{math.ceil(preview/4)} -frames:v 1 -q:v 3 -update 1' if preview else '-c:v hevc_videotoolbox -profile:v main10 -pix_fmt p010le -b:v 140M -maxrate 200M -tag:v hvc1 -color_primaries bt709 -color_trc bt709 -colorspace bt709'
        L=[f'size {W} {H}',f'fps {fps}',f'every {every}',f'warm {warm}',f'out "{FF}" -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {fps} -i - {enc} "{out}"']
        if not preview: L.append(f'sounds {REEL}/{name}.snd')
        if ui: L.append('ui 1')
        if fly: L.append('fly 1')
        if aim: L.append(f'aim {aim}')
        if classic: L.append(f'classic {classic} '+L[4][4:].replace(out,'-old.'.join(out.rsplit('.',1))))
        if follow: L.append(f'follow {follow} {swing}')
        if subject: L.append(f'subject {subject}')
        for f,e in events: L.append(f'ev {-1 if f<0 else round(f*fps)} {e}')
        # Catmull-Rom through the keys, eased at both ends
        P=[list(k) for _,k in K]; T=[t for t,_ in K]
        for i in range(n):
            u=i/max(1,n-1)
            if ease=='s': u=.25*u+.75*(u*u*(3-2*u)) if len(K)==2 else .6*u+.4*(u*u*(3-2*u))
            j=max(0,min(len(T)-2,sum(t<=u for t in T)-1)); d=(u-T[j])/(T[j+1]-T[j]); v=[]
            for c in range(7):
                f_=(lambda q:math.log(q)) if c==5 else (lambda q:q)
                b,e=f_(P[j][c]),f_(P[j+1][c]); a=f_(P[j-1][c]) if j else 2*b-e; g=f_(P[j+2][c]) if j+2<len(P) else 2*e-b
                m0=(e-a)/2;m1=(g-b)/2; x=(2*d**3-3*d*d+1)*b+(d**3-2*d*d+d)*m0+(-2*d**3+3*d*d)*e+(d**3-d*d)*m1; v.append(math.exp(x)*sc if c==5 else x%24 if c==6 else x)
            r=rate(i/fps) if callable(rate) else rate; p=passes(i/fps) if passes else 0
            L.append('cam '+' '.join(f'{x:.4f}' for x in v)+f' {r:.3f} {p}')
        open(s.file+'.new','w').write('\n'.join(L)+'\n'); os.rename(s.file+'.new',s.file); t=time.time()
        while os.path.exists(s.file):
            time.sleep(.1)
            if s.p.poll() is not None: print(name,'GAME DIED',s.p.returncode); return None
            if time.time()-t>wait: print(name,'STUCK'); return None
        print(f'{name}: {n} frames, {time.time()-t:.1f} s',flush=True); return out
    def tail(s,n=15): return '\n'.join(l for l in open(s.log,errors='replace').read().splitlines() if 'film' in l or 'rror' in l or 'Live' in l)[-4000:] if n else ''
    def stop(s):
        s.p.terminate()
        try: s.p.wait(10)
        except Exception: s.p.kill()
def _grid(s,name,cams,events=(),cols=4,warm=0,follow=None,subject=None,fly=0,aim=None,swing=0,rate=0):
    out=f'{REEL}/p-{name}.jpg'; W,H=1280,720; sc=W/3840; rows=math.ceil(len(cams)/cols)
    if os.path.exists(out): os.remove(out)
    L=[f'size {W} {H}','fps 60','every 1',f'warm {warm}',f'out "{FF}" -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r 60 -i - -vf scale=768:-1,tile={cols}x{rows} -frames:v 1 -q:v 3 -update 1 "{out}"']
    if follow: L.append(f'follow {follow} {swing}')
    if fly: L.append('fly 1')
    if aim: L.append(f'aim {aim}')
    if subject: L.append(f'subject {subject}')
    L+=[f'ev -1 {e}' for e in events]
    for c in cams:
        c=list(c); p=c[7] if len(c)>7 else 0; L.append('cam '+' '.join(map(str,c[:5]+[c[5]*sc,c[6]]))+f' {rate} {p}')
    open(s.file+'.new','w').write('\n'.join(L)+'\n'); os.rename(s.file+'.new',s.file); t=time.time()
    while os.path.exists(s.file) and time.time()-t<90 and s.p.poll() is None: time.sleep(.1)
    print(name,'%.1f'%(time.time()-t),s.p.poll(),flush=True)
Game.grid=_grid

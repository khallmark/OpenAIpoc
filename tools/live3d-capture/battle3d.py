"""battle3d.py OUT [seconds]: start a real skirmish in 3D from the main menu, let the driver fight, report gs view3d."""
import os, subprocess, sys, threading, time
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
import oa_skirmish as S
from oa_play import Driver, Harness
out=Path.home()/'private/runs'/sys.argv[1]; out.mkdir(parents=True,exist_ok=True)
secs=float(sys.argv[2]) if len(sys.argv)>2 else 90
h=Harness(port=17321,timeout=120)
def view(tag):
    try: r=h.send('gs view3d')
    except Exception as e: r=f'{type(e).__name__} {e}'
    print(tag,r.strip()[:300],flush=True); return r
def fight(d,budget_s=0,policy=None):
    for _ in range(90):
        st=d.status().stage
        if st=='BattleView': break
        if st in('BattlePreStart',): d.click_id('BUTTON_OK',d.status())
        if st=='BattleBriefing': d.click_id('BUTTON_REAL_TIME',d.status()) or d.click_id('BUTTON_OK',d.status())
        time.sleep(1)
    print('stage',d.status().stage,flush=True)
    for _ in range(60):
        if 'active=1' in view('start'): break
        time.sleep(2)
    h.screenshot(str(out/'start.png'))
    rec=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','x11grab','-framerate','10','-t',str(secs),'-window_id',subprocess.run('DISPLAY=:0 xdotool search --onlyvisible --name OpenApoc | tail -1',shell=True,capture_output=True,text=True).stdout.strip(),'-i',':0','-c:v','libx264','-crf','21','-pix_fmt','yuv420p',str(out/'fight.mp4')])
    stop=threading.Event(); tally=[0,0]
    def poll():
        h2=Harness(port=17321,timeout=120)
        while not stop.wait(3):
            try: r=h2.send('gs view3d')
            except Exception as e: print('poll',e,flush=True); continue
            tally['active=1' not in r]+=1
            if 'active=1' not in r: print('NOT3D',r.strip()[:300],flush=True)
    t=threading.Thread(target=poll,daemon=True); t.start()
    res=real(d,budget_s=secs,policy=policy)
    stop.set(); t.join()
    print('polls in 3D',tally[0],'not in 3D',tally[1],flush=True)
    if d.status().stage=='BattleView': view('end'); h.screenshot(str(out/'end.png'))
    rec.wait(); return res
real=S.win_battle; S.win_battle=fight
for _ in range(120):
    try:
        if h.status().stage=='MainMenu': break
    except Exception: pass
    time.sleep(1)
d=Driver(h,R/'data/forms',shots=out/'shots',verbose=True,battle_policy=None); d.checks={}
print(S.run_one(d,{'anthropod':4,'spitter':2,'popper':2},map_row=int(os.environ.get('MAP_ROW','0')),budget_s=secs),flush=True)
print('BATTLEDONE',flush=True)

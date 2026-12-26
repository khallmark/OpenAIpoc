"""Rotated clicks: open road tiles near the car, and the car itself (from the game log)."""
import sys, time, re, subprocess
exec(open('/home/user/workspace/repo/.amp/in/orb-backup/pick.py').read().split("key('t')")[0].replace("time.sleep(.5)","time.sleep(.8)"))
def log(): return subprocess.run('cat ~/.local/share/OpenApoc/log.txt | grep -c "CLICKED VEHICLE Stormdog"',shell=True,capture_output=True,text=True).stdout.strip()
tiles=[(74,78,2),(76,78,2),(77,78,2),(71,78,3),(70,89,2),(70,84,2),(71,80,2)]
views=[('classic angle',[]),('turn left',[('q',1.5)]),('turn right',[('e',1.5)]),('behind',[('q',4)]),('low',[('f',1.2)]),('low, turned',[('q',2),('f',1.2)]),('steep',[('r',2)])]
for name,keys in views:
    key('t'); h('gs centre_on_selected'); time.sleep(.5)
    for _ in range(2): h('scroll 511 320 3'); time.sleep(.5)
    for k in keys: hold(*k)
    h('gs centre_on_selected'); time.sleep(.8); v=f(h('gs view3d')); out=[]
    for t in tiles:
        p=f(h('gs screen %s %s %s'%(t[0]+.5,t[1]+.5,t[2]+.2))); x,y=float(p['x']),float(p['y'])
        out.append((t,order(round(x),round(y)) if 10<x<1014 and 10<y<490 else 'off'))
    a=log(); p=f(h('gs screen 72.4669 78.6406 2.72')); h('click %d %d'%(round(float(p['x'])),round(float(p['y'])))); time.sleep(.6); b=log()
    print(name,'yaw',v['yaw'][:5],'pitch',v['pitch'][:5],'tiles ok',sum(a_==b_ for a_,b_ in out),'of',len(out),[o for o in out if o[0]!=o[1]],'car hit',int(b)-int(a),h('status')[:30],flush=True)

# deepcut.py [mix|sheet|N...]: the deep cuts video. Chapters hold shots; each chapter's lengths snap to its music.
import sys,os,subprocess,wave,json; sys.path.insert(0,'.amp/in'); import edit,numpy as np; from edit import *
import xml.etree.ElementTree as ET
def load(fn):
    r={}
    for e in ET.parse(f'/tmp/gs/gamestate/{fn}.xml').getroot().iter('entry'):
        k,v=e.find('key'),e.find('value')
        if k is not None and v is not None and len(v) and 'TYPE_' in (k.text or ''): r[k.text.split('TYPE_',1)[1]]={c.tag:(c.text or '').strip() for c in v}
    return r
EQ,VE,VT=load('agent_equipment'),load('vehicle_equipment'),load('vehicle_types')
AMMO={'MEGAPOL_LAWPISTOL':'MEGAPOL_LAWPISTOL_CLIP','MARSEC_M4000_MACHINE_GUN':'MARSEC_M4000_GUN_CLIP','MEGAPOL_LASER_SNIPER_GUN':'MEGAPOL_LASER_POD','MEGAPOL_AUTO_CANNON':'AUTO_CANNON_AP_CLIP','MEGAPOL_PLASMA_GUN':'MEGAPOL_PLASMA_POD','MARSEC_HEAVY_LAUNCHER':'HEAVY_LAUNCHER_HE_MISSILE','MARSEC_MINILAUNCHER':'MINILAUNCHER_HE_MISSILE','TOXIGUN':'TOXIGUN_A-CLIP','DIMENSION_MISSILE_LAUNCHER':'DIMENSION_MISSILE','ENTROPY_LAUNCHER':'ENTROPY_POD','BRAINSUCKER_LAUNCHER':'BRAINSUCKER_POD'}
LOAD={'HE':'HIGH EXPLOSIVE','IN':'INCENDIARY','AG':'ALIEN GAS'}
def name(d,k): return d[k]['name'].upper()
def stats(d,k,keys): return '   '.join(f'{l} {d[k][t]}' for t,l in keys if d.get(k,{}).get(t))
def gun(n): a=EQ.get(AMMO.get(n,n),{}); return stats(EQ,AMMO.get(n,n),[('damage','DAMAGE'),('accuracy','ACCURACY'),('max_ammo','ROUNDS')]) if a.get('damage') else ''
SUIT={'megapol':['MEGAPOL_HELMET','MEGAPOL_BODY_ARMOR','MEGAPOL_LEFT_ARM_ARMOR','MEGAPOL_LEG_ARMOR'],'marsec':['MARSEC_HEAD_UNIT','MARSEC_BODY_UNIT','MARSEC_LEFT_ARM_UNIT','MARSEC_LEG_UNITS'],'xcom':['X-COM_HEAD_SHIELD','X-COM_BODY_SHIELD','X-COM_LEFT_ARM_SHIELD','X-COM_LEG_SHIELDS']}
def armour(s): return '   '.join(f'{p} {EQ[n]["armor"]}' for p,n in zip(('HEAD','BODY','ARMS','LEGS'),SUIT[s]))
def V(clip,sec,off=0.,cap=None,sub=None,grade='std',**k):
    o=dict(clip=clip,len=sec,off=off,grade=grade,**k)
    if cap: o['cap']=cap; o['sub']=sub or ''
    return o
def card(big,small=None,num=None,sec=2.4,size=150):
    return dict(len=sec,card=([(num,FB,54,14,None,300,230)] if num else [])+[(big,FB,size,24,None,470-size/2,255)]+([(small,FL,38,6,None,590,220)] if small else []),**{'in':.06,'out':.35})
from deep import GUNS,GEAR,XC,UF,CV,GUN,FOES
def chapters():
    a=lambda c,s,o=0,**k: V(c,s,o,**k)
    G='gold'; B='battle'; C=[]
    # cold open: a taste of everything
    C.append(dict(name='open',tracks=[('action5',.45,29.4)],beat=60/130,shots=[
        V('d-t11',1.85,2,kick=.5,fade=(.5,0)),V('d-w-40MM_AUTO_CANNON',.92,2,kick=.5),V('d-l-MARSEC_HEAVY_LAUNCHER',.92,1.4,grade=B,kick=.6),V('d-c-xcom',1.85,3,kick=.4),V('d-t13',1.85,8,kick=.4),V('d-dog3',.92,5,grade='night',kick=.6),V('d-g-DEVASTATOR_CANNON',.92,2,kick=.4),V('d-l-INCENDIARY_GRENADE',1.85,3,grade=B,kick=.6),
        V('d-v-ALIEN_BATTLESHIP',.92,3,kick=.4),V('d-a-MULTIWORM',.92,1.5,kick=.4),V('d-crash',1.85,1.4,kick=.5),V('d-n13',1.85,9,grade='night',kick=.4),V('d-brawl1',1.85,6,grade=B,kick=.6),V('d-line',1.85,4,kick=.4),V('d-t12',1.85,2,kick=.4),V('d-swarm',.92,5,kick=.5),V('d-shield',.92,2,kick=.5),V('d-brawl0',.92,8,grade=B,kick=.6),
        dict(len=4.6,card=[('MEGA-PRIMUS',FL,50,30,None,268,220),('DEEP CUTS',FB,250,50,None,370,255),('ALL FOOTAGE RENDERED BY THE GAME',FL,38,8,None,690,220)],kick=1.,**{'in':.05,'out':.8})]))
    seats=lambda n: stats(VT,n,[('health','HULL'),('passengers','SEATS'),('weight','WEIGHT')])
    C.append(dict(name='fleet',lead=3.2,tracks=[('city0',1.5,95)],shots=[card('THE FLEET','X-COM AND CIVILIAN CRAFT, AS FULL 3D MODELS','01')]+[V('d-v-'+n,5.2,.6,name(VT,n),seats(n)) for n in XC]+[V('d-v-'+n,3.9,1,name(VT,n),seats(n)) for n in CV]))
    C.append(dict(name='ufos',lead=1.2,tracks=[('alien2',4,130)],shots=[card('UNIDENTIFIED','THE ALIEN FLEET','02')]+[V('d-v-'+n,4.8,.6,name(VT,n),stats(VT,n,[('health','HULL'),('weight','WEIGHT')])) for n in UF]))
    fl=[('d-t11',14,1,'VALKYRIE INTERCEPTOR','COCKPIT, 09:12'),('d-t13',14,1,None,None),('d-t3',13,2,'ON THE TAIL OF A HAWK','CHASE CAMERA'),('d-t20',12,2,None,None),('d-t12',14,1,'THROUGH THE RUINS',None),('d-t19',11,1,None,None),('d-t1',10,4,'OVER THE WALL','INTO WHAT IS LEFT OF TORONTO'),('d-f-ruins',14,1,None,None),('d-f-tower',9,.5,'PAST THE CN TOWER','TOWARD MEGA-PRIMUS'),('d-f-lake',9,.5,'DOWNTOWN TORONTO',"BUILT FROM THE CITY'S OWN 3D SURVEY"),('d-t17',12,1,None,None),('d-t18',11,4,None,None),('d-f-drive0',7,1,'STREET LEVEL','FROM THE DRIVER\'S SEAT'),('d-t15',11,2,None,None)]
    C.append(dict(name='flight',lead=1.2,tracks=[('city2',.2,184)],shots=[card('FIRST-PERSON FLIGHT',"A PILOT'S CAMERA MADE FOR THIS FILM, INSIDE THE GAME'S RENDERER",'03',3.2)]+[V(c,s,o,cap,sub) for c,s,o,cap,sub in fl]))
    C.append(dict(name='night',lead=1.2,tracks=[('city8',2,60)],shots=[V('d-n13',14,1,'NIGHT SHIFT','STREETLIGHTS, WINDOWS AND TUBES LIGHT THEMSELVES',grade='night',fade=(.6,0)),V('d-n20',9,1,grade='night'),V('d-f-chase',11,.3,'ANNIHILATOR','X-COM\'S BEST'),V('d-f-hover',9,.5,fade=(0,.6))]))
    st=lambda n: stats(VE,n,[('damage','DAMAGE'),('accuracy','ACCURACY'),('range','RANGE'),('max_ammo','ROUNDS')])
    w=[]
    for n,_ in GUN:
        g=n=='GLM_ARRAY' # a ground gun: filmed on a tank
        w+=[V('d-glm2' if g else 'd-w-'+n,3.3,.4 if g else .5,name(VE,n),st(n),kick=.35),V('d-glm3' if g else 'd-i-'+n,2.77,1. if g else .5,grade=G)]
    C.append(dict(name='citywar',tracks=[('action0',.42,146.6),('action4',1.35,29.5),('action6',.43,30)],beat=60/130,shots=[card('CITY WEAPONS','17 VEHICLE GUNS, FIRED','04',1.846)]+w+[V('d-shield',4.6,.4,'DISRUPTION SHIELDS',kick=.5),V('d-veil',4.6,0,'CLOAKING FIELD'),V('d-crash',5.5,.6,'SHOT DOWN',kick=.5),
        card('DOGFIGHT',None,'05',1.846),V('d-dog0',11,1,grade=G,kick=.6),V('d-dog2',11,1,kick=.5),V('w1',5.5,1,grade=G,kick=.5),V('d-dog1',11,2,kick=.5),V('w4',5.5,1.5,grade=G,kick=.5),V('d-dog3',12,1,grade='night',kick=.5),V('z1',4.6,.2,grade=G,kick=.6,fade=(0,.4))]))
    who=[('megapol','MEGAPOL ARMOUR'),('marsec','MARSEC ARMOUR'),('xcom','X-COM DISRUPTOR ARMOUR')]
    sh=[card('X-COM AGENTS','HUMANS, HYBRIDS AND ANDROIDS','06')]
    for s,n in who: sh+=[V('d-s-'+s,7.6,.4,n,armour(s)),V('d-c-'+s,5.5,0)]
    sh+=[V('d-s-none',5.5,.4,'THE ANDROID','NO ARMOUR, NO FEAR'),V('d-c-none',5,.8),V('d-mix',8.8,.2,'MIX AND MATCH','EVERY PIECE IS ITS OWN MODEL')]+[V('d-m-'+n,4,.4,c) for n,c in(('walk','WALK'),('run','RUN'),('aim','AIM'),('kneel','KNEEL'),('prone','PRONE'),('fly','FLY'))]+[V('d-cloak',5.5,.3,'PERSONAL CLOAKING FIELD'),V('d-line',8.5,.5),V('d-folk0',6,.7,'THE LOCALS','POLICE, GANGSTERS, CULTISTS, SECURITY'),V('d-folk1',6,.7),V('d-folk2',6,.7,fade=(0,.4))]
    C.append(dict(name='agents',lead=1,tracks=[('tactical6',4.6,112.5)],beat=.5,shots=sh))
    C.append(dict(name='rack',lead=8.5,tracks=[('tactical2',1,126)],beat=60/124,shots=[card('THE ARMOURY',None,'07')]+[V('d-g-'+n,4.4,.4,name(EQ,n),gun(n)) for n in GUNS]))
    lf=[]
    for n in GUNS[:-1]:
        lf.append(V('d-l-'+n,4.5,.35,name(EQ,n),LOAD['HE'] if 'LAUNCHER' in n and 'MARSEC' in n else None,grade=B,kick=.4))
        for x in ('HE','IN','AG'):
            if (n,x) in(('MEGAPOL_AUTO_CANNON','HE'),('MARSEC_HEAVY_LAUNCHER','IN'),('MARSEC_HEAVY_LAUNCHER','AG'),('MARSEC_MINILAUNCHER','IN')): lf.append(V(f'd-l-{n}_{x}',4,.8,name(EQ,n),LOAD[x],grade=B,kick=.4))
    C.append(dict(name='live',tracks=[('action1',.22,29.6),('action2',0,34.4),('action3',.72,29.6),('action7',.3,29.4)],beat=.5,shots=[card('LIVE FIRE',None,'08',2)]+lf))
    C.append(dict(name='gear',lead=1.2,tracks=[('tactical3',3,60)],shots=[card('BOOM','GRENADES, MINES AND GADGETS','09')]+[V('d-g-'+n,2.9,.4,name(EQ,n),stats(EQ,n,[('damage','DAMAGE')])) for n in GEAR[:10]]+[V('d-g-'+n,2.6,.4,name(EQ,n)) for n in GEAR[10:]]))
    C.append(dict(name='throw',tracks=[('action6',.43,30.4),('action2',0,34)],beat=60/124,shots=[V('d-l-'+n,4.4,.3,name(EQ,n),grade=B,kick=.4) for n in GEAR[:10]]))
    C.append(dict(name='firefight',tracks=[('action5',.45,29.5),('action4',1.35,29.8),('action1',.22,29.7),('action3',.72,29)],beat=60/130,shots=[card('FIREFIGHT',None,'10',1.846),V('d-brawl0',12.9,.3,grade=B,kick=.6),V('b6',4.6,.3,grade=B,kick=.4),V('b2',4.6,.3,grade=B,kick=.4),V('d-brawl1',12.9,.3,grade=B,kick=.6),V('b5',4.6,.3,grade=B,kick=.4),V('b8',4.6,.3,grade=B,kick=.4),V('d-brawl2',7.4,.3,grade=B,kick=.6),V('b4',4.6,.3,grade=B,kick=.4),V('b9',4.6,.3,grade=B,kick=.4),V('b0',4.6,.3,grade=B,kick=.4),V('d-brawl3',12.9,.3,'UFO CRASH SITE',grade=B,kick=.6),V('b7',4.6,.3,grade=B,kick=.4,fade=(0,.4))]))
    al={'MULTIWORM_EGG':'MULTIWORM EGG','MICRONOID_AGGREGATE':'MICRONOID AGGREGATE'}
    C.append(dict(name='aliens',lead=1.2,tracks=[('alien0',3,130)],shots=[card('KNOW YOUR ENEMY','13 ALIEN LIFE FORMS','11')]+[V('d-a-'+n,5.8,.5,al.get(n,n)) for n in FOES]+[V('d-swarm',9,.5)]))
    C.append(dict(name='dimension',lead=1.2,tracks=[('alien4',4,60)],shots=[card('THE ALIEN DIMENSION','THROUGH THE GATE','12'),V('a1',5,0,grade='alien'),V('d-f-alien',5.6,0,grade='alien'),V('a2',3.8,0,grade='alien'),V('d-f-alien2',5,.2,grade='alien'),V('a3',3.8,0,grade='alien',fade=(0,.5))]))
    from final import passes
    C.append(dict(name='lab',lead=1.2,tracks=[('city7',16.5,78)],beat=60/97.5,shots=[card('THEN AND NOW','THE SAME INSTANT, DRAWN BY BOTH RENDERERS','13'),V('x1',5,.1,grade=G,wipe=dict(at=1.2,dur=2.2)),V('x2',5,.1,grade='night',wipe=dict(at=1.2,dur=2.2,years=0)),V('x3',5,0,grade=B,wipe=dict(at=1.2,dur=2.2,years=0)),V('x4',4.9,0,wipe=dict(at=1.2,dur=2.2,years=0)),V('p1',7.4,vig=0,over=passes),V('d1',7,0,'DAY INTO NIGHT')]+[V(c,2.46,o,n,s) for c,o,n,s in(('m2',.6,'NOVICE','CITY 1 OF 5'),('r3',2.2,'EASY','CITY 2 OF 5'),('m3',.6,'MEDIUM','CITY 3 OF 5'),('m4',.6,'HARD','CITY 4 OF 5'),('m5',.6,'SUPERHUMAN','CITY 5 OF 5'))]))
    q=[('d-t14',3,'std'),('d-brawl2',9,B),('d-w-JUSTICE_MISSILE_LAUNCHER',1,'std'),('d-l-MARSEC_MINILAUNCHER',2,B),('d-dog0',7,G),('d-t6',5,'std'),('d-l-DIMENSION_MISSILE_LAUNCHER',2,B),('d-s-xcom',3,'std'),('d-n20',4,'night'),('d-l-MEGAPOL_AP_GRENADE',2.6,B),('d-a-MEGASPAWN',2,'std'),('w4',4.6,G),('d-t5',2,'std'),('d-brawl3',4,B),('d-w-LANCER_7000_LASER_GUN',2,'std'),('d-l-BOOMEROID',2.6,B),('d-t0',5,'std'),('d-dog2',8,'std'),('d-brawl1',9,B),('d-t22',2,'std')]
    C.append(dict(name='finale',tracks=[('action0',59.1,37)],beat=60/130,shots=[V(c,1.846 if i%3 else .923*3,o,grade=g,kick=.5) for i,(c,o,g) in enumerate(q[:14])]+[V(c,.923,o,grade=g,kick=.6) for c,o,g in q[14:]]))
    CR=['All footage rendered by the game. Scenes staged, and a pilot camera added, for this film. Titles and colour added in editing.','Music: X-COM: Apocalypse (1997), MicroProse / Mythos Games.','Ruins: City of Toronto 3D Massing. Contains information licensed under the Open Government Licence – Toronto.','Roads and rails © OpenStreetMap contributors, ODbL.']
    C.append(dict(name='end',lead=1.2,tracks=[('city9',6,14)],shots=[dict(len=12,card=[('OPENAPOC',FB,150,40,None,300,255),('LIVE 3D',FL,46,16,None,462,215)]+[(s,FL,29,1,None,620+46*i,195) for i,s in enumerate(CR)],**{'in':.1,'out':2.})]))
    for c in C:
        b=c.get('beat')
        if b:
            for s in c['shots']: s['len']=max(1,round(s['len']/b))*b
        c['len']=sum(s['len'] for s in c['shots'])
    return C
R=48000
LAST=dict(action0=141.6,action1=28.5,action2=32.1,action3=27.,action4=25.,action5=27.3,action6=29.3,action7=26.3) # where each action track's last hit lands; after it only the echo
def mix(C,out):
    from scipy.signal import resample_poly; from math import gcd; total=sum(c['len'] for c in C); x=np.zeros((int((total+1)*R),2),'f4'); fx=np.zeros_like(x); cache={}; t=0.; used=0
    def music(n):
        w=wave.open(f'{HERE}/music/{n}.wav'); a=np.frombuffer(w.readframes(1<<30),'<i2').reshape(-1,w.getnchannels()).astype('f4')/32768; a=resample_poly(a,R,w.getframerate(),axis=0) if R%w.getframerate() else np.repeat(a,R//w.getframerate(),0); return a
    def snd(n):
        if n not in cache:
            q=wave.open(f'{edit.REEL}/snd/{n}.wav'); d=np.frombuffer(q.readframes(1<<30),'<i2' if q.getsampwidth()==2 else 'u1').astype('f4'); d=d/32768 if q.getsampwidth()==2 else d/128-1; d=d.reshape(-1,q.getnchannels()).mean(1); g=gcd(R,q.getframerate()); cache[n]=resample_poly(d,R//g,q.getframerate()//g).astype('f4')
        return cache[n]
    for c in C:
        end=t+c['len']; at=t-c.get('lead',0)
        for i,(n,off,most) in enumerate(c['tracks']):
            if at>=end-.5: break
            loud=n.startswith('action'); most=LAST[n]-off if loud and most>9 else most; d=min(most,end-at) if loud else min(most,end-at+1.); a=music(n)[int(off*R):int((off+d+(1.6 if loud else 0))*R)].copy()
            r=np.sqrt((a**2).mean()); a*=10**((-15.5 if loud else -19)/20)/max(r,1e-4)
            fi=int((.02 if loud else .8)*R); fo=int((1.6 if loud and d<end-at-.01 else .5 if loud else 1.4)*R); a=a[:int((d+(1.6 if fo>R else .5))*R)] if loud else a; fo=min(fo,len(a)//3); a[:fi]*=np.linspace(0,1,fi)[:,None]; a[-fo:]*=np.linspace(1,0,fo)[:,None]
            p=int(at*R); a=a[:len(x)-p]; x[p:p+len(a)]+=a; at+=d-(0 if loud else 1.4)
        if at<end-1.5: print('music runs out in',c['name'],round(end-at,1))
        for s in c['shots']:
            f=f'{edit.REEL}/{s.get("clip")}.snd'
            if s.get('clip') and os.path.exists(f) and not s['clip'].startswith(('d-g-','d-s-','d-c-','d-a-','d-m-','d-v-','d-line','d-mix','d-folk','d-swarm','x','p1')):
                bus=np.zeros((int((s['len']+.5)*R),2),'f4'); last={}
                for l in open(f):
                    k,g,n=l.split(); u=int(k)/60-s['off']
                    if 0<=u<s['len'] and u-last.get(n,-9)>.045: last[n]=u; d=snd(n); p=int(u*R); d=d[:len(bus)-p]; pan=np.sin(u*9+sum(map(ord,n))%7)*.35; bus[p:p+len(d)]+=d[:,None]*float(g)*np.array([1-pan,1+pan]); used+=1
                z=int(.5*R); bus[-z:]*=np.linspace(1,0,z)[:,None]; p=int(t*R); bus=np.tanh(bus*.8)[:len(fx)-p]; fx[p:p+len(bus)]+=bus*(.6 if c['name'] in('live','throw','firefight') else 1)
            t+=s['len']
    x+=fx*.2; pk=np.abs(x).max(); x=np.tanh(x*1.1)/np.tanh(1.1); x*=.93/np.abs(x).max(); w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x[:int(total*R)]*32767).astype('<i2').tobytes()); print('mixed',used,'game sounds, peak before limiting %.2f'%pk)
if __name__=='__main__':
    C=chapters(); S=[s for c in C for s in c['shots']]; t=0
    for c in C: print('%5s  %-10s %6.1f s %3d shots'%('%d:%02d'%divmod(int(t),60),c['name'],c['len'],len(c['shots']))); t+=c['len']
    print('total %d:%02d'%divmod(int(t),60),len(S),'shots'); miss={s['clip'] for s in S if s.get('clip') and not os.path.exists(f'{edit.REEL}/{s["clip"]}.mov')}; print('missing',len(miss),sorted(miss)[:60])
    if 'plan' in sys.argv: sys.exit()
    mix(C,edit.REEL+'/deepmix.wav')
    if 'mix' in sys.argv: sys.exit()
    build(S,edit.REEL+'/deepmix.wav',edit.REEL+'/deep-cuts.mp4',1080,60,workers=10,only=[i for i,q in enumerate(S) if q.get('clip') in sys.argv or 'card' in q and 'cards' in sys.argv] or None)

# deep.py SESSION [preview] [shot...]: everything the deep cuts show. Clips are called d-*.
import sys; sys.path.insert(0,'.amp/in'); from battles import *; import st1,json
W['office']='battle 48 42.5'; W['water']='battle 41 70'; W['rescue']='battle 76 76'; W['ware']='battle 107 50'
A=[a for a in sys.argv[1:]]; pre='preview' in A; A=[a for a in A if a!='preview']; sess=A[0] if A else ''; only=A[1:]
SIZE=(3840,2160)
def S(g,name,keys,sec,ev=(),**k):
    if only and name not in only and not any(o.endswith('*') and name.startswith(o[:-1]) for o in only) and not k.get('always'): return
    k.pop('always',None); g.shoot('d-'+name,keys,sec,[e if isinstance(e,tuple) else (-1,e) for e in ev],preview=(k.pop('stills',4)) if pre else (k.pop('stills',0) and 0),size=SIZE,**k)
# ---- the studio
GUNS='MEGAPOL_LAWPISTOL MARSEC_M4000_MACHINE_GUN MEGAPOL_LASER_SNIPER_GUN MEGAPOL_AUTO_CANNON MEGAPOL_PLASMA_GUN MARSEC_HEAVY_LAUNCHER MARSEC_MINILAUNCHER MEGAPOL_STUN_GRAPPLE POWER_SWORD TOXIGUN DISRUPTOR_GUN DEVASTATOR_CANNON DIMENSION_MISSILE_LAUNCHER ENTROPY_LAUNCHER BRAINSUCKER_LAUNCHER MIND_BENDER'.split()
GEAR='MEGAPOL_AP_GRENADE MEGAPOL_SMOKE_GRENADE MEGAPOL_STUN_GRENADE INCENDIARY_GRENADE PSI-GRENADE ALIEN_GAS_GRENADE MARSEC_HIGH_EXPLOSIVE MARSEC_PROXIMITY_MINE BOOMEROID VORTEX_MINE PERSONAL_DISRUPTOR_SHIELD PERSONAL_TELEPORTER PERSONAL_CLOAKING_FIELD MIND_SHIELD DIMENSION_FORCE_FIELD MOTION_SCANNER MEDI-KIT TRACKER_GUN'.split()
FOES={'ANTHROPOD':(62,8),'SKELETOID':(62,8),'SPITTER':(62,8),'POPPER':(105,4),'BRAINSUCKER':(130,3),'HYPERWORM':(112,3),'MULTIWORM_EGG':(150,2.5),'MULTIWORM':(110,4),'CHRYSALIS':(76,5),'PSIMORPH':(36,13),'MEGASPAWN':(33,14),'QUEENSPAWN':(38,7),'MICRONOID_AGGREGATE':(90,3)}
FOLK='POLICE GANGSTER CULTIST CORPORATE_HOOD BUILDING_SECURITY CORPORATE_BOSS CIVILIAN_FEMALE CIVILIAN_MALE UPPER_CLASS_FEMALE UPPER_CLASS_MALE LOWER_CLASS_MALE LOWER_CLASS_FEMALE POLITICIAN GANG_LEADER CULT_LEADER X-COM_BIOCHEMIST X-COM_MECHANIC X-COM_QUANTUM_PHYSICIST'.split()
H='X-COM_AGENT_HUMAN'; HY='X-COM_AGENT_HYBRID'; D='X-COM_AGENT_ANDROID'
def studio(port=18010):
    g=st1.stage('office',port); x,y,z=g.at; X,Y=x+12,y+12; O=288
    def T(name,poses,cam,sec=4.5,tint=0,ev=()): S(g,name,cam,sec,[f'stage {x} {y} {z} .4 {tint}',f'top {z+2}']+[p.replace('@X',str(X)).replace('@Y',str(Y)) for p in poses]+list(ev))
    fit=json.load(open('.amp/in/fit.json')) if os.path.exists('.amp/in/fit.json') else {}
    if sess=='fit':
        import numpy as np; from PIL import Image
        L=GUNS+GEAR; names=[n for n in L]; res={}
        for n in L:
            g.grid('fit',[(O,O,1.2,90,24,150,12)]*6,[f'stage {x} {y} {z} .4 0',f'top {z+2}',f'thing t {n} {X} {Y} up=.05 spin=3600'],cols=3)
            im=np.asarray(Image.open(REEL+'/p-fit.jpg').convert('RGB')).astype(int); h,w=im.shape[0]//2,im.shape[1]//3; cells=np.stack([im[r*h:r*h+h,c*w:c*w+w] for r in range(2) for c in range(3)])
            # the backdrop is smooth and blue, so anything else is the thing
            sat=np.abs(cells[...,0]*.5/.32-cells[...,1]).max(0)>26; sat|=cells.sum(-1).max(0)>330
            ys,xs=np.where(sat); 
            if len(xs)<30: print('nothing',n); continue
            a,b=np.percentile(xs,[.5,99.5]); c,d=np.percentile(ys,[.5,99.5]); hw=max(abs(a-w/2),abs(b-w/2))/(w/2); hh=(d-c)/h; cy=(c+d)/2/h
            res[n]=(round(150*min(.5/hw,.52/hh),1),round((.5-cy),3)); print(n,res[n],flush=True)
        json.dump(res,open('.amp/in/fit.json','w')); g.stop(); return
    for i,n in enumerate(GUNS+GEAR):
        sc,off=fit.get(n,(220,0)); up=1.2+off*720/(150/3)*1.0
        T('g-'+n,[f'thing t {n} @X @Y up=.05 facing=30 spin=84'],[(O,O,up,90,30,sc*(1.3 if n in GUNS else 1),12),(O,O,up-.15,90,22,sc*(1.42 if n in GUNS else 1.08),12)],5.6 if n in GUNS else 4.4,0 if n in GUNS else 2)
    # agents: one of each kind in each suit, turning, then the helmet up close
    for s,k,f,w,t in(('megapol',H,1,'MEGAPOL_LAWPISTOL',0),('marsec',HY,2,'MARSEC_M4000_MACHINE_GUN',1),('xcom',H,3,'DEVASTATOR_CANNON',3),('none',D,0,'',0)):
        T('s-'+s,[f'pose p {k} @X @Y suit={s} face={f} facing=150 spin=60 item={w} hand={0 if w else 0}'],[(O,O,7.5,90,8,60,12),(O,O,7.5,90,14,64,12)],9,t)
        T('c-'+s,[f'pose p {k} @X @Y suit={s} face={f} facing=200 spin=-26 item={w}'],[(O,O,13.2,90,3,140,12),(O,O,15.2,90,8,190,12)],7,t)
    who=[(H,'megapol','MEGAPOL_LASER_SNIPER_GUN'),(HY,'marsec','MARSEC_M4000_MACHINE_GUN'),(H,'xcom','DISRUPTOR_GUN'),(D,'none','MEGAPOL_PLASMA_GUN'),(H,'none','MEGAPOL_LAWPISTOL')]
    T('line',[f'pose p{i} {k} {X-1.8+.9*i} @Y suit={s} face={i} facing={180} item={w} hand=0' for i,(k,s,w) in enumerate(who)],[(O-10,O,8.5,66,8,37,12),(O+4,O,8.5,108,12,43,12)],10,0)
    T('mix',[f'pose p {H} @X @Y suit=megapol face=4 facing=180 spin=40 item=MARSEC_M4000_MACHINE_GUN'],[(O,O,8,90,8,68,12),(O,O,8,90,10,74,12)],9.2,3,[(1+.62*i,'tune p '+v) for i,v in enumerate(['helmet=marsec','body=xcom','left=marsec','right=xcom','legs=marsec','helmet=xcom','body=marsec','legs=xcom','left=xcom','helmet=megapol body=megapol','suit=xcom'])])
    P=[('pose=0 hand=1','aim'),('pose=2 hand=1','kneel'),('pose=3 hand=1','prone'),('pose=1 hand=1 up=.25','fly'),('pose=0 gait=1 pace=1.1','walk'),('pose=0 gait=2 pace=1.7','run')]
    for i,(p,n) in enumerate(P): T('m-'+n,[f'pose p {(H,HY,D)[i%3]} @X @Y suit={("xcom","marsec","megapol")[i%3]} face={i} facing={220 if n!="prone" else 250} spin={-30 if n not in("run","walk") else 0} item=MARSEC_M4000_MACHINE_GUN {p}'],[(O,O,(12 if n=='fly' else 7) if n!='prone' else 3,90,10,62 if n!='prone' else 76,12),(O,O,(12 if n=='fly' else 7) if n!='prone' else 3,125,16,66 if n!='prone' else 84,12)],5,(0,1,3)[i%3])
    T('cloak',[f'pose p {H} @X @Y suit=xcom face=1 facing=190 spin=30 item=TOXIGUN'],[(O,O,8,90,8,68,12),(O,O,8,90,12,72,12)],6,3,[(2,'tune p cloak=1')])
    for i,(n,(sc,up)) in enumerate(FOES.items()):
        T('a-'+n,[f'pose p {n} @X @Y facing=150 spin={64}'],[(O,O,up,90,9,sc*.92,12),(O,O,up,90,16,sc*1.06,12)],7,2 if i%2 else 3)
    T('swarm',[f'pose p{i} {n} {X-2.6+dx} {Y+dy} facing={180+(i*37%50)-25}' for i,(n,dx,dy) in enumerate([('MEGASPAWN',2.6,-2.4),('PSIMORPH',.4,-2.2),('QUEENSPAWN',5.2,-2.2),('ANTHROPOD',1.2,0),('SKELETOID',2.2,.3),('SPITTER',3.2,0),('ANTHROPOD',4.2,.4),('BRAINSUCKER',1.7,1.2),('POPPER',3.8,1.3),('MULTIWORM',.2,1),('HYPERWORM',2.7,1.5),('CHRYSALIS',5.4,1)])],[(O-14,O,11,66,14,19,12),(O+10,O,11,112,18,23,12)],10,2)
    for a in range(3): T(f'folk{a}',[f'pose p{i} {n} {X-2.25+.9*i} @Y face={a} facing=180 spin=20' for i,n in enumerate(FOLK[a*6:a*6+6])],[(O-14,O,8,78,8,38,12),(O+14,O,8,102,12,42,12)],8,(0,1,2)[a])
    g.stop()
# ---- live fire: each hand weapon does its work
def live(part,port):
    place=('mall','astro','ware','mall')[part]; L=[GUNS[:5]+['MEGAPOL_AUTO_CANNON+HE'],GUNS[5:10]+['MARSEC_HEAVY_LAUNCHER+IN','MARSEC_HEAVY_LAUNCHER+AG','MARSEC_MINILAUNCHER+IN'],GUNS[10:15],GEAR[:10]][part]
    if only and not any(('l-'+w.replace('+','_')) in only for w in L) and 'l-*' not in only: return
    g=start(place,port,6,9,0,'ANTHROPOD 10 SKELETOID 10 SPITTER 3 POPPER 3')
    base=[f'cast x{j} xcom {j}' for j in range(5)]+[f'cast a{j} alien {j}' for j in range(7)]
    AMMO={'MEGAPOL_AUTO_CANNON':'AUTO_CANNON_%s_CLIP','MARSEC_HEAVY_LAUNCHER':'HEAVY_LAUNCHER_%s_MISSILE','MARSEC_MINILAUNCHER':'MINILAUNCHER_%s_MISSILE'}
    for i,w0 in enumerate(L):
        w,_,am=w0.partition('+'); load=' '+AMMO[w]%(am or ('AP' if 'AUTO' in w else 'HE')) if w in AMMO else ''
        far={'POWER_SWORD':1,'MEGAPOL_STUN_GRAPPLE':2,'MARSEC_HIGH_EXPLOSIVE':3}.get(w,6)
        near=[f'near x{j} a0 {far+dx} {dy}' for j,(dx,dy) in enumerate([(0,0),(0,-2),(0,2),(1,-1),(1,1)] if far>1 else [(0,0),(0,1),(-1,2),(1,3),(2,-2)])]+[f'near a{j} a0 {dx} {dy}' for j,(dx,dy) in enumerate([(0,-1),(0,1),(-1,-2),(-1,2),(-1,0),(-2,1)],1)]
        ev=['clean']+base+[f'arena a0 {i} {far}']+near+[f'health x{j} 1500' for j in range(5)]+[f'health a{j} {1500 if j==0 else 180}' for j in range(7)]+[f'wear x{j} {("megapol","marsec","xcom")[(i+j)%3]}' for j in range(5)]+['top 0']
        if part<3: ev+=[f'arm x{j} {w}{load}' for j in range(4)]+[(.25+.12*j+1.7*k,f'attack x{j} a{(j+k)%4}') for k in range(3) for j in range(4)]
        else: ev+=[(.2+.6*j,f'throw x{j} {w} a{j}') for j in range(3)]
        yaw=(60,120,40,150,80)[i%5]; S(g,'l-'+w0.replace('+','_'),[(far*12,0,12,yaw,34,21,12),(far*12,0,12,yaw+28,31,25,12)],5.6,ev,follow='pin',stills=8)
    print('\n'.join(l[:200] for l in open(g.log,errors='replace').read().splitlines() if 'film: ' in l and ('cannot' in l or 'no unit' in l or 'no hand' in l or 'lost' in l))[-1200:]); g.stop()
# ---- the city
XC='HOVERBIKE PHOENIX_HOVERCAR VALKYRIE_INTERCEPTOR HAWK_AIR_WARRIOR DIMENSION_PROBE BIOTRANS EXPLORER RETALIATOR ANNIHILATOR'.split()
UF='ALIEN_PROBE ALIEN_SCOUT ALIEN_TRANSPORTER ALIEN_FAST_ATTACK_SHIP ALIEN_DESTROYER ALIEN_ASSAULT_SHIP ALIEN_BOMBER ALIEN_ESCORT ALIEN_BATTLESHIP ALIEN_MOTHERSHIP'.split()
CV='AIRTAXI POLICE_HOVERCAR RESCUE_TRANSPORT AIRTRANS CONSTRUCTION_VEHICLE SPACE_LINER'.split()
R=dict(zip(XC+UF+CV,[17,20,28,28,22,38,36,38,44, 36,44,70,54,62,96,80,56,120,150, 20,20,28,32,30,80]))
QUIET3=['traffic 120','gate 0 12 12 12','gate 1 128 12 12','gate 2 128 128 12']
def craft(port=18020):
    g=Game('easy',port); first=dict(always=1,warm=1500)
    for i,n in enumerate(XC+UF+CV):
        own='c'; r=R[n]*(.56 if R[n]>90 else .52 if n in('BIOTRANS','EXPLORER','DIMENSION_PROBE','CONSTRUCTION_VEHICLE','AIRTRANS','ALIEN_TRANSPORTER') else .7); hour=(10,16.4,8.6,15.6,13)[i%5] if n not in UF else (9.6,13.5,15.4)[i%3]
        S(g,'v-'+n,[(-r*.6,r*2.1,-r*.42,0,0,3500,hour),(r*.6,r*2.0,r*.12,0,0,3700,hour+.1)],6.6,(QUIET3 if i==0 else [])+['clear',f'spawn s {n} {own} {58+6*(i%3)} {64+5*(i%4)} 14 200','health s 90000','stop s','spin s 78'],follow='s',fly=1,aim='s',**(first if i==0 else {})); first={}
    g.stop()
GUN=[('40MM_AUTO_CANNON','HAWK_AIR_WARRIOR'),('BOLTER_4000_LASER_GUN','PHOENIX_HOVERCAR'),('LANCER_7000_LASER_GUN','HAWK_AIR_WARRIOR'),('RENDOR_PLASMA_GUN','VALKYRIE_INTERCEPTOR'),('LINEAGE_PLASMA_CANNON','HAWK_AIR_WARRIOR'),('PLASMA_MULTI-SYSTEM','HAWK_AIR_WARRIOR'),('JANITOR_MISSILE_ARRAY','VALKYRIE_INTERCEPTOR'),('PROPHET_MISSILE_ARRAY','HAWK_AIR_WARRIOR'),('GLM_ARRAY','VALKYRIE_INTERCEPTOR'),('JUSTICE_MISSILE_LAUNCHER','HAWK_AIR_WARRIOR'),('RETRIBUTION_MISSILE_LAUNCHER','ANNIHILATOR'),('LIGHT_DISRUPTOR_BEAM','RETALIATOR'),('MEDIUM_DISRUPTOR_BEAM','RETALIATOR'),('HEAVY_DISRUPTOR_BEAM','ANNIHILATOR'),('DISRUPTOR_BOMB_LAUNCHER','ANNIHILATOR'),('DISRUPTOR_MULTI-BOMB_LAUNCHER','ANNIHILATOR'),('STASIS_BOMB_LAUNCHER','ANNIHILATOR')]
def guns(port=18030):
    g=Game('easy',port); first=dict(always=1)
    for i,(w,c) in enumerate(GUN):
        t=('ALIEN_ESCORT','ALIEN_BATTLESHIP','ALIEN_BOMBER','ALIEN_ASSAULT_SHIP')[i%4]; r=R[c]; side=(1,-1)[i%2]; hour=(16.6,9.2,15.4,8.2)[i%4]
        S(g,'w-'+w,[(side*r*1.1,-r*2.6,r*.9,0,5,3100,hour),(side*r*.5,-r*2.2,r*.6,0,4,3100,hour)],5.4,(QUIET3 if i==0 else [])+['clear',f'spawn t {t} a {56+3*(i%4)} {58+5*(i%3)} 13 0',f'spawn s {c} x {56+3*(i%4)} {63+5*(i%3)} 13 0 bare {w} {w} loaded','health t 90000','health s 90000','high s','high t','attack s t'],follow='s',swing=2,fly=1,aim='t',warm=1200 if i==0 else 120,stills=8,**(first)); first={}
        S(g,'i-'+w,[(0,0,0,40+37*i,24,17,hour),(0,0,0,62+37*i,28,21,hour+.1)],4.2,['clear',f'spawn t {t} a {56+3*(i%4)} {58+5*(i%3)} 13 0',f'spawn s {c} x {58+3*(i%4)} {63+5*(i%3)} 13 0 bare {w} {w} loaded',f'spawn s2 {c} x {54+3*(i%4)} {63+5*(i%3)} 13 0 bare {w} {w} loaded','health t 90000','health s 90000','health s2 90000','high s','high s2','high t','attack s t','attack s2 t'],follow='t',warm=100,stills=8)
    S(g,'shield',[(0,0,0,30,22,13,16.6),(0,0,0,80,26,16,16.7)],6,['clear','spawn t ALIEN_BATTLESHIP a 58 57 13 180','spawn t2 ALIEN_ESCORT a 62 59 13 180','spawn s ANNIHILATOR x 58 66 13 0 bare LARGE_DISRUPTION_SHIELD LARGE_DISRUPTION_SHIELD SMALL_DISRUPTION_SHIELD shield','high s','high t','high t2','health s 90000','health t 90000','attack t s','attack t2 s','attack s t'],follow='s',warm=150,stills=8)
    S(g,'veil',[(0,0,0,30,26,21,16.4),(0,0,0,70,30,25,16.5)],5.5,['clear','spawn s RETALIATOR x 50 66 11 90 CLOAKING_FIELD','high s','go s 90 66 11'],follow='s',warm=0,stills=8)
    S(g,'crash',[(170,-120,50,0,0,2800,16.6),(190,90,110,0,0,2800,16.7)],7,['clear','spawn t ALIEN_BATTLESHIP a 56 60 13 90','high t','go t 90 60 13',(1.4,'down t')],follow='t',fly=1,aim='t',warm=30)
    print('\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'film: n' in l)); g.stop()
def glm(port=18090):
    g=Game('easy',port)
    for i,(x,y,z) in enumerate([(47.5,46.5,3),(99.5,88.5,2),(59.5,40.5,3),(61.5,40.5,4)]):
        E=lambda n: ['clear',f'spawn t ALIEN_ESCORT a {x+1} {y-5} {z+6} 0',f'spawn s GRIFFON_AFV x {x} {y} {z} 0 bare GLM_ARRAY loaded','health t 90000','health s 90000','high t','attack s t']
        S(g,f'glm{i}',[(0,0,20,35,22,24,16.4),(0,0,30,65,26,28,16.5)],5.4,E(0),follow='s',warm=400 if i==0 else 10,stills=8,always=1 if i==0 else 0)
    print('\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'film: n' in l)); g.stop()
def fly(port=18040):
    g=Game('easy',port)
    C=lambda n,t,way,hour,sec,off=(0,13,4),warm=0,sw=1,tr=(),**k: S(g,'f-'+n,[(off[0],off[1],off[2],0,k.pop('p0',5),2100,hour),(off[0],off[1],off[2],0,k.pop('p1',7),2100,hour+.15)],sec,list(tr)+['clear',f'spawn s {t} x {way[0]}',f'go s {way[1]}']+[f'then s {w}' for w in way[2:]],follow='s',swing=sw,fly=1,warm=warm,ease='l',**k)
    C('hawk','HAWK_AIR_WARRIOR',['34 60 10 90','60 60 10','60 44 10','96 44 10'],16.8,14,warm=2200,tr=['traffic 260']+QUIET3[1:],always=1)
    C('bike','HOVERBIKE',['40 60 4 90','70 60 4','70 90 4','40 90 4'],9.5,16,off=(0,7,4),warm=330)
    C('night','VALKYRIE_INTERCEPTOR',['60 82 10 0','60 60 10','90 60 10','90 40 10'],20.8,14,warm=60)
    C('chase','ANNIHILATOR',['36 88 12 60','60 70 12','90 50 12','100 30 12'],17.5,12,off=(0,-150,46),warm=60,p0=10,p1=8)
    C('hover','PHOENIX_HOVERCAR',['90 90 5 270','60 90 5','60 60 5','30 60 5'],7.6,14,off=(0,-48,20),warm=60,p0=12,p1=10)
    C('dive','RETALIATOR',['100 60 13 270','60 60 13','44 60 5','44 40 5'],8.4,14,off=(0,-90,26),warm=60,p0=8,p1=8)
    for i,(t,x,y,h) in enumerate([('CIVILIAN_CAR',50,46,16.6),('AUTOTAXI',100,86,8.4),('any',60,40,20.6)]):
        S(g,f'f-drive{i}',[(0,5,4.6,0,2,2000,h),(0,5,4.6,0,2,2000,h+.1)],10,['clear','traffic 160',f'adopt s {t} {x} {y}'],follow='s',swing=1,fly=1,warm=40,ease='l')
    S(g,'f-ruins',[(300,4550,130,75,4,2100,16.7),(560,3900,90,95,2,2100,16.8),(500,3300,130,70,5,2100,16.9),(1000,2500,190,50,9,2100,17),(1600,1700,260,40,16,2100,17.1)],16,['clear'],fly=1)
    S(g,'f-tower',[(1100,3500,150,-10,-8,2100,17.2),(850,3300,280,40,6,2100,17.4),(500,3300,520,90,20,2100,17.6)],10,['clear'],fly=1)
    S(g,'f-lake',[(-700,3700,60,185,2,2100,7.4),(100,3600,120,215,4,2100,7.6),(900,3300,220,235,8,2100,7.8)],10,['clear'],fly=1)
    A='dimension CITYMAP_ALIEN'
    S(g,'f-alien',[(900,2600,130,60,6,2100,12),(1600,1800,150,40,6,2100,12),(2400,1200,170,20,8,2100,12)],13,['clear',A],fly=1)
    S(g,'f-alien2',[(0,-130,44,0,10,2300,12),(0,-110,36,0,8,2300,12)],12,[A,'spawn s ANNIHILATOR x 40 90 10 60','high s','go s 90 50 10'],follow='s',swing=1,fly=1,warm=60)
    print('\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'film: n' in l or 'adopted' in l))
    g.stop()
HOURS={1:10.5,5:15,10:13,11:9.2,13:16.6,14:10.5,17:8.2,19:16.8,20:9.6,22:17.2,0:9.5,3:16.8,6:16.9,12:10,15:17.3,18:8.8}
def scout(port=18060):
    import random; r=random.Random(7); g=Game('easy',port); first=1
    for i in range(24):
        z=(5,7,9,11)[i%4]; c=[(r.randrange(24,116),r.randrange(24,100))]
        while len(c)<4:
            q=(r.randrange(24,116),r.randrange(24,100)); d=abs(q[0]-c[-1][0])+abs(q[1]-c[-1][1])
            if d>38: c.append(q)
        for n,h in([(f't{i}',HOURS[i])] if i in HOURS else [])+([(f'n{i}',20.7)] if i in(13,20) else []):
            k=(0,13 if i%3 else -60,4 if i%3 else 20,0,6,2100)
            S(g,n,[(*k,h),(*k,h+.15)],16,(['traffic 260']+QUIET3[1:] if first else [])+['clear',f'spawn s {("HAWK_AIR_WARRIOR","PHOENIX_HOVERCAR","VALKYRIE_INTERCEPTOR")[i%3]} x {c[0][0]} {c[0][1]} {z} 90',f'go s {c[1][0]} {c[1][1]} {z}']+[f'then s {a} {b} {z}' for a,b in c[2:]],follow='s',swing=1,fly=1,warm=1500 if first else 60,ease='l',stills=16,always=1 if first else 0); first=0
    g.stop()
# ---- set pieces: long fights for the action music
def brawl(i):
    place,al,yaw=[('mall','ANTHROPOD 14 SKELETOID 12 SPITTER 4',(20,110)),('astro','ANTHROPOD 10 MEGASPAWN 4 POPPER 8',(200,120)),('ware','SKELETOID 12 PSIMORPH 3 ANTHROPOD 12',(300,390)),('ufo','ANTHROPOD 12 SKELETOID 10 MULTIWORM 5',(30,100))][i]
    if only and f'brawl{i}' not in only: return
    g=start(place,18070+i,10,9,0,al)
    ev=[f'cast x{j} xcom {j}' for j in range(10)]+[f'cast a{j} alien {j}' for j in range(12)]+['arena a0 0 7']+[f'near x{j} a0 {7+j%3} {j-5}' for j in range(10)]+[f'near a{j} a0 {-(j%3)} {(j+1)//2*(1 if j%2 else -1)}' for j in range(1,12)]
    ev+=[f'health x{j} 2500' for j in range(10)]+[f'health a{j} {2500 if j==0 else 260}' for j in range(12)]+[f'wear x{j} {("xcom","megapol","marsec")[j%3]}' for j in range(10)]+[f'arm x{j} {w}' for j,w in enumerate(['DISRUPTOR_GUN','MARSEC_M4000_MACHINE_GUN','DEVASTATOR_CANNON','MEGAPOL_AUTO_CANNON','MEGAPOL_PLASMA_GUN','MEGAPOL_LASER_SNIPER_GUN','DISRUPTOR_GUN','MARSEC_MINILAUNCHER MINILAUNCHER_'+('HE','HE','IN','AG')[i]+'_MISSILE','TOXIGUN','DEVASTATOR_CANNON'])]+['top 0']
    ev+=[(.1+.07*j+2.1*k,f'attack x{j} a{(j*5+k)%12}') for k in range(7) for j in range(10)]+[(.2+.07*j+2.6*k,f'attack a{j} x{(j*3+k)%10}') for k in range(5) for j in range(12)]+[(5,'throw x9 VORTEX_MINE a5'),(9,'throw x0 MEGAPOL_AP_GRENADE a3')]
    S(g,f'brawl{i}',[(84,0,12,yaw[0],36,12,12),(84,0,12,(yaw[0]+yaw[1])/2,32,17,12),(84,0,12,yaw[1],36,14,12)],14,ev,follow='pin',stills=12); g.stop()
def dog(port=18080):
    g=Game('easy',port); f='HAWK_AIR_WARRIOR RETALIATOR ANNIHILATOR VALKYRIE_INTERCEPTOR HAWK_AIR_WARRIOR ANNIHILATOR'.split(); gun='PROPHET_MISSILE_ARRAY MEDIUM_DISRUPTOR_BEAM HEAVY_DISRUPTOR_BEAM RENDOR_PLASMA_GUN LINEAGE_PLASMA_CANNON DISRUPTOR_MULTI-BOMB_LAUNCHER'.split(); u='ALIEN_BATTLESHIP ALIEN_ESCORT ALIEN_BOMBER ALIEN_FAST_ATTACK_SHIP ALIEN_ASSAULT_SHIP ALIEN_ESCORT'.split()
    def ev(x,y): return ['clear']+[f'spawn h{i} {t} x {x-6+i*2.4:.1f} {y+8+i%2*2} {11+i%3} 0 bare {gun[i]} {gun[i]} loaded' for i,t in enumerate(f)]+[f'spawn e{i} {t} a {x-6+i*2.4:.1f} {y-6-i%2*3} {11+i%3} 180' for i,t in enumerate(u)]+[f'health h{i} 90000' for i in range(6)]+[f'health e{i} {90000 if i in(0,1) else 700}' for i in range(6)]+[f'high {a}{i}' for a in 'he' for i in range(6)]+[(.05*i,f'attack h{i} e{i}') for i in range(6)]+[(.05*i,f'attack e{i} h{(i+1)%6}') for i in range(6)]+[(4.5,'attack h4 e0'),(4.5,'attack h3 e1'),(5,'attack h5 e0'),(8,'attack h2 e1')]
    S(g,'dog0',[(0,0,0,30,24,13,16.6),(0,0,0,80,28,9,16.7),(0,0,0,130,24,13,16.8)],14,QUIET3+ev(62,62),follow='e0',warm=1300,stills=12,always=1)
    S(g,'dog1',[(0,0,0,220,26,14,9.4),(0,0,0,160,22,10,9.6)],14,ev(84,56),follow='h1',warm=100,stills=12)
    S(g,'dog2',[(-20,-120,44,0,6,2300,15.8),(30,-100,34,0,4,2300,15.9)],14,ev(62,62),follow='h0',swing=2,fly=1,aim='e0',warm=100,stills=12)
    S(g,'dog3',[(0,0,0,300,24,12,20.4),(0,0,0,250,28,15,20.6)],14,ev(70,48),follow='e1',warm=100,stills=12)
    g.stop()
if __name__=='__main__':
    if sess in('studio','fit'): studio()
    elif sess=='live':
        with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i:live(i,18050+i),range(4)))
    else: {'craft':craft,'guns':guns,'fly':fly,'scout':scout,'glm':glm,'dog':dog,'brawl':lambda:[brawl(i) for i in range(4)]}[sess]()

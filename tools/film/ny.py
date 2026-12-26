# ny.py SESSION [preview|hd] [shot...]: new shots for the New Year trailer. Clips are called y-*.
import sys; sys.path.insert(0,'.amp/in'); from battles import *; import st1
W['office']='battle 48 42.5'; W['water']='battle 41 70'; W['rescue']='battle 76 76'; W['ware']='battle 107 50'
A=sys.argv[1:]; pre='preview' in A; hd='hd' in A; A=[a for a in A if a not in('preview','hd')]; sess=A[0]; only=A[1:]
g=None
def S(name,keys,sec,ev=(),**k):
    if only and name not in only and not k.get('always'): return
    k.pop('always',None); n=k.pop('stills',8); g.shoot('y-'+name,keys,sec,[e if isinstance(e,tuple) else (-1,e) for e in ev],preview=n if pre else 0,size=(1920,1080) if hd else (3840,2160),**k)
def log(): print('\n'.join(l for l in open(g.log,errors='replace').read().splitlines() if 'film: n' in l or 'lost' in l or 'no 3D' in l or 'unavailable' in l)[-1500:])
T=['traffic 300','gate 0 12 12 12','gate 1 128 12 12','gate 2 128 128 12']
def foot(t0,n,step=.3,x=647,y=3485): return [(t0+step*i,f'ruin 200 {x+260*(1 if i%2 else -1)} {y+(i%3-1)*60} {40+16*(i%5)} {x} {y} {40+16*(i%5)}') for i in range(n)]
def dust(t0,n,step=.1,x=40.2,y=128.9,per=11):
    """The game's own collapse smoke, thick at the foot and rolling outwards as the tower comes down."""
    import math,random; r=random.Random(3); e=[]
    for i in range(n):
        u=i/n
        for k in range(per):
            a=r.random()*6.28; ring=k<per*.55; d=(.5+5.5*u**.8)*r.uniform(.75,1.1) if ring else (.3+3.2*u)*r.random()**.5
            z=1.1+r.random()*(.5+.9*u) if ring else 1.2+r.random()*(1.4+4.2*math.sin(min(1,u*1.5)*3.14159)**2)
            e.append((t0+step*i+r.random()*step,f'blast DOODAD_5_SMOKE_EXPLOSION {x+d*math.cos(a):.2f} {y+d*math.sin(a):.2f} {z:.2f}'))
    return e
def ruins():
    global g; g=Game('easy',port=18301)
    S('dead1',[(420,4700,210,102,0,2100,7.2),(560,4330,170,95,-6,2100,7.4)],10,T,warm=1500,always=1,fly=1,rate=100,stills=4)
    S('dead2',[(420,3950,60,130,-5,2300,7.0),(300,3850,120,150,-2,2300,7.1)],9,fly=1,stills=4)
    S('dead3',[(1700,4000,60,14,-6,2100,7.2),(1720,3800,190,22,0,2100,7.4)],8,fly=1,stills=4)
    S('rise',[(3800,2560,190,28,1,2100,8.3),(3600,2200,280,16,8,2100,8.6),(3300,1750,560,4,19,2100,9.2)],12,fly=1,stills=8)
    S('low',[(1900,4350,260,104,6,2100,16.7),(1750,3800,250,98,4,2100,16.8),(1650,3300,360,90,9,2100,17)],10,fly=1,stills=8)
    # ours clear a way through the dead city
    H=[f'spawn h{i} {t} x {36+i*4} {113+i%2*2} {9+i%2} 180 bare {w} {w} loaded' for i,(t,w) in enumerate([('ANNIHILATOR','DISRUPTOR_MULTI-BOMB_LAUNCHER'),('RETALIATOR','MEDIUM_DISRUPTOR_BEAM'),('HAWK_AIR_WARRIOR','PROPHET_MISSILE_ARRAY'),('ANNIHILATOR','HEAVY_DISRUPTOR_BEAM')])]+[f'high h{i}' for i in range(4)]+[f'stop h{i}' for i in range(4)]
    F=[(.2+1.1*k+.1*i,f'fireat h{i} {480+i*150+(k%3)*70} {3560+(k*83+i*120)%420} {60+(k*37)%90}') for k in range(7) for i in range(4)]
    S('strafe1',[(520,2800,250,262,15,2300,16.8),(760,2860,215,284,12,2300,16.9)],8,['clear']+H+F,fly=1,warm=40)
    S('strafe2',[(1150,4100,280,66,8,2100,16.9),(900,4050,300,80,9,2100,17)],8,['clear']+H+F,fly=1,warm=40)
    S('strafe3',[(600,3500,40,40,24,3.2,16.9),(660,3560,40,80,20,4.2,17)],8,['clear']+H+F,warm=40)
    # the CN Tower: hit at the foot until it goes
    log(); g.stop()
def tower2():
    global g; g=Game('easy',port=18303)
    k=dict(fly=1,rate=lambda t:144 if t<1.4 else 100); ev=foot(1.0,6)+dust(1.3,66)
    S('tower1',[(1080,3985,60,49,-17,2050,17.1),(1050,3955,70,49,-14,2050,17.1),(960,3850,90,49,-2,2050,17.2)],8.5,T+ev,warm=1500,always=1,**k)
def tower3():
    global g; g=Game('easy',port=18304)
    k=dict(fly=1,rate=lambda t:144 if t<1.4 else 100); ev=foot(1.0,6)+dust(1.3,66)
    S('tower2',[(735,4190,120,86,-9,2300,17.2),(720,4130,130,87,-7,2300,17.2),(700,4040,150,88,2,2300,17.3)],8.5,T+ev,warm=1500,**k)
    log(); g.stop()
def face():
    global g; g=st1.stage('office',18305); x,y,z=g.at; X,Y=x+12,y+12; O=288; H='X-COM_AGENT_HUMAN'
    for i,(f,suit,tint) in enumerate([(1,'xcom',0),(3,'megapol',0),(4,'none',0)]):
        S(f'face{i}',[(O,O,12.9,90,3,120,12),(O,O,14.8,90,5,205,12)],7.5,[f'stage {x} {y} {z} .4 {tint}',f'top {z+2}',f'pose p {H} {X} {Y} suit={suit} face={f} facing=212 spin=-6 item=DEVASTATOR_CANNON'],stills=4)
    log(); g.stop()
def police():
    """The police station from the ground up, one floor at a time. The layout is new every run, so aim at the middle of it."""
    global g; import re
    for i in range(3):
        g=start('police',18306+i,aliens='SKELETOID 8 ANTHROPOD 4')
        ev=[(-1,f'cast {c}{j} {t} {j}') for c,t in(('x','xcom'),('a','alien')) for j in range(6)]+[(-1,'units')]
        g.shoot('y-pol-units',[(0,0,0,45,30,3,12)]*2,.1,ev,follow='pin',preview=1)
        L=open(g.log,errors='replace').read(); U=[tuple(map(float,m)) for m in re.findall(r'film: unit \S+ \S+ \S+ (\S+) (\S+) (\S+)',L)]
        a=[float(v) for v in re.findall(r'film: cast a0 = \S+ \S+ (\S+) (\S+) (\S+)',L)[-1]]
        cx,cy=[(min(u[k] for u in U)+max(u[k] for u in U))/2 for k in(0,1)]; dx,dy=(cx-a[0])*24,(cy-a[1])*24; top=max(int(u[2]) for u in U)+2
        w=max(max(u[k] for u in U)-min(u[k] for u in U) for k in(0,1)); z=2.3*40/max(w,30); print(i,'middle',cx,cy,'width',w,'floors',top,'a0',a)
        S(f'police{i}',[(dx,dy,-40*a[2]+30,28,34,z,12),(dx,dy,-40*a[2]+90,62,32,z*1.15,12)],4.2,['top 1']+[(.35+min(.5,2.2/top)*j,f'top {j+2}') for j in range(top)],follow='pin',stills=8); g.stop()
def look():
    global g; g=Game('easy',port=18302)
    c=[(900,4650,110,83,2,2100,17),(760,4350,60,88,-6,2100,17),(1350,3750,50,20,-14,2100,17.1),(1000,3900,30,48,-22,2100,17.2),(300,4200,80,122,-6,2100,7.4),(1700,3900,120,18,0,2100,17.2),(600,3950,200,92,4,2600,17),(1200,3300,260,-15,6,2100,7.6)]
    g.grid('y-look1',c,T,warm=1200,fly=1)
    c=[(500,4200,120,95,4,2100,16.8),(1300,3950,90,70,-2,2100,16.8),(2400,3700,120,80,3,2100,8),(-250,3300,100,170,0,2100,16.9),(-300,1600,90,180,-4,2100,8.2),(1600,3500,40,90,-10,2600,17),(1600,-250,90,270,2,2100,9),(3600,1600,100,0,2,2100,16.9)]
    g.grid('y-look2',c,[],fly=1); log(); g.stop()
if __name__=='__main__': globals()[sess]()

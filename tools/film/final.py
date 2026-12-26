# final.py [4k|sheet]: the five-minute film. 64 s of opening under the original radio, then 94.4 bars of score.
import sys,os,subprocess,wave; sys.path.insert(0,'.amp/in'); import edit,numpy as np; from edit import *; from precut import S as P,title,M
B=2.5; G='gold'
def V(clip,bars,off=0.,**k): return dict(clip=clip,len=bars*B,off=off,**{'grade':G,**k})
def C(bars,big,small=None,size=170,tr=26,**k): return dict(len=bars*B,card=title(big,small,size,tr),**k)
PASS=['BASE COLOUR','SURFACE NORMALS','AMBIENT OCCLUSION','BOUNCED LIGHT','GLOW','FINAL FRAME']
def passes(im,t,n,o):
    i=min(5,int(t/1.25)); k='p%d'%i
    if k not in edit._w: edit._w[k]=layer([(PASS[i],FB,92,9,94,832,255),('RENDER PASS %d OF 6'%(i+1) if i<5 else 'ALL OF IT, EVERY FRAME',FL,33,3,98,934,215)],(80,826,1500,1000)); edit._w[k]+=(glow(edit._w[k][0],20),)
    a,at,g=edit._w[k]; y0,y1,x1=round(812*edit.U),round(996*edit.U),round(900*edit.U); r=im[y0:y1,:x1]; r[:]=(r*(1-.86*np.clip((x1-np.arange(x1))/(x1*.35),0,1))[None,:,None]).astype('u1'); lay(im,a,at,1)
CRED=[('OPENAPOC',FB,120,34,None,250,255),('LIVE 3D',FL,44,14,None,392,215)]+[(s,FL,29,1,None,560+46*i,190) for i,s in enumerate(['All footage rendered by the game. Scenes staged for the camera; titles and colour added in editing.','Ruins: City of Toronto 3D Massing. Contains information licensed under the Open Government Licence – Toronto.','Roads and rails © OpenStreetMap contributors, ODbL.','Opening audio: X-COM: Apocalypse (1997), MicroProse / Mythos Games.'])]
W0=dict(years=1)
S=P[:8]+[C(2,'MEGA-PRIMUS','THE CITY, REBUILT',220,42,**{'out':1.2}),
 V('r1',2,fade=(1.2,0)),V('r2',2),V('k1',3,.1,grade='std',cap='ONE CONTINUOUS WORLD',sub='FROM ORBIT TO THE ROOFTOPS'),C(1,'YOU REMEMBER IT','LIKE THIS',150,24,**{'out':.1}),
 V('x1',2,.6,wipe=dict(at=1.2,dur=2.),kick=.8),V('k2',2,1.5,kick=.4,cap='EVERY DISTRICT IN 3D'),
 V('c1',1.5,1,grade='std',kick=.4,cap='LIVING STREETS',sub='EVERY CAR IS PART OF THE SIMULATION'),V('c3',1,grade='std'),V('c4',1.5,.8,kick=.4,cap='THE SPACEPORT'),V('c5',1,.1),
 V('d1',3,grade='std',kick=.5,cap='DAY INTO NIGHT'),V('k3',2,1.2,grade='night'),
 C(1,'OUTSIDE THE WALLS',None,150,28),V('t1',2,cap='TORONTO, 2084',sub="RUINS BUILT FROM THE REAL CITY'S 3D SURVEY",fade=(.5,0)),V('k4',2,1.2),V('t3',1,grade='std'),V('t5',2,cap='THE CN TOWER'),V('f1',2,0),
 *[V(c,1,o,grade='std',kick=.7,cap=n,sub=f'CITY {i} OF 5') for i,(c,o,n) in enumerate([('m2',.6,'NOVICE'),('r3',2.2,'EASY'),('m3',.6,'MEDIUM'),('m4',.6,'HARD'),('m5',.6,'SUPERHUMAN')],1)],
 C(1,'THEN THEY CAME',None,170,30,**{'out':.1}),
 V('g1',2,.2,kick=1,cap='THE GATES OPEN'),V('u1',1,0,kick=.3),V('u3',1,0,grade='night'),V('x2',2.5,.1,grade='night',kick=.8,wipe=dict(at=.9,dur=2.)),
 *[V(f'v{i}',.5,.6,kick=.6,cap=n,y=870) for i,n in enumerate(['VALKYRIE','HAWK','RETALIATOR','ANNIHILATOR','EXPLORER'],1)],
 V('i1',1.5,1,kick=.4),V('w1',3,0,kick=.6),V('w2',1.5,.5,kick=.4),V('w3',1,.3,kick=.5),V('w4',3,0,kick=.6),V('z1',2,.1,kick=.8,cap='REAL DESTRUCTION',sub='BUILDINGS COME APART PIECE BY PIECE'),
 V('a1',2,grade='alien',cap='THE ALIEN DIMENSION',fade=(.4,0)),V('a2',1,.8,grade='alien'),V('a3',1,.8,grade='alien'),
 V('x3',2,0,grade='battle',kick=1,wipe=dict(at=.8,dur=1.7)),V('b2',1.5,.5,grade='battle',kick=.5,cap='THE BATTLESCAPE'),V('b6',1.5,1,grade='battle',kick=.3),V('b7',1.5,1,grade='battle',kick=.5,cap='INSIDE THE UFO'),V('b1',1,1,grade='battle',kick=.3),V('b5',1.5,1,grade='battle',kick=.5),V('b8',1,1,grade='battle',kick=.3),V('b4',1,1,grade='battle',kick=.4),V('b0',2,.4,grade='battle',kick=.5),V('b9',2,.4,grade='battle',kick=.5),
 V('p1',3,grade='std',vig=0,kick=.8,over=passes),V('n3',2,.2,grade='std',vig=0,kick=.6,cap='THE GAME ITSELF',sub='WITH THE INTERFACE YOU PLAY WITH',y=700),
 *[V(c,.25,o,grade=g,kick=.8) for c,o,g in(('q2',.3,G),('w3',.5,G),('u1',1,G),('b9',3.9,'battle'),('o5',2,'std'),('d2',1,'night'),('w4',5,G),('b0',3.4,'battle'))],
 V('f1',3,2.8,speed=.92,kick=1.2,dim=.72,fade=(0,1.6),card=title('MEGA-PRIMUS','OPENAPOC  LIVE 3D',250,54),**{'in':.35,'out':1.4}),dict(len=11,card=CRED,**{'in':.4,'out':2.2})]
def mix(out):
    R=48000; w=wave.open('/tmp/intro5.wav'); a=np.frombuffer(w.readframes(1<<30),'<i2').reshape(-1,2)/32768.; a=a[:64*R]; a[-int(.02*R):]*=np.linspace(1,0,int(.02*R))[:,None]
    m=np.load(edit.REEL+'/score5.npy'); x=np.zeros((300*R,2),'f4'); x[:len(a)]=a; x[64*R:64*R+len(m)]+=m[:236*R]*.74
    from scipy.signal import resample_poly; from math import gcd; cache={}; fx=np.zeros_like(x); t=0; used=0
    def snd(n):
        if n not in cache:
            q=wave.open(f'{edit.REEL}/snd/{n}.wav'); d=np.frombuffer(q.readframes(1<<30),'<i2' if q.getsampwidth()==2 else 'u1').astype('f4'); d=d/32768 if q.getsampwidth()==2 else d/128-1; d=d.reshape(-1,q.getnchannels()).mean(1); g=gcd(R,q.getframerate()); cache[n]=resample_poly(d,R//g,q.getframerate()//g).astype('f4')
        return cache[n]
    for i,s in enumerate(S):
        c=s.get('clip'); f=f'{edit.REEL}/{c}.snd'
        if i>=8 and c and os.path.exists(f):
            bus=np.zeros((int((s['len']+.5)*R),2),'f4'); last={}
            for l in open(f):
                k,g,n=l.split(); u=(int(k)/60-s['off'])/s.get('speed',1)
                if 0<=u<s['len'] and u-last.get(n,-9)>.045: # the same sound twice in one instant only gets louder
                    last[n]=u; d=snd(n); p=int(u*R); d=d[:len(bus)-p]; pan=np.sin(u*9+hash(n)%7)*.35; bus[p:p+len(d)]+=d[:,None]*float(g)*np.array([1-pan,1+pan]); used+=1
            z=int(.5*R); bus[-z:]*=np.linspace(1,0,z)[:,None]; p=int(t*R); bus=np.tanh(bus*.8)[:len(fx)-p]; fx[p:p+len(bus)]+=bus
        t+=s['len']
    sw=int(1.8*R); n_=np.random.default_rng(1).normal(size=(sw,2)); n_=np.cumsum(n_-n_.mean(0),0); n_-=np.linspace(0,1,sw)[:,None]*n_[-1]; n_/=np.abs(n_).max(); x[64*R-sw:64*R]+=n_*(np.linspace(0,1,sw)**3)[:,None]*.35
    x+=fx*.2; x=np.tanh(x*1.05)/np.tanh(1.05); x*=.93/np.abs(x).max(); w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); print('mixed',used,'game sounds')
if __name__=='__main__':
    print('length',sum(s['len'] for s in S),len(S),'shots'); four='4k' in sys.argv
    subprocess.run([FF,'-y','-loglevel','error','-ss','21','-t','64','-i',HERE+'/fmv/intro.wav','-af','aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-17,aresample=48000','-c:a','pcm_s16le','/tmp/intro5.wav'],check=True)
    mix(edit.REEL+'/mix5.wav')
    if 'mix' not in sys.argv: edit.build(S,edit.REEL+'/mix5.wav',edit.REEL+('/film-4k.mp4' if four else '/film-1080.mp4'),2160 if four else 1080,60 if four else 30,workers=8 if four else 10,only=[i for i,q in enumerate(S) if q.get('clip') in sys.argv] or None)

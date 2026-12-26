# newyear.py [mix|4k] [clip...]: the New Year trailer, 151 s, cut to the score "Mega-Primus" (cue times in seconds).
import sys,os,subprocess,wave; sys.path.insert(0,'.amp/in'); import edit,numpy as np; from edit import *; from precut import title
SC='/Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/artifacts/score-v2/'; OUT='/Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/artifacts/'
G='gold'; N='night'; B='battle'; BAR=1.66668
S=[]; now=0.
def V(until,clip=None,off=0.,grade='std',**k):
    global now
    d=dict(len=until-now,**k)
    if clip: d.update(clip=clip,off=off,grade=grade)
    S.append(d); now=until
def mono_card(lines): return lines
# STATIC: radio voices over the dead city
V(6.667,'y-dead1',.8,'feed',fade=(1.3,0)); V(13.333,'y-dead3',.6,'std',cap='TORONTO, 2084')
V(16.667,card=title('ONE CITY','STILL STANDS',170,34),**{'in':.3,'out':.5}); V(20.,'y-low',0.,'std',fade=(.4,.5))
# REVEAL
V(26.667,'y-rise',3.6,G,kick=.35); V(30.,'k1',3.,'std'); V(33.333,'y-low',5.6,G)
V(38.333,'x1',.6,G,wipe=dict(at=1.3,dur=2.)); V(40.,'c4',1.,G)
# FLYOVER
V(42.222,'v3',.2,G,kick=.4); V(44.444,'c1',1.5,'std'); V(46.667,'d-f-chase',5.,'std',kick=.3); V(48.889,'d-t13',1.5,'std'); V(51.111,'k2',2.,G,kick=.3); V(53.333,'c5',1.2,G)
V(57.778,'d1',2.2,'std',kick=.3); V(60.,'d-n13',8.,N); V(62.222,'k3',3.,N); V(64.444,'d-n20',2.4,N,kick=.3); V(66.667,'d-t1',6.6,G)
# SURGE
V(68.801,'g1',.4,G,kick=.6); V(70.777,'u1',1.4,G,kick=.4); V(72.617,'u3',.3,N,kick=.5); V(73.918,'d-v-ALIEN_BATTLESHIP',2.5,G,kick=.5); V(74.338)
# CITY FIGHT
V(77.672,'d-dog2',9.9,'std',kick=1.); V(81.005,'y-strafe1',1.,G,kick=.6); V(84.338,'d-dog1',3.9,'std',kick=.6); V(87.672,'y-tower2',1.,G,kick=.7,speed=1.35); V(89.338,'w3',.4,G,kick=.6); V(91.005,'d-dog0',3.35,'std',kick=.6); V(94.338,'w4',3.6,G,kick=.4)
# BATTLE
V(97.672,'b2',.15,B,kick=.9); V(99.338,'d-brawl1',.1,B,kick=.7); V(101.005,'d-brawl2',.1,B,kick=.5); V(104.338,'y-police0',.05,B,kick=.7); V(105.171,'d-l-MARSEC_HEAVY_LAUNCHER',1.2,B,kick=.6); V(106.005,'d-l-DEVASTATOR_CANNON',1.,B,kick=.5); V(106.838,'b8',1.5,B,kick=.5); V(107.255,'d-l-INCENDIARY_GRENADE',3.,B,kick=.6); V(107.672,'d-l-VORTEX_MINE',2.,B,kick=.6)
# BREATH
V(114.338,'y-face1',.4,'std',fade=(.5,.5))
# FINALE
V(117.672,'f1',1.5,G,kick=1.); V(121.005,'w1',.4,G,kick=.6); V(122.672,'a1',1.,'alien',kick=.5); V(124.338,'a3',.6,'alien',kick=.4); V(127.672,'d-f-ruins',8.,'std',kick=.5)
V(131.005,'z1',.1,G,kick=1.); V(132.671,'b7',1.2,B,kick=.5); V(134.338,'d-shield',4.3,G,kick=.5)
for i,m in enumerate(['m2','m3','m4','m5']): V(134.338+.8333*(i+1),m,.8,'std',kick=.5)
for i,(c,o,g) in enumerate([('d-dog2',7.3,'std'),('b2',1.8,B),('y-strafe1',5.,G),('u1',3.4,G),('d-brawl2',1.5,B),('d-f-chase',2.,G),('d-crash',1.15,G),('y-tower2',3.4,G)]): V(137.672+.41662*(i+1),c,o,g,kick=.7)
# TITLE
END=[('MEGA-PRIMUS',FB,250,54,None,330,255),('OPENAPOC   LIVE 3D',FL,46,14,None,640,230)]
def credits(im,t,n,o):
    if 'cr' not in edit._w: edit._w['cr']=layer([(s,FL,32,1,None,840+46*i,255) for i,s in enumerate(['All footage rendered by the game. Scenes staged for the camera.','Ruins: City of Toronto 3D Massing. Contains information licensed under the Open Government Licence – Toronto.','Roads and rails © OpenStreetMap contributors, ODbL.'])],(0,830,1920,985))
    a,at=edit._w['cr']; lay(im,a,at,ss(2.4,3.,t)*(1-ss(n-1.2,n-.3,t)))
V(151.005,'f1',4.6,G,speed=.55,dim=.42,kick=1.2,fade=(0,1.6),card=END,over=credits,**{'in':.05,'out':1.5})
def rd(p):
    import soundfile as sf; d,r=sf.read(p,dtype='float32',always_2d=True); assert r==48000,r; return d if d.shape[1]==2 else np.repeat(d,2,1)
def mix(out,sounds=True):
    R=48000; m=rd(SC+'mega-primus-master.wav'); x=np.zeros_like(m)
    if not sounds: x=m
    else:
        subprocess.run([FF,'-y','-loglevel','error','-ss','21','-t','30','-i',HERE+'/fmv/intro.wav','-af','aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-19,aresample=48000','-c:a','pcm_s16le','/tmp/ny-radio.wav'],check=True)
        a=rd('/tmp/ny-radio.wav')[:int(19.6*R)].copy(); f=int(1.2*R); a[:f]*=np.linspace(0,1,f)[:,None]; a[-f:]*=np.linspace(1,0,f)[:,None]
        from scipy.signal import resample_poly; from math import gcd; cache={}; fx=np.zeros_like(m); t=0.; used=0
        def snd(n):
            if n not in cache:
                q=wave.open(f'{edit.REEL}/snd/{n}.wav'); w=q.getsampwidth(); d=np.frombuffer(q.readframes(1<<30),'<i2' if w==2 else 'u1').astype('f4'); d=d/32768 if w==2 else d/128-1; d=d.reshape(-1,q.getnchannels()).mean(1); g=gcd(R,q.getframerate()); cache[n]=resample_poly(d,R//g,q.getframerate()//g).astype('f4')
            return cache[n]
        for s in S:
            c=s.get('clip'); f=f'{edit.REEL}/{c}.snd'
            if c and t>20 and t<141 and os.path.exists(f):
                bus=np.zeros((int((s['len']+.4)*R),2),'f4'); last={}
                for l in open(f):
                    k,g,n=l.split(); u=(int(k)/60-s['off'])/s.get('speed',1)
                    if 0<=u<s['len'] and u-last.get(n,-9)>.06 and used<4000:
                        last[n]=u; d=snd(n); p=int(u*R); d=d[:len(bus)-p]; pan=np.sin(u*9+len(n))*.35; bus[p:p+len(d)]+=d[:,None]*float(g)*np.array([1-pan,1+pan]); used+=1
                z=int(.4*R); bus[-z:]*=np.linspace(1,0,z)[:,None]; p=int(t*R); bus=np.tanh(bus*.8)[:len(fx)-p]; fx[p:p+len(bus)]+=bus
            t+=s['len']
        x=m*.8+fx*.11; x[:len(a)]+=a*.7; print('mixed',used,'game sounds, fx peak',float(np.abs(fx).max()))
        k=np.abs(x).max(); n=int((np.abs(x)>.8).sum()); x=np.where(np.abs(x)>.8,np.sign(x)*(.8+.08*np.tanh((np.abs(x)-.8)/.08)),x); print('samples rounded off',n); print('peak',k,float(np.abs(x).max()))
    import soundfile as sf; sf.write(out,x[:int(now*R)],R,subtype='PCM_24')
if __name__=='__main__':
    four='4k' in sys.argv; print('length',round(now,3),len(S),'shots'); assert abs(sum(s['len'] for s in S)-151.005)<.01
    for s in S:
        if s.get('clip') and not os.path.exists(f"{edit.REEL}/{s['clip']}.mov"): print('missing',s['clip'])
    mix(edit.REEL+'/ny-mix.wav'); mix(edit.REEL+'/ny-score.wav',False)
    if 'mix' not in sys.argv: edit.build(S,edit.REEL+'/ny-mix.wav',OUT+('new-year-trailer-4k60.mp4' if four else 'new-year-trailer-1080p.mp4'),2160 if four else 1080,60 if four else 30,workers=6,only=[i for i,q in enumerate(S) if q.get('clip') in sys.argv] or None)

# The film's score: 96 bpm, 94.4 bars of 2.5 s, written to the cut in final.py. All synthesised here.
import sys,re; src=open('.amp/in/score.py').read(); src=src[:src.index('# I. The dead city')].replace('N=int(R*(22*BAR+4))','N=int(R*(94.4*BAR+5))'); exec(src)
from functools import lru_cache
S16=B/4
def lead(m,s,bright=2100):
    t=T(s); v=1+.004*np.sin(2*np.pi*5.4*t)*np.minimum(1,t/.4); x=sum(saw(f(m+d),t+np.cumsum(v-1)/R,rng.random()) for d in(-.08,0,.07))/3; return lp(x,bright)*np.minimum(1,t/.05)*np.minimum(1,(s-t)/.25)
@lru_cache(None)
def pluck(m,c=2600,d=.07): t=T(S16*2.4); return lp(saw(f(m),t,.2)+saw(f(m+.07),t),c)*np.minimum(1,t/.005)*np.exp(-t/d)
@lru_cache(None)
def bassn(m,c=650): t=T(S16*.95); return lp(saw(f(m),t)+saw(f(m+.08),t),c)*np.exp(-t/.09)
def snare(s=.5): t=T(s); return np.tanh(2*(np.sin(2*np.pi*185*t)*np.exp(-t/.06)*.7+lp(rng.normal(size=len(t)),1200,2,'high')*np.exp(-t/.11)*.8))
def crash(s=3.): t=T(s); return lp(rng.normal(size=(len(t),2)),4200,2,'high')*np.exp(-t/.8)[:,None]*.5
def rev(s): return riser(s)
ch=[(26,[50,53,57,62]),(22,[46,50,53,58]),(29,[53,57,60,65]),(24,[48,52,55,60])]
ch2=[(26,[50,53,57,62]),(26,[50,53,58,62]),(22,[46,50,53,58]),(21,[45,49,52,57])]
# 0 title
put(boom(4,110,27),0,.92,0,.7); put(braam(26,6),0,.6,0,.7); put(crash(),0,.3); put(pad([50,57,62,65,69],5.2,.05,3,1300),0,.45,0,.6)
for i,m in enumerate([74,77,81]): put(bell(m,4),1.25+i*1.25,.10,0,1)
# 2-9 dawn
for i in range(0,4):
    r,c=ch[i]; put(pad([r+12]+c,5.6,1.,1.4,700+260*i),b(2+2*i),.62,0,.5)
for i,m in enumerate([74,77,76,69,74,77,81,79,82,81,77,76,77,79]): put(bell(m),b(2+i*.5)+.6,.085,(-1)**i*.35,.9)
for n in range(6,9):
    put(boom(1.4,80,34),b(n),.5,0,.4)
    for k in range(16): put(tick(),b(n)+k*S16,.05+.05*(k%4==0)+.02*(n-6),.5*(-1)**k,.15); put(pluck(ch[(n-6)%4][1][k%4]+12,1400),b(n)+k*S16,.05+.02*(n-6),(-.4,.4)[k%2],.4)
put(whoosh(2.4),b(6)-1.2,.35); put(riser(BAR*.97),b(9),.6); put(pad([50,53,57],BAR,.05,.1,1600),b(9),.25)
def groove(n,r,c,drums=1.,arp=.15,bass=.26,padg=.45,hit=0,double=0,cut=2600,up=0,snr=0):
    r+=up; c=tuple(m+up for m in c)
    put(boom(2.2 if hit else 1.2),b(n),(.95 if hit else .66)*min(1,drums+.2),0,.35)
    put(pad([m+12 for m in c]+[c[0]],BAR+.4,.05,.4,2300),b(n),padg,0,.4)
    if hit: put(braam(r),b(n),.5*hit,0,.35); put(crash(2),b(n),.16*hit)
    for k in range(16):
        if bass: put(bassn(r+12),b(n)+k*S16,bass,0,.05)
        if arp: put(pluck([c[0],c[2],c[3],c[2],c[1],c[2],c[3],c[2]][k%8]+12,cut),b(n)+k*S16,arp,(-.45,.45)[k%2],.35)
        if arp and double: put(pluck([c[3],c[2],c[1],c[2]][k%4]+24,cut+900,.05),b(n)+k*S16,arp*.5*double,(.6,-.6)[k%2],.4)
    if drums:
        P=((0,62,1),(3,62,.5),(6,74,.7),(8,62,.9),(11,82,.5),(12,74,.7),(14,82,.55),(15,82,.6))
        if double: P+=((2,90,.35),(5,90,.35),(7,82,.45),(10,90,.4),(13,90,.45))
        for k,p,g in P: put(taiko(p),b(n)+k*S16,.5*g*drums,.3 if p>70 else -.15,.35)
        for k in range(8): put(tick(7000),b(n)+k*B/2+B/4,.13*drums,.3,.1)
        if snr: put(snare(),b(n)+B,.34*snr,.05,.3); put(snare(),b(n)+3*B,.38*snr,-.05,.3)
def melody(L_,g=.27,up=0,br=2100):
    for n,m,l in L_: put(lead(m-12+up,l*B+.3,br),b(n),g,0,.6)
M1=[(0,74,2),(.5,77,1),(.75,76,1),(1,74,2),(1.5,70,2),(2,72,2),(2.5,77,1),(2.75,81,1),(3,79,2),(3.5,76,2)]
M2=[(0,82,3),(.75,81,1),(1,81,4),(2,77,2),(2.5,79,2),(3,76,4)]
at=lambda s,M: [(s+n,m,l) for n,m,l in M]
# 10-24 the city
for n in range(10,24):
    r,c=ch[(n-10)%4]; q=n>=20
    groove(n,r,c,drums=.35 if q else 1,arp=.10 if q else .14,bass=.16 if q else .26,padg=.5,hit=1 if n in(10,14,18) else 0,cut=1500 if q else 2600)
melody(at(12,M1),.22); melody(at(16,M2),.24); melody([(20,74,4),(21,70,4),(22,72,4),(23,76,3)],.16,0,1200)
# 24-34 outside the walls
put(boom(4,90,27),b(24),1.,0,.7); put(whoosh(2.),b(24)-1,.4)
for i,n in enumerate(range(24,34,2)): r,c=ch2[i%4]; put(pad([r+12]+c,5.8,1.,1.6,620),b(n),.72,0,.6)
for n,m in((25,74),(25.5,69),(26,70),(26.75,69),(27,65),(28,67),(28.5,70),(29,74),(29.75,73),(30,74),(30.5,77),(31,81),(31.75,79),(32,77),(32.5,76),(33,73)): put(bell(m,4),b(n),.13,(-1)**int(n*2)*.25,1.)
melody([(28,62,4),(29,65,4),(30,70,4),(31,69,4),(32,69,4),(33,73,3.6)],.2,0,1100)
for n in(26,28,30,32,33): put(boom(2,75,30),b(n),.55,0,.6)
# 34-39 five cities: one hit each
for i in range(5):
    n=34+i; up=[0,1,3,5,7][i]; put(boom(1.4,110,36),b(n),.9,0,.3); put(braam(26+up,2.2),b(n),.42,0,.35); put(crash(1.6),b(n),.14); put(pad([m+up for m in(50,53,57,62)],BAR+.2,.03,.3,1200+350*i),b(n),.5,0,.4)
    for k in range(16):
        if k%2==0 or i>1: put(taiko(92 if k%4 else 70,.4),b(n)+k*S16,.12+.045*i+.1*(k%4==0),(-.3,.3)[k%2],.2)
        put(pluck((62,65,69,74)[k%4]+up,1500+400*i),b(n)+k*S16,.07+.02*i,(-.4,.4)[k%2],.3)
# 39 they came
put(riser(BAR*.93),b(39),.65); put(boom(3,70,26),b(39),.8,0,.7); put(pad([38,39,50],BAR*.95,.02,.1,500),b(39),.6)
# 40-61 war
for n in range(40,60):
    j=n-40; up=2 if n>=50 else 0; r,c=ch2[j%4]
    groove(n,r,c,drums=1.1,arp=.13,bass=.3,padg=.38,hit=1 if j%2==0 else 0,double=1 if n>=46 else 0,up=up,snr=1 if n>=42 else 0)
melody(at(42,[(0,62,4),(1,65,4),(2,70,4),(3,69,4)]),.25); melody(at(46,M1),.24); melody(at(50,M2),.28,2); melody(at(54,M1),.27,2); melody([(58,84,4),(59,86,2)],.3)
put(whoosh(1.6),b(56)-1.3,.6); put(boom(4,130,26),b(57.75),1.1,0,.7); put(crash(3),b(57.75),.35)
put(riser(1.4),b(59),.4); put(boom(5,60,24),b(59.6),1.1,0,.9)
put(pad([26,38,45,57],5.2,.4,2.5,330),b(59.6),.6,0,.8)
for i,m in enumerate([81,86,88]): put(bell(m,3),b(59.7)+i*.6,.05,(-.5,.5,0)[i],1.)
# 61-65 the alien dimension
put(boom(4,60,24),b(61),.95,0,.9)
for n in range(61,65): put(pad([26,27,38,44,50],BAR+1.2,.6,1.,420+90*(n-61)),b(n),.75,0,.8)
for i,m in enumerate([75,81,74,80,87,75,86,80]): put(bell(m,3.5),b(61+i*.5)+.3,.075,(-1)**i*.6,1.2)
for n in(61,62,63,64):
    for k,g in((0,.7),(3,.35),(8,.55),(11,.3)): put(taiko(52,1.),b(n)+k*S16,.42*g,0,.6)
put(riser(BAR*.95),b(64),.55)
# 65-80 the battlescape: heavier, half time
for n in range(65,80):
    j=n-65; r,c=ch2[j%4]; groove(n,r,c,drums=.9,arp=.10,bass=.33,padg=.3,hit=1 if j in(0,2,5,8,11,13) else 0,double=1 if j>=6 else 0,cut=1900)
    put(snare(.7),b(n)+2*B,.6,0,.45); put(taiko(45,1.2),b(n),.55,0,.3)
    for k in(5,7,13): put(bassn(r+24,1500),b(n)+k*S16,.2,.2,.1)
melody(at(67,[(0,62,2),(.5,61,2),(1,62,4),(2,65,2),(2.5,64,2),(3,57,4)]),.26,0,1600); melody(at(71,M2),.24); melody(at(75,M1),.26); put(riser(BAR),b(79),.45)
# 80-85 proof: the theme in full
for n in range(80,85): r,c=ch[(n-80)%4]; groove(n,r,c,drums=.55,arp=.13,bass=.2,padg=.75,hit=1 if n in(80,83) else 0,cut=3400)
melody(at(80,M2),.32); melody([(n,m-5 if m not in(81,) else 77,l) for n,m,l in at(80,M2)],.16); melody([(84,81,2),(84.5,79,2)],.3)
# 85-87 quick cuts, 87 the end
for k in range(8): put(boom(.7,120,45),b(85)+k*B,.8,0,.2); put(braam(38+[0,1,3,6,7,8,10,11][k],.62),b(85)+k*B,.4)
for k in range(32): put(taiko(90,.4),b(85)+k*S16,.12+.012*k,(-.2,.2)[k%2],.2)
put(riser(BAR*1.95),b(85),.55); put(boom(5,110,25),b(87),1.2,0,.8); put(braam(26,6),b(87),.8,0,.7); put(crash(4),b(87),.4); put(pad([38,50,57,62,65,69],9.5,.05,5,1700),b(87),.62,0,.7)
melody([(87.5,74,2),(88,77,2),(88.5,81,4),(89.5,79,2),(90,74,5)],.2,0,1300)
put(pad([38,50,54,57,62],10.5,1.2,5,900),b(90),.5,0,.8)
for i,m in enumerate([74,78,81,86,81,78,74]): put(bell(m,5),b(90.5)+i*1.25,.09,(-1)**i*.3,1.1)
ir=rng.normal(size=(int(3.2*R),2))*np.exp(-np.arange(int(3.2*R))/R/.75)[:,None]; ir=lp(ir,3800); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
x=lp(L+w*1.1,28,2,'high'); x=np.tanh(x*1.1)*.9; end=int(R*236); x=x[:end]; fade=int(3.5*R); x[-fade:]*=np.linspace(1,0,fade)[:,None]**1.5; x*=.94/np.abs(x).max(); np.save(sys.argv[1],x.astype('f4'))
w=wave.open(sys.argv[1].replace('.npy','.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes())
print(' '.join('%d:%.0f'%(i,20*np.log10(np.sqrt((x[int(i*BAR*R):int((i+1)*BAR*R)]**2).mean())+1e-9)) for i in range(94)))

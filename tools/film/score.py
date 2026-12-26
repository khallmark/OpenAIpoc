# An original trailer score, 96 bpm, 22 bars of 2.5 s. Everything is synthesised here.
import numpy as np,wave,sys
from scipy.signal import butter,sosfilt,fftconvolve
R=48000; BAR=2.5; B=.625; N=int(R*(22*BAR+4)); L=np.zeros((N,2)); rng=np.random.default_rng(7); send=np.zeros((N,2))
def put(x,t,g=1.,pan=0.,wet=.25):
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    i=int(t*R); x=x[:N-i]; L[i:i+len(x)]+=x*g; send[i:i+len(x)]+=x*g*wet
T=lambda s:np.arange(int(s*R))/R
f=lambda m:440*2**((m-69)/12)
def lp(x,c,o=2,k='low'): return sosfilt(butter(o,c,k,fs=R,output='sos'),x,axis=0)
def saw(fr,t,ph=0): return 2*((fr*t+ph)%1)-1
def pad(ms,s,a=.6,r=1.2,cut=900):
    t=T(s); o=np.zeros((len(t),2))
    for m in ms:
        for c in(0,1):
            for d in(-.09,-.03,.04,.1): o[:,c]+=saw(f(m+d*(1+c*.2)),t,rng.random())
    e=np.minimum(1,t/a)*np.minimum(1,(s-t)/r); return lp(o/(len(ms)*4),cut)*e[:,None]
def braam(m,s=2.4):
    t=T(s); o=np.zeros((len(t),2)); 
    for c in(0,1):
        for k,g in((0,1),(12,.7),(7,.45),(24,.22)):
            for d in(-.12,0,.11): o[:,c]+=g*saw(f(m+k+d)*(1+.0015*np.sin(2*np.pi*4.7*t)),t,rng.random())
    o=np.tanh(o*.9); e=np.minimum(1,t/.03)*np.exp(-t/1.0); lo=lp(o,420); hi=lp(o,2400)*np.exp(-t/.35)[:,None]; return (lo+hi*.55)*e[:,None]
def boom(s=2.2,top=95,low=31):
    t=T(s); ph=2*np.pi*np.cumsum(low+(top-low)*np.exp(-t/.07))/R; n=lp(rng.normal(size=len(t)),900)*np.exp(-t/.05); return np.tanh((np.sin(ph)*np.exp(-t/.55)+n*.6)*1.7)
def taiko(p=70,s=.8):
    t=T(s); ph=2*np.pi*np.cumsum(p*(1+.7*np.exp(-t/.03)))/R; return np.tanh(1.6*(np.sin(ph)*np.exp(-t/.17)+lp(rng.normal(size=len(t)),1800)*np.exp(-t/.018)*.9))
def tick(c=5200): t=T(.06); return lp(rng.normal(size=len(t)),c,2,'high')*np.exp(-t/.008)
def riser(s):
    t=T(s); u=t/s; n=rng.normal(size=(len(t),2)); o=np.zeros_like(n); st=2048
    for i in range(0,len(t),st): pass
    a=lp(n,1200,2,'high')*(u**3)[:,None]*.5; ph=2*np.pi*np.cumsum(110*2**(u*2.6))/R; return a+np.stack([np.sin(ph),np.sin(ph*1.01)],1)*(u**2.2)[:,None]*.35
def whoosh(s=1.):
    t=T(s); e=np.sin(np.pi*np.clip(t/s,0,1))**3; return lp(rng.normal(size=(len(t),2)),1500)*e[:,None]
def bell(m,s=3.5):
    t=T(s); return sum(g*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*d) for k,g,d in((1,1,1.1),(2.01,.5,1.8),(3.98,.22,3.2),(6.7,.08,5)))*np.minimum(1,t/.004)
b=lambda n:n*BAR
D=26 # low D
# I. The dead city: drone, a lonely bell, distant booms
put(pad([D+12,D+19,D+24],b(8)+1,3,1.5,380),0,.5); 
for i,m in enumerate([74,77,76,69,74,77,81,79]): put(bell(m),b(.5+i),.10,(-1)**i*.35,.9)
for n in(0,3,8): put(boom(),b(n),.62,0,.5)
for n in(1,): put(whoosh(2.4),b(n)-1.2,.35)
for n in(4,5,6,7):
    put(boom(1.6,80,34),b(n),.75,0,.4); put(braam(D+[0,0,-4,-2][n-4]),b(n),.36,0,.4); put(whoosh(.8),b(n)-.45,.4)
    for k in range(16): put(tick(),b(n)+k*B/4,.10+.07*(k%4==0),.5*(-1)**k,.15)
# II. One city still stands: silence, riser, drop
put(riser(BAR*.98),b(8),.55); put(pad([D+24,D+27,D+31],b(1),1,.05,1600),b(8),.3)
ch=[(D,[50,53,57,62]),(D-4,[46,50,53,58]),(D+3,[53,57,60,65]),(D-2,[48,52,55,60])]
for n in range(9,18):
    r,c=ch[((n-9)//1)%4] if n>10 else ch[0]; r2=r
    put(boom(2.2 if n in(9,11,16) else 1.2),b(n),.95 if n in(9,11,16) else .7,0,.35); put(pad([m+12 for m in c]+[c[0]],BAR+.4,.05,.4,2300),b(n),.5,0,.4)
    if n in(9,11,13,15,16): put(braam(r),b(n),.5,0,.35)
    for k in range(16): # bass pulse and ostinato strings
        t=T(B/4*.95); e=np.exp(-t/.09); put(lp(saw(f(r+12),t)+saw(f(r+12.08),t),650)*e,b(n)+k*B/4,.26,0,.05)
        a=[c[0],c[2],c[3],c[2],c[1],c[2],c[3],c[2]][k%8]+12; put(lp(saw(f(a),t,.2)+saw(f(a+.07),t),2600)*np.minimum(1,t/.006)*np.exp(-t/.07),b(n)+k*B/4,.15,(-.45,.45)[k%2],.35)
    for k,p,g in((0,62,1),(3,62,.5),(6,74,.7),(8,62,.9),(11,82,.5),(12,74,.7),(14,82,.55),(15,82,.6)): put(taiko(p),b(n)+k*B/4,.5*g,.3 if p>70 else -.15,.35)
    for k in range(8): put(tick(7000),b(n)+k*B/2+B/4,.13,.3,.1)
# melody over the five cities
mel=[(11,74,2),(11.5,77,1),(11.75,76,1),(12,74,2),(12.5,70,2),(13,72,2),(13.5,77,1),(13.75,81,1),(14,79,2),(14.5,76,2),(15,82,3),(15.75,81,1),(16,81,4),(17,77,2),(17.5,76,2)]
for n,m,l in mel:
    s=l*B+.3; t=T(s); v=1+.004*np.sin(2*np.pi*5.4*t)*np.minimum(1,t/.4); x=sum(saw(f(m-12+d),t*v if 0 else t+np.cumsum(v-1)/R,rng.random()) for d in(-.08,0,.07))/3; put(lp(x,2100)*np.minimum(1,t/.05)*np.minimum(1,(s-t)/.25),b(n),.27,0,.6)
# III. Quick cuts, stop, title
for k in range(4): put(boom(.7,120,45),b(18)+k*B,.85,0,.2); put(braam(D+12+[0,1,3,6][k],.62),b(18)+k*B,.4)
for k in range(8,16): put(taiko(90),b(18)+k*B/4,.28+.05*(k-8),0,.2)
put(riser(BAR*.97),b(18),.4); put(boom(4,110,27),b(19),1.15,0,.6); put(braam(D,5.5),b(19),.75,0,.7); put(pad([50,57,62,65,69],7,.05,5,1500),b(19),.5,0,.6)
for i,m in enumerate([74,77,81]): put(bell(m,5),b(19)+1.25+i*1.25,.10,0,1.)
ir=rng.normal(size=(int(3.2*R),2))*np.exp(-np.arange(int(3.2*R))/R/.75)[:,None]; ir=lp(ir,3800); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
x=lp(L+w*1.1,28,2,'high'); x=np.tanh(x*1.15)*.9; x*=np.minimum(1,np.arange(N)/R/.4)[:,None]; end=int(R*56.); x=x[:end]; fade=int(2.2*R); x[-fade:]*=np.linspace(1,0,fade)[:,None]**1.5; x*=.94/np.abs(x).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes())
for i in range(22): s=x[int(i*BAR*R):int((i+1)*BAR*R)]; print(i,'%.1f dB'%(20*np.log10(np.sqrt((s**2).mean())+1e-9)),end='  ')

import sys,time
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60)
x,y,z=sys.argv[1:4]
def at():
    r=h(f'gs screen {x} {y} {z}'); d=dict(w.split('=',1) for w in r.split() if '=' in w); return float(d['x']),float(d['y'])
h('move 511 250'); rate=[600,600]
for _ in range(60):
    p=at(); d=(p[0]-511,p[1]-250)
    if max(map(abs,d))<25: break
    for i,(a,b) in enumerate((('right','left'),('down','up'))):
        if abs(d[i])<25: continue
        b0=at()[i]; t=min(2,max(.04,abs(d[i])/rate[i])); k=a if d[i]>0 else b
        h('keydown '+k); time.sleep(t); h('keyup '+k); time.sleep(.25)
        g=abs(at()[i]-b0)/t
        if g>1: rate[i]=g
time.sleep(1); print(at(),h('gs view3d')); h('screenshot '+sys.argv[4])

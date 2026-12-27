import numpy as np, collections
d=open('/home/user/private/runs/city.bin','rb').read(); o=0
occ=np.frombuffer(d,np.uint8,3840000,o).reshape(24,400,400)>0; o+=3840000
top=np.frombuffer(d,np.uint8,10240000,o).reshape(3200,3200); o+=10240000
lay=np.frombuffer(d,np.int32,100000,o).reshape(10,100,100); o+=400000
t=np.frombuffer(d,np.uint8,960*16386,o).reshape(960,16386); bld=t[:,0]>0; gen=t[:,1]>0; solid=t[:,2:].reshape(960,16,32,32)>0
print('building tiles',bld.sum(),'general',gen.sum())
# sample points per 8-unit cell centre; truth: is the game's building solid here at this height, or above and below it
ys,xs=np.mgrid[4:3200:8,4:3200:8]; T=top[ys,xs].astype(int)
def tileat(z): return lay[int(z)//16][ys//32,xs//32]
def filled(z): i=tileat(z); return solid[i,int(z)%16,ys%32,xs%32]&(i>0), bld[i]&(i>0)
for z in (24,30,40,60,90):
    s,b=filled(z); truth=s&b; over=T>z+1
    g=occ[2]&~occ[3]
    anyb=np.zeros_like(b); 
    print('z',z,'solid building',truth.sum(),'something above',over.sum(),'| above and building',(over&truth).sum(),'above, not building solid',(over&~truth).sum(),
      '| rule1 inside=above&!open: right',((over&~g)&truth).sum(),'false',((over&~g)&~truth).sum(),'missed',(over&g&truth).sum())
inst=np.loadtxt('/home/user/private/runs/instances.txt'); print(len(inst)); 
r=collections.Counter(np.round(inst[:,3]).astype(int)); print('radius',sorted(r.items())[:60])
h=collections.Counter(zip(np.round(inst[:,4]).astype(int)//8*8,np.round(inst[:,5]).astype(int)//8*8)); print('span',h.most_common(20))
# what stands over open ground at z=24..90 that is not building?
for z in (24,40,60):
    i=tileat(z); s,b=filled(z); m=(T>z+1)&~(s&b)
    # nearest reason: tile kinds above
    up=np.zeros_like(b); 
    for k in range(int(z)//16,10):
        up|=bld[lay[k][ys//32,xs//32]]&(lay[k][ys//32,xs//32]>0)
    print(z,'not-solid but covered: has a building tile above',(m&up).sum(),'none',(m&~up).sum())
print('--- rule per tile')
wall=occ[3].reshape(100,4,100,4).sum((1,3)); w=wall[ys//32,xs//32]
s,b=filled(30); truth=s&b; over=T>31; g=occ[2]&~occ[3]
up=np.zeros_like(b)
for k in range(1,10): up|=bld[lay[k][ys//32,xs//32]]&(lay[k][ys//32,xs//32]>0)
street=over&g&~up
for n in range(0,17,2):
    keep=(~g)|(w>=n); print('walls>=',n,'building kept',(over&truth&keep).sum()/(over&truth).sum().round(3),'street covered',(over&keep&~up&g).sum(),'of',street.sum())
big=inst[inst[:,3]>30]; print('big', [tuple(np.round(v[[0,1,2,3,5]]).astype(int)) for v in big[:12]])
print('small off-centre', np.sum((np.abs((inst[:,0]%32)-16)>.1)|(np.abs((inst[:,1]%32)-16)>.1)), 'of', len(inst), 'big off', np.sum((np.abs((big[:,0]%32)-16)>.1)))

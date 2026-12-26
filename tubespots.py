import sys,os;sys.path.insert(0,os.path.expanduser('~/wt3/tools/city-explorer'))
import numpy as np,pycdlib,assemble as A
cd=pycdlib.PyCdlib();cd.open(os.path.expanduser('~/private/ref/cd.iso'))
for m in (1,5):
    a=np.frombuffer(A.read(cd,f'CITYMAP{m}'),'<u2').reshape(10,100,100)
    tube=(a>=72)&(a<=87); tower=a==90; hill=(a>=60)&(a<=71)
    for name,w in (('tube+tower',lambda s:s(tube)*(s(tower)>0)*(s(tube)<30)+20*s(tower)),('hills',lambda s:s(hill))):
        best=[]
        for y in range(18,82,2):
            for x in range(18,82,2):
                s=lambda q:int(q[:,y-4:y+5,x-4:x+5].sum()); best.append((w(s),x,y))
        print(m,name,sorted(best)[-3:])
    z,y,x=np.nonzero(tower); print('towers',list(zip(x.tolist(),y.tolist(),z.tolist()))[:6])

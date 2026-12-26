import sys,os;sys.path.insert(0,os.path.expanduser('~/wt3/tools/city-explorer'))
import numpy as np,pycdlib,assemble as A
cd=pycdlib.PyCdlib();cd.open(os.path.expanduser('~/private/ref/cd.iso'))
for m in range(1,6):
    a=np.frombuffer(A.read(cd,f'CITYMAP{m}'),'<u2').reshape(10,100,100)
    for t in map(int,sys.argv[1:]):
        z,y,x=np.nonzero(a==t); print(m,t,len(x),[(int(i),int(j),int(k)) for i,j,k in zip(x,y,z)][:6])

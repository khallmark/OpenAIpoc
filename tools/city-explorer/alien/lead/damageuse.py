# Which alien tiles turn into which damaged tile, and how solid each damaged tile is. Private pictures go to /tmp only.
import sys,os
sys.path.insert(0,'/home/user/workspace/repo/tools/city-explorer')
import numpy as np,pycdlib
from collections import defaultdict,Counter
from assemble import read
cd=pycdlib.PyCdlib();cd.open(os.path.expanduser('~/private/ref/cd.iso'))
L=np.frombuffer(read(cd,'ALIENMAP'),'<u2');R=np.frombuffer(read(cd,'ALIENMAP.DAT'),np.uint8).reshape(-1,52)
dmg=R[:,0x2A].astype(int)|R[:,0x2B].astype(int)<<8
n=Counter(L[L>0].tolist());by=defaultdict(list)
for i in sorted(n): by[int(dmg[i])].append(i)
for d in sorted(by):
    print(d,'<-',len(by[d]),'tiles,',sum(n[i] for i in by[d]),'cells:',by[d][:60])
for d in (45,46,630,631): print(d,'becomes',dmg[d],'placed whole',n.get(d,0),'record',R[d].tolist())

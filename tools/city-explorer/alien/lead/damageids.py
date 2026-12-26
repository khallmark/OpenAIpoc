import sys,os
sys.path.insert(0,'/home/user/workspace/repo/tools/city-explorer')
import numpy as np,pycdlib
from assemble import read
cd=pycdlib.PyCdlib();cd.open(os.path.expanduser('~/private/ref/cd.iso'))
L=np.frombuffer(read(cd,'ALIENMAP'),'<u2');R=np.frombuffer(read(cd,'ALIENMAP.DAT'),np.uint8).reshape(-1,52)
dmg=R[:,0x2A].astype(int)|R[:,0x2B].astype(int)<<8
placed=set(np.unique(L[L>0]).tolist());seen=set();todo=list(placed)
while todo:
    d=int(dmg[todo.pop()])
    if d and d not in seen:seen.add(d);todo.append(d)
def spans(s):
    s=sorted(s);o=[]
    for i in s:
        if o and i==o[-1][1]+1:o[-1][1]=i
        else:o.append([i,i])
    return ', '.join(str(a) if a==b else f'{a}-{b}' for a,b in o)
print('placed',len(placed),'damaged forms reachable',len(seen),'not placed whole',len(seen-placed));print(spans(seen))

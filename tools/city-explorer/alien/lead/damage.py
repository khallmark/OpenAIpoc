import sys,os
sys.path.insert(0,'tools/city-explorer')
import numpy as np,pycdlib
from assemble import read
cd=pycdlib.PyCdlib();cd.open(os.path.expanduser('~/private/ref/cd.iso'))
L=np.frombuffer(read(cd,'ALIENMAP'),'<u2');R=np.frombuffer(read(cd,'ALIENMAP.DAT'),np.uint8).reshape(-1,52)
dmg=R[:,0x2A].astype(int)|R[:,0x2B].astype(int)<<8
def fam(i):
    if 64<=i<=494:return 'organism'
    if 50<=i<=58 or i==61:return 'tube'
    if i in(59,60,62,63):return 'pillar'
    if i in(47,48,49):return 'mushroom'
    if 573<=i<=579:return 'flora'
    if 581<=i<=629 and not(588<=i<=596 or i==601 or 602<=i<=613):return 'crystal'
    if 31<=i<=34:return 'stone'
    return 'rock'
from collections import defaultdict
a=defaultdict(lambda:[set(),0,set(),0])
for i,n in zip(*np.unique(L[L>0],return_counts=True)):
    f=a[fam(i)];f[0].add(i);f[1]+=n
    if dmg[i]:f[2].add(int(dmg[i]));f[3]+=n
for k,(i,n,d,m) in a.items():print(k,'tiles',len(i),'placed',n,'| distinct damaged tiles',len(d),'placed parts that can become one',m,sorted(d)[:12])

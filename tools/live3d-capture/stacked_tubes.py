# Tubes (72-87, 209, 210) above each other on one tile, in the original city maps.
import io,sys,re,pycdlib
from collections import defaultdict
cd=pycdlib.PyCdlib();cd.open(sys.argv[1])
def walk(p):
    for c in cd.list_children(iso_path=p):
        n=c.file_identifier().decode()
        if n in('\0','\1','.','..'):continue
        q=p.rstrip('/')+'/'+n
        if c.is_dir():yield from walk(q)
        else:yield q
for f in sorted(walk('/')):
    if not re.search(r'CITYMAP\d',f):continue
    b=io.BytesIO();cd.get_file_from_iso_fp(b,iso_path=f);b=b.getvalue()
    v=[int.from_bytes(b[i:i+2],'little') for i in range(0,len(b),2)]
    at=defaultdict(list)
    for i,t in enumerate(v):
        if 72<=t<=87 or t in(209,210):at[i%10000].append((i//10000,t))
    st={k:x for k,x in at.items() if len(x)>1}
    print(f,len(v),'tube tiles',len(at),'stacked',len(st),[(k%100,k//100,x) for k,x in list(st.items())[:10]])

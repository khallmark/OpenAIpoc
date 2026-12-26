# sheetdiff.py OLD.bin NEW.bin: which texels of the old scene's paint changed in the new one
import gzip,struct,sys
from collections import Counter
def rd(p):
    b=gzip.open(p).read();h=struct.unpack('<5I',b[:20]);o=20+4*h[2]
    return h[1]//4096,memoryview(b[o:o+4*h[1]]).cast('I')
(ra,a),(rb,b)=rd(sys.argv[1]),rd(sys.argv[2])
d=[i for i in range(len(a)) if a[i]!=b[i]]
rows=Counter(i//4096 for i in d)
print(len(d),'texels differ; rows',sorted(rows.items())[:20],'...',sorted(rows.items())[-5:])
print('x range',min(i%4096 for i in d) if d else None,max(i%4096 for i in d) if d else None)
for i in d[:5]+d[-5:]: print(divmod(i,4096),hex(a[i]),hex(b[i]))

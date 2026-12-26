import sys,glob,os
from PIL import Image
import numpy as np
a,b=sys.argv[1:3]
for p in sorted(glob.glob(a+'/*.png')):
    q=os.path.join(b,os.path.basename(p))
    if not os.path.exists(q): continue
    x=np.asarray(Image.open(p).convert('RGB')).astype(int);y=np.asarray(Image.open(q).convert('RGB')).astype(int)
    d=abs(x-y).max(2)>8; r,c=np.nonzero(d)
    print(os.path.basename(p),d.sum(), (c.min(),r.min(),c.max(),r.max()) if d.any() else '')
    from collections import Counter
    print(Counter(zip((c//32*32).tolist(),(r//32*32).tolist())).most_common(8))

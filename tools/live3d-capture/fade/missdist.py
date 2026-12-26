import json,sys,os
import numpy as np
from PIL import Image
R=os.path.expanduser('~/private/runs/')
for n in sys.argv[1:]:
    for v in json.load(open(R+f'agree-{n}.json')):
        a=np.asarray(Image.open(R+f"agree-{n}-{v['view']}.png").convert('RGB')).astype(int)[:505]
        for (x,y),see,hit,_ in v['off']:
            if not hit: print(n,v['view'],(x,y),'no hit'); continue
            m=(abs(a[...,0]+20-hit[0])<=0)&(abs(a[...,1]+20-hit[1])<=0)&(a[...,0]<100)&(abs(a[...,2]/16+1-hit[2]-.5)<=1.6)
            yy,xx=np.nonzero(m); d=np.hypot(xx-x,yy-y).min() if len(xx) else -1
            print(n,v['view'],(x,y),'shows',see,'hits',hit,'drawn',round(float(d),1),'px away')

"""Click projected road tiles from many angles with Go To; compare the ordered tile."""
import sys, time, re
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60)
def f(r): return dict(x.split('=',1) for x in r.split() if '=' in x)
def key(k): h('keydown '+k); h('keyup '+k); time.sleep(.5)
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.3)
def order(x,y):
    h('control BUTTON_GOTO_LOCATION click'); h('click %d %d'%(x,y)); time.sleep(.2)
    m=re.search(r'\{(\d+),(\d+),(\d+)\}',h('gs selected')); return tuple(map(int,m.groups())) if m else None
key('t'); h('gs centre_on_selected'); time.sleep(.6)
pts=[(x,y) for x in range(330,760,70) for y in range(230,420,45)]
three=[order(*p) for p in pts]
key('g'); time.sleep(.5); print(h('gs view3d')); classic=[order(*p) for p in pts]; key('g'); time.sleep(1); print(h('gs view3d'))
print('same screen points, 3D vs Classic:',sum(a==b for a,b in zip(three,classic)),'of',len(pts))
for p,a,b in zip(pts,three,classic):
    if a!=b: print('  ',p,a,b)

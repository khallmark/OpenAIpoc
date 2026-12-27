"""hit.py left|right X Y [X Y ...]: demolish the part (left) or its whole building (right) under each point."""
import sys,time
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60)
K=('Left Ctrl','Left Alt','Left Shift')
for k in K: h('keydown '+k)
a=sys.argv[2:]
for x,y in zip(a[::2],a[1::2]): h(f'click {x} {y} {sys.argv[1]}'); time.sleep(.1)
for k in K: h('keyup '+k)

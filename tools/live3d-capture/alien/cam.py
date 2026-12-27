"""cam.py CX CY... : turn, tilt and zoom the paused game, save it, and print the camera in map units for web.sh.
cam.py YAWKEYS PITCHKEYS SCROLL OUT  e.g. cam.py q:0.8 f:0.5 -3 out.png"""
import sys,time,math
sys.path.insert(0,'/home/user/workspace/repo/tools')
from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60)
f=lambda r: dict(w.split('=',1) for w in r.split() if '=' in w)
for k in sys.argv[1:3]:
    if ':' in k:
        k,s=k.split(':'); h('keydown '+k); time.sleep(float(s)); h('keyup '+k); time.sleep(.3)
n=int(sys.argv[3]); h('move 511 320')
for _ in range(abs(n)): h(f'scroll 511 320 {1 if n>0 else -1}'); time.sleep(.6)
time.sleep(1.5); v=f(h('gs view3d')); print(h('screenshot '+sys.argv[4])); print(v)
# the screen's middle, from where three tile corners fall
p=lambda x,y,z:(lambda r:(float(r['x']),float(r['y'])))(f(h(f'gs screen {x} {y} {z}')))
z=9; o=p(60,60,z); a=p(100,60,z); b=p(60,100,z)
A=((a[0]-o[0])/40,(a[1]-o[1])/40);B=((b[0]-o[0])/40,(b[1]-o[1])/40); d=(512-o[0],320-o[1]); k=A[0]*B[1]-A[1]*B[0]
i=(d[0]*B[1]-d[1]*B[0])/k; j=(A[0]*d[1]-A[1]*d[0])/k
print('WEB',(60+i-20)*32,(60+j-20)*32,(z-1)*16,v['yaw'],v['pitch'],float(v['zoom'])*math.sqrt(2))

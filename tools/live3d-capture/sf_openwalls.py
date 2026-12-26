"""Demolish a building seen from a low, turned camera on the desktop game."""
import subprocess,sys,time
from pathlib import Path
R=Path('/home/user/workspace/repo'); sys.path.insert(0,str(R/'tools'))
from oa_harness import send
O=Path.home()/'private/runs'; h=lambda s: send('127.0.0.1',17321,s,60)
def hold(k,s): h('keydown '+k); time.sleep(s); h('keyup '+k)
for k in ('Left Ctrl','Left Alt','Left Shift'): h('keydown '+k)
h('click 470 440 right')
for k in ('Left Ctrl','Left Alt','Left Shift'): h('keyup '+k)
h('move 511 320'); hold('q',.7); hold('f',.35)
for _ in range(3): h('scroll 511 320 1'); time.sleep(.3)
time.sleep(1); print(h('gs view3d')); h(f'screenshot {O}/openwalls-0.png'); T=int(h('gs time').split('ticks=')[1].split()[0])
for i,d in enumerate((20,45,70,100),1):
    h(f'gs fence {T+d}'); h('control BUTTON_SPEED1 click')
    while int(h('gs time').split('ticks=')[1].split()[0])<T+d: time.sleep(.2)
    time.sleep(.7); h(f'screenshot {O}/openwalls-{i}.png'); print(h('gs view3d'))
time.sleep(5); h(f'screenshot {O}/openwalls-5.png')

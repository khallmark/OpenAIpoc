"""flamecmp.py NAME: the flying Valkyrie of flight-3d-end.save, paused, from two views."""
import sys,time
sys.path.insert(0,'tools')
from oa_harness import send
from pathlib import Path
O=Path.home()/'private/runs'; h=lambda s: send('127.0.0.1',17321,s,60)
for _ in range(200):
    if 'active=1' in h('gs view3d'): break
    time.sleep(.3)
print(h('gs view3d')); h('click 310 568'); time.sleep(.4); print(h('gs selected')); h('gs centre_on_selected'); time.sleep(1.5)
h(f'screenshot {O}/{sys.argv[1]}-1.png')
h('move 511 260')
for _ in range(5): h('scroll 511 260 1'); time.sleep(.4)
h('gs centre_on_selected'); time.sleep(2); h('move 20 20'); time.sleep(.5); h(f'screenshot {O}/{sys.argv[1]}-2.png'); print(h('gs view3d'))

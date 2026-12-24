"""Fly a player craft in 3D on the desktop and capture its engines. fly3d.py ICON_X NAME [HOUR save]"""
import sys,time,re,subprocess
sys.path.insert(0,'/home/user/workspace/repo/tools'); from oa_harness import send
h=lambda s: send('127.0.0.1',17321,s,60); O='/home/user/private/runs/'
icon,name=sys.argv[1:3]
h('gs view3d'); h('control BUTTON_TAB_2 click'); h(f'click {icon} 568'); time.sleep(.5); print(h('gs selected'))
p=dict(x.split('=',1) for x in h('gs screen 96 78 4').split() if '=' in x); print(p)
h('control BUTTON_GOTO_LOCATION click'); h('click %d %d'%(float(p['x']),float(p['y']))); time.sleep(.5); print(h('gs selected'))
h('control BUTTON_SPEED2 click'); time.sleep(float(sys.argv[3]) if len(sys.argv)>3 else 6); h('control BUTTON_SPEED0 click'); time.sleep(.5)
h('gs centre_on_selected')
for _ in range(9): h('scroll 511 260 1'); time.sleep(.25)
h('gs centre_on_selected'); time.sleep(2)
for i in range(4):
    h(f'screenshot {O}{name}-{i}.png'); h('keydown Q'); time.sleep(1); h('keyup Q'); time.sleep(1.5)
print(h('gs view3d'),h('gs selected'))

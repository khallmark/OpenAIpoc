"""clickclip.py: turn and tilt to a low view from behind, click a Go To order on the street, then let the car drive there."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
p = start('corner.save', 4); n = 0; d = Path('/tmp/clickclip'); d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
def snap(k=1):
    global n
    for _ in range(k): time.sleep(.3); h(f'screenshot {d}/{n:03}.png'); n += 1
try:
    h('click 345 568'); time.sleep(.5); aim(45, 30, 6); snap(3)
    for k, c in (('e', 40), ('f', 5)):
        for _ in range(c):
            h('keydown '+k); time.sleep(.3); h('keyup '+k); snap()
            if k == 'e' and 215 < view()[0] < 235: break
    print(view(), 'before', h('gs selected')); h('gs centre_on_selected'); snap(3)
    h('control BUTTON_GOTO_LOCATION click'); x, y = 512, 320
    for i in range(9): h(f'move {int(512-175*i/8)} {int(480-274*i/8)}'); snap()
    h('click 337 206'); snap(4); print('after', h('gs selected'))
    h('control BUTTON_SPEED1 click'); h('move 337 206')
    for _ in range(45): snap()
    print('end', h('gs selected'), h('gs view3d')[:60], n)
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','8','-i',f'{d}/%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','23',f'{OUT}/clickclip.mp4'])

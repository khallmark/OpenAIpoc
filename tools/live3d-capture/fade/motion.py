"""motion.py SAVE ICONX NAME: a clip of the camera turning, tilting and zooming around the selected vehicle, one screenshot per small step."""
import sys; sys.path.insert(0,'/home/user/workspace/repo/.amp/in/orb-backup')
from live import *
save, icon, name = sys.argv[1:]; p = start(save, 2); n = 0; d = Path('/tmp/motion-'+name); d.mkdir(exist_ok=True)
for x in d.glob('*.png'): x.unlink()
def snap():
    global n
    time.sleep(.65); h(f'screenshot {d}/{n:03}.png'); n += 1
try:
    h(f'click {icon} 568'); time.sleep(.5); aim(45, 30, 6)
    for _ in range(3): snap()
    for k, c in (('e', 30), ('f', 6), ('q', 12)):
        for _ in range(c): h('keydown '+k); time.sleep(.5); h('keyup '+k); snap()
        print(k, view(), flush=True)
    for _ in range(4): h('scroll 511 320 1'); snap()
    for _ in range(6): h('scroll 511 320 -1'); snap()
    print(n, view())
finally:
    try: h('quit', False)
    except OSError: pass
    time.sleep(1); p.kill()
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','6','-i',f'{d}/%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','23',f'{OUT}/motion-{name}.mp4'])

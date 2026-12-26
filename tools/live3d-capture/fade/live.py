"""Helpers for the camera and click work. OA_WHICH=base runs the unchanged build kept in ~/private/base."""
import math, os, re, subprocess, sys, time
from pathlib import Path
REPO = Path('/home/user/workspace/repo'); sys.path.insert(0, str(REPO/'tools'))
from oa_harness import send
HOME = Path.home(); REF = HOME/'private/ref'; OUT = HOME/'private/runs'; LOG = HOME/'.local/share/OpenApoc/log.txt'
def h(s, ok=True):
    r = send('127.0.0.1', 17321, s, 120)
    if ok and not r.startswith('OK'): raise SystemExit(f'{s}: {r}')
    return r
def f(r): return dict(x.split('=', 1) for x in r.split() if '=' in x)
def start(save, fps=10):
    which = os.environ.get('OA_WHICH', 'new'); base = HOME/'private/base'
    exe = base/'OpenApoc' if which == 'base' else Path(os.environ.get('OA_EXE', str(HOME/'oa-build/bin/OpenApoc')))
    mods = Path(os.environ['OA_MODS']) if 'OA_MODS' in os.environ else base/'mods' if which == 'base' else REF/'data/mods'
    env = dict(os.environ, DISPLAY=':87', SDL_VIDEODRIVER='x11', LIBGL_ALWAYS_SOFTWARE='1', MALLOC_ARENA_MAX='2')
    cmd = [str(exe), f'--Framework.Data={REF}/data', f'--Framework.CD={REF}/cd.iso', f'--Game.ModPath={mods}',
      '--Game.Mods=base:live3d', '--Game.TileRenderer=live3d', f'--Game.Load={REF/save}', '--Config.Save=0', '--Config.Read=0',
      '--Game.SkipIntro=1', '--Framework.AudioBackends=null', '--Framework.Screen.Mode=windowed', '--Framework.Screen.Width=1024',
      '--Framework.Screen.Height=640', '--Framework.Harness.Enable=1', '--Framework.Harness.Port=17321', '--Logger.dialogLevel=0',
      f'--Framework.RenderFPS={fps}', '--Logger.FileLevel=3']
    p = subprocess.Popen(cmd, cwd=REPO/'.amp/in/orb-backup', env=env, stdout=open('/tmp/oa-live.log','w'), stderr=subprocess.STDOUT)
    for _ in range(240):
        if p.poll() is not None: raise SystemExit(f'game exited {p.returncode}')
        try:
            if 'stage=CityView' in h('status', False): break
        except OSError: pass
        time.sleep(.5)
    h('control BUTTON_SPEED0 click'); h('control BUTTON_TAB_2 click')
    for _ in range(240):
        if 'active=1' in h('gs view3d'): break
        time.sleep(.5)
    else: raise SystemExit('3D view never came up')
    return p
def view():
    v = f(h('gs view3d')); return float(v['yaw']) % 360, float(v['pitch']), float(v['zoom'])
def hold(k, s): h('keydown '+k); time.sleep(s); h('keyup '+k); time.sleep(.4)
def key(k): h('keydown '+k); h('keyup '+k); time.sleep(.6)
def zoom(n):
    for _ in range(n): h('scroll 511 320 1'); time.sleep(.35)
def screen(x, y, z):
    p = f(h(f'gs screen {x} {y} {z}')); return float(p['x']), float(p['y'])
def shot(name): h(f'screenshot {OUT}/{name}.png'); return OUT/f'{name}.png'
def wait_frame(n=2):
    for _ in range(n): time.sleep(1.15)
def aim(yaw, pitch, z):
    """Turn and tilt with the keys (they are capped per drawn frame) and zoom with the wheel."""
    h('keydown t'); h('keyup t'); wait_frame()
    def drive(i, want, plus, minus):
        was = 0
        for _ in range(80):
            d = want - view()[i]
            if i == 0: d = (d + 180) % 360 - 180
            if abs(d) < (4.6 if i == 0 else 2.4) or d * was < 0 and abs(d) < 7: return
            was = d
            k = plus if d > 0 else minus
            h('keydown '+k); time.sleep(.55); h('keyup '+k); time.sleep(.1)
    drive(0, yaw, YAW[0], YAW[1]); drive(1, pitch, 'r', 'f')
    for _ in range(z): h('scroll 511 320 1')
    wait_frame(); h('gs centre_on_selected'); wait_frame(3)
YAW = ('e', 'q')

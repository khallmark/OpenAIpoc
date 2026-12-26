#!/usr/bin/env python3
"""Switch on 3D in the Mods screen of a Classic game. Based on play.py. Usage: modswitch.py classic OUT.

Play the combined build: new game, 3D city, save, reload, 3D battle, save, reload; or Classic.

  xvfb-run -a -s '-screen 0 1280x960x24' python3 play.py live3d|classic OUT
  With PKG=FOLDER it plays an unpacked Linux or Mac download (REPO= the folder that holds tools/), through its own start script.
"""
import os, sys, time, re
from pathlib import Path
REPO = Path(os.environ.get('REPO', '/home/user/workspace/play')); sys.path.insert(0, str(REPO / 'tools'))
import oa_play as p, oa_skirmish as s
mode, out = sys.argv[1], Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
PKG = os.environ.get('PKG')
if PKG:
    REPO_DATA = Path(PKG).resolve(); app = REPO_DATA / 'OpenApoc.app/Contents'
    game = REPO_DATA / ('play-3d.sh' if mode == 'live3d' else 'OpenApoc')
    if app.exists():
        game = REPO_DATA / 'Play in 3D.command' if mode == 'live3d' else app / 'MacOS/OpenApoc'; REPO_DATA = app / 'Resources'
    if sys.platform == 'win32': game = REPO_DATA / 'OpenApoc.exe'
    if sys.platform == 'win32':
        import socket
        def free_port(start):  # The original asks lsof.
            with socket.socket() as s: s.bind(('127.0.0.1', 0)); return s.getsockname()[1]
        p.free_port = free_port
    p.GameProcess.snapshot_binary = lambda self: game
    if mode == 'live3d' and sys.platform != 'win32':  # The start script already passes this option, and the game takes it only once.
        import types; popen = p.subprocess.Popen
        p.subprocess = types.SimpleNamespace(**{**vars(p.subprocess), 'Popen': lambda argv, *a, **k: popen([x for x in argv if x != '--Config.Save=0'], *a, **k)})
    extra = ['--Game.Mods=base:live3d', '--Game.TileRenderer=live3d'] if sys.platform == 'win32' and mode == 'live3d' else []
else:
    REPO_DATA = REPO
    mods = REPO / 'build/playmods'
    if not mods.exists():
        mods.mkdir()
        for name in ('base', 'crashing_vehicles', 'offroad_vehicles'): (mods / name).symlink_to(REPO / 'data/mods' / name)
        (mods / 'live3d').symlink_to(REPO / 'build/mods/live3d')
    extra = [f'--Game.ModPath={mods}']
    if mode == 'live3d': extra += ['--Game.Mods=base:live3d', '--Game.TileRenderer=live3d']
os.environ.setdefault('OA_TARGET_FPS', '60')
failed = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name, detail, flush=True)
    if not ok: failed.append(name)
def q(d, text):
    try: return d.h.send('gs ' + text)
    except Exception as e: return f'EXC {e}'
def shot(d, name): print(d.h.send(f'screenshot {out / name}.png'), flush=True)
def start(tag, more=()):
    port = p.free_port(17900)
    g = p.GameProcess(REPO, port, out / f'{tag}.log', extra=extra + list(more), seed=4242)
    g.start(wait_s=300)
    return g, p.Driver(p.Harness(port=port), out) if False else p.Driver(p.Harness(port=port))
def stage(d, names, wait=240):
    return d.wait_for(names, wait).stage
def in3d(d, wait=240):
    end = time.time() + wait; a = ''
    while time.time() < end:
        a = q(d, 'view3d')
        if re.search(r'(view3d|drawn|on)=1', a): return True, a
        time.sleep(2)
    return False, a

def active(d, wait=300):
    end = time.time() + wait; a = ''
    while time.time() < end:
        a = q(d, 'view3d')
        if 'active=1' in a: return True, a
        time.sleep(2)
    return False, a
def start(tag, more=()):
    port = p.free_port(17900)
    g = p.GameProcess(REPO_DATA, port, out / f'{tag}.log', extra=extra + list(more), seed=4242)
    g.start(wait_s=300)
    d = p.Driver(p.Harness(port=port), REPO_DATA / 'data/forms')
    # Loading a 3D battle on a software renderer blocks the game for longer than the socket waits.
    send = d.h.send
    def patient(line, *a, **k):
        end = time.time() + 240
        while True:
            try: return send(line, *a, **k)
            except (TimeoutError, OSError):
                if g.proc.poll() is not None or time.time() > end or line.split()[0] != 'gs' and line != 'status': raise
                time.sleep(1)
    d.h.send = patient
    return g, d
def view(d, name):
    if mode == 'live3d':
        ok, a = active(d); check(name + ' is drawn in 3D', ok, a)
        if 'outdated=' in a: check(name + ' packs match the module', 'outdated=0' in a)
        shot(d, name)
        key = 'q' if 'city' in name else 'z'
        d.h.send('keydown ' + key); time.sleep(4); d.h.send('keyup ' + key)
        time.sleep(4); b = q(d, 'view3d'); check(name + ' turns', 'active=1' in b and re.search('yaw=\\S+', b)[0] != re.search('yaw=\\S+', a)[0], b)
        shot(d, name + '-turned')
    else:
        time.sleep(3); a = q(d, 'view3d'); check(name + ' is Classic', 'active=0' in a, a); shot(d, name)
def save(d, name):
    f = out / f'{name}.save'
    r = d.h.send(f'save {f}'); time.sleep(4)
    check('save ' + name, r.startswith('OK') and f.exists() and f.stat().st_size > 100000, f'{r} {f.stat().st_size if f.exists() else 0}')
    return f
def keep(a): return ' '.join(w for w in a.split() if not w.startswith('OK'))


g, d = start('mods')
try:
    d.pump(3); st = d.status(); print('stage', st.stage, q(d, 'view3d'))
    d.click_id('BUTTON_MODS', st); time.sleep(3); st = d.status(); check('Mods screen opens', 'Mod' in st.stage, st.stage); shot(d, 'mods-before')
    c = d.h.send('controls'); print(c[:6000])
    if len(sys.argv) > 3:
        x, y = map(int, sys.argv[3].split(',')); d.h.click_xy(x, y); time.sleep(2); shot(d, 'mods-ticked')
        d.click_id('BUTTON_ACCEPT', d.status()); time.sleep(5); d.pump(2); check('back to the main menu', d.status().stage == 'MainMenu', d.status().stage)
        p.new_game(d, 1); d.pump(4); d.h.key('0'); shot(d, 'mods-city-first')
        ok, a = active(d); check('the city changes to 3D', ok, a); shot(d, 'mods-city')
finally: print(g.stop())
sys.exit(bool(failed))

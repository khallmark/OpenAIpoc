"""livefx.py SAVE PORT SCRIPT.py: load SAVE in the live 3D battle on :89 and run SCRIPT with g, h, kv, snap, step, both helpers."""
import sys, os, time, pathlib
sys.path.insert(0, "/home/user/workspace/repo/.amp/in/orb-backup"); os.environ["LIVE3D_TIMES"] = "1"
os.environ["BT_MODS"] = str(pathlib.Path.home() / os.environ.get("BUILD", "oa-base") / "mods")
from bt import *
save, port, script = sys.argv[1], int(sys.argv[2]), sys.argv[3]
OUTD = pathlib.Path("/tmp/fx/shots"); OUTD.mkdir(parents=True, exist_ok=True)
g = Game("fx-" + pathlib.Path(script).stem, load=save, mod=True, port=port, fps=20, display=":89", build=os.environ.get("BUILD", "oa-base"))
def h(*a):
    r = ""
    for c in a:
        if c.startswith("wait"): time.sleep(float(c[5:]))
        else: r = g.send(c)
    return r
def kv(r): return dict(x.split("=", 1) for x in r.split() if "=" in x)
def view(): r = h("gs view3d"); print(r, flush=True); return kv(r)
def snap(name): h(f"screenshot {OUTD}/{name}.png"); time.sleep(.35)
def calm():
    for _ in range(12):
        if g.stage() == "BattleView": return
        for b in ("BUTTON_RESUME", "BUTTON_OK"): h(f"control {b} click")
        time.sleep(.3)
def pair(name):
    """the same held moment in 3D, then Classic; asserts which one drew"""
    calm(); time.sleep(.4); v = view(); assert v["active"] == "1", "3D not drawing"; snap(name + "-3d")
    if os.environ.get("NOCL"): return v
    h("key g")
    for _ in range(40):
        time.sleep(.3)
        if kv(h("gs view3d"))["active"] == "0": break
    else: raise SystemExit("Classic never drew")
    snap(name + "-cl"); h("key g")
    for _ in range(60):
        time.sleep(.3)
        if kv(h("gs view3d"))["active"] == "1": break
    return v
def step(ticks):
    """run to an exact game tick and hold there"""
    now = int(kv(h("gs time")).get("ticks", 0) or 0) or int(kv(h("gs fence 0"))["ticks"])
    h(f"gs fence {now + ticks}", "control BUTTON_SPEED1 click")
    for _ in range(200):
        t = int(kv(h("gs fence %d" % (now + ticks)))["ticks"])
        if t >= now + ticks: break
        calm(); h("control BUTTON_SPEED1 click") if _ % 10 == 9 else None
        time.sleep(.05)
    calm(); h("control BUTTON_SPEED0 click"); time.sleep(.25); return t
try: exec(open(script).read())
finally: print("exit", g.quit())

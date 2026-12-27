"""Drive one Stormdog road run through the harness. Private scratch driver.

road.py NAME [--load SAVE] [--no-order] [--target X,Y] [--fence T:SAVE ...] [--until T] [-- game args]
"""
import argparse, os, subprocess, sys, time
from pathlib import Path

REPO = Path("/home/user/workspace/repo")
sys.path.insert(0, str(REPO / "tools"))
from oa_harness import send

REF = Path.home() / "private/ref"
OUT = Path.home() / "private/runs"
OUT.mkdir(exist_ok=True)
p = argparse.ArgumentParser()
p.add_argument("name")
p.add_argument("--load", default=str(REF / "start.save"))
p.add_argument("--no-order", action="store_true")
p.add_argument("--target", default="62,216")
p.add_argument("--fence", type=int, action="append", default=[])
p.add_argument("--until", type=int, default=6238800)
p.add_argument("--port", type=int, default=17321)
p.add_argument("--fps", default="20")
p.add_argument("extra", nargs="*")
a = p.parse_args()


def h(line, ok=True):
    r = send("127.0.0.1", a.port, line, 60)
    if ok and not r.startswith("OK"):
        raise SystemExit(f"{line}: {r}")
    return r


def field(r, k):
    return dict(x.split("=", 1) for x in r.split() if "=" in x)[k]


env = dict(os.environ, DISPLAY=":87", SDL_VIDEODRIVER="x11", LIBGL_ALWAYS_SOFTWARE="1", MALLOC_ARENA_MAX="2")
cmd = [os.environ.get("OA_BIN", str(REPO / ".amp/in/orb-backup/build/bin/OpenApoc")), f"--Framework.Data={REF}/data",
       f"--Framework.CD={REF}/cd.iso", f"--Game.ModPath={REF}/data/mods", "--Game.Mods=base",
       f"--Game.Load={a.load}", "--Config.Save=0", "--Config.Read=0", "--Game.SkipIntro=1",
       "--Framework.AudioBackends=null", "--Framework.Screen.Mode=windowed",
       "--Framework.Screen.Width=1024", "--Framework.Screen.Height=640", "--Framework.Harness.Enable=1",
       f"--Framework.Harness.Port={a.port}", "--Logger.dialogLevel=0", f"--Framework.RenderFPS={a.fps}",
       "--Framework.ProfileFrames=60", "--Logger.FileLevel=3", *a.extra]
if os.environ.get("OA_PRELOAD"):
    env["LD_PRELOAD"] = os.environ["OA_PRELOAD"]
log = open(f"/tmp/oa-{a.name}.log", "w")
game = subprocess.Popen(cmd, cwd=REPO / ".amp/in/orb-backup", env=env, stdout=log, stderr=log)
try:
    for _ in range(120):
        if game.poll() is not None:
            raise SystemExit(f"game exited {game.returncode}")
        try:
            if "stage=CityView" in h("status", False):
                break
        except OSError:
            pass
        time.sleep(0.5)
    time.sleep(1)
    print("start", h("gs time"), flush=True)
    h("control BUTTON_SPEED0 click")
    h("control BUTTON_TAB_2 click")
    if not a.no_order:
        h("click 345 568")
        h("control BUTTON_GOTO_LOCATION click")
        h("click " + a.target.replace(",", " "))
        time.sleep(0.3)
    print(h("gs selected"), flush=True)
    h(f"gs trace {OUT / a.name}.trace")
    for fence in [*a.fence, a.until]:
        h(f"gs fence {fence}")
        h("control BUTTON_SPEED4 click")
        last = None
        while True:
            time.sleep(0.5)
            t = field(h("gs time"), "ticks")
            if int(t) >= fence and t == last:
                break
            last = t
        h(f"save {OUT / a.name}-{fence}.save")
        print("fence", fence, "at", t, h("gs selected"), flush=True)
    h("gs trace off")
    h("quit")
    print("exit", game.wait(30))
finally:
    if game.poll() is None:
        game.kill()

"""Private scratch: launch the game, open a skirmish battle and drive it through the harness."""
import os, subprocess, sys, threading, time
from pathlib import Path
REPO = Path("/home/user/workspace/repo")
sys.path.insert(0, str(REPO / "tools"))
import oa_skirmish
from oa_play import Driver, Harness
REF, OUT = Path.home() / "private/ref", Path.home() / "private/runs"
OUT.mkdir(exist_ok=True)

class Game:
    def __init__(self, name, *extra, port=17321, load=None, mod=False, display=":87", fps=20, seed=37, size=(1024, 640), build="oa-build"):
        self.name, self.peak, self.log = name, [], open(f"/tmp/oa-{name}.log", "w")
        env = dict(os.environ, DISPLAY=display, SDL_VIDEODRIVER="x11", LIBGL_ALWAYS_SOFTWARE="1", MALLOC_ARENA_MAX="2")
        cmd = [str(Path.home() / build / "bin/OpenApoc"), f"--Framework.Data={REF}/data", f"--Framework.CD={REF}/cd.iso",
               f"--Game.ModPath={os.environ.get('BT_MODS', str(REF) + '/data/mods')}", "--Game.Mods=" + ("base:live3d" if mod else "base"),
               *(["--Game.TileRenderer=live3d"] if mod else []), *([f"--Game.Load={load}"] if load else []),
               "--Config.Save=0", "--Config.Read=0", "--Game.SkipIntro=1", "--Framework.AudioBackends=null",
               "--Framework.Screen.Mode=windowed", f"--Framework.Screen.Width={size[0]}", f"--Framework.Screen.Height={size[1]}",
               "--Framework.Harness.Enable=1", f"--Framework.Harness.Port={port}", "--Logger.dialogLevel=0",
               "--OpenApoc.NewFeature.SeedRng=0", f"--OpenApoc.NewFeature.RngSeed={seed}",
               f"--Framework.RenderFPS={fps}", "--Logger.FileLevel=3", f"--Game.Save.Directory={OUT}/saves-{name}", *extra]
        self.p = subprocess.Popen(cmd, cwd=REPO / ".amp/in/orb-backup", env=env, stdout=self.log, stderr=self.log)
        self.h = Harness(port=port, timeout=180)
        self.d = Driver(self.h, REPO / "data/forms", verbose=True)
        self.d.checks = {}
        for _ in range(240):
            if self.p.poll() is not None: raise SystemExit(f"game exited {self.p.returncode}")
            try:
                if self.stage() not in ("BootUp", "LoadingScreen", "?"): break
            except OSError: pass
            time.sleep(.5)
    def stage(self): return self.h.status().stage
    def mem(self):
        s = dict(l.split(":", 1) for l in open(f"/proc/{self.p.pid}/status").read().splitlines() if ":" in l)
        return int(s["VmRSS"].split()[0]) // 1024, int(s["VmHWM"].split()[0]) // 1024
    def resetpeak(self):
        try: open(f"/proc/{self.p.pid}/clear_refs", "w").write("5")
        except OSError as e: print("clear_refs", e)
    def skirmish(self, row=0, aliens=None, tb=False, wait=240):
        oa_skirmish.win_battle = lambda d, **k: (_ for _ in ()).throw(StopIteration())
        assert oa_skirmish.open_skirmish(self.d) and oa_skirmish.pick_map(self.d, row)
        try: r = oa_skirmish.fight_skirmish(self.d, aliens or {"anthropod": 3}); print("setup", r)
        except StopIteration: pass
        self.enter(tb, wait)
    def enter(self, tb=False, wait=240):
        t = time.time()
        while time.time() - t < wait:
            s = self.stage()
            if s == "BattleView": break
            if s == "BattleBriefing":
                self.h.send("control " + ("BUTTON_TURN_BASED" if tb else "BUTTON_REAL_TIME") + " click")
            elif s == "BattlePreStart": self.h.send("control BUTTON_OK click")
            time.sleep(.5)
        print("stage", self.stage(), self.h.send("gs battle"), flush=True)
    def __getattr__(self, k): return getattr(self.h, k)
    def quit(self):
        try: self.h.send("quit")
        except Exception: pass
        try: return self.p.wait(30)
        except subprocess.TimeoutExpired: self.p.kill(); return "killed"

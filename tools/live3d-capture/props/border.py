"""One battle with orders by tile, for either view: move, shoot cover, shoot an enemy, save, reload, move.
border.py tb|rt RUN PORT [mod] [yaw] [build=B] [save=S] -> runs/{m}-{RUN}-{1,2}.trace, -before, -mid, -end .save
"yaw" turns, tilts and zooms the 3D view before the orders. The camera is left out of the comparison."""
import sys, time, zipfile
sys.path.insert(0, "/home/user/workspace/repo/.amp/in/orb-backup")
from bt import *
import xml.etree.ElementTree as ET
m, run, port = sys.argv[1], sys.argv[2], int(sys.argv[3]); opt = sys.argv[4:]
build = next((o[6:] for o in opt if o.startswith("build=")), "oa-build-o2"); mod = "mod" in opt
start = next((o[5:] for o in opt if o.startswith("save=")), f"{OUT}/{m}-contact.save")
def kv(r): return dict(x.split("=", 1) for x in r.split() if "=" in x)
P = f"{OUT}/{m}-{run}"; peaks = {}
def log(*a): print(*a, flush=True)
def clock(save): return int(ET.fromstring(zipfile.ZipFile(save).read("gamestate.xml")).findtext("gameTime/ticks"))
def health(save):
    z = zipfile.ZipFile(save); out = {}
    ag = {e.findtext("key"): e.find("value") for e in ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith("/agents.xml"))))}
    for e in ET.fromstring(z.read("gamestate/current_battle/units.xml")):
        u = e.find("value"); a = ag.get(u.findtext("agent"))
        if a is not None: out[u.findtext("id")] = (u.findtext("owner"), int(a.findtext("modified_stats/health") or 0), a.findtext("modified_stats/time_units"))
    return out
def ticks(g): return int(kv(g.send(f"gs fence {g.fence}"))["ticks"])
def run_to(g, t, limit=900):
    g.fence = t; end = time.time() + limit
    while time.time() < end:
        if g.stage() != "BattleView":
            for b in ("BUTTON_RESUME", "BUTTON_OK"):
                if g.send(f"control {b} click").startswith("OK"): break
            time.sleep(.1); continue
        n = ticks(g)
        if n >= t: return n
        time.sleep(.1)
    raise SystemExit(f"stuck before {t}")
def spots(g, key):
    r = kv(g.send("gs battle_positions"))[key]; out = []
    for s in ([] if r == "-" else r.split(";")):
        f = s.split(":"); out.append((tuple(map(int, f[0].split(","))), dict(x.split("=") for x in f[1:])))
    return out
def find(g, t):
    """A screen point whose click means this tile, as the player would aim."""
    g.send("gs centre %d %d %d" % t); time.sleep(.6)
    a = kv(g.send("gs tile_screen %d %d %d" % t)); b = kv(g.send("gs tile_screen %d %d %d" % (t[0]+1, t[1]+1, t[2])))
    x, y = (int(a["sx"]) + int(b["sx"])) // 2, (int(a["sy"]) + int(b["sy"])) // 2
    for d in range(0, 60, 4):
        for dx, dy in [(0, -d), (d, 0), (-d, 0), (0, d), (d, -d), (-d, -d), (d//2, -d), (-d//2, -d)]:
            if kv(g.send(f"gs pick {x+dx} {y+dy}")).get("tile") == "%d,%d,%d" % t: return x + dx, y + dy
def click(g, what, t, button="left"):
    at = find(g, t)
    if not at: log(what, t, "NOT REACHABLE"); return False
    log(what, t, at, g.send("click %d %d %s" % (*at, button))); time.sleep(.4); return True
def open_game(save, tag):
    g = Game(f"{m}-{run}-{tag}", load=save, mod=mod, port=port + (tag == "2"), fps=20, build=build); g.fence = 1
    if m == "rt": g.send("control BUTTON_SPEED0 click")
    if "yaw" in opt:
        time.sleep(3); g.send("keydown X"); time.sleep(1.5); g.send("keyup X"); g.send("keydown R"); time.sleep(.5); g.send("keyup R")
        g.send("scroll 512 300 3"); time.sleep(1)
    log("view", g.send("gs view3d")); return g
def go(g):
    if m == "rt": g.send("control BUTTON_SPEED2 click")
def save(g, name):
    a = g.mem()[0]; g.resetpeak(); log(g.send(f"save {P}-{name}.save")); peaks[name] = (a, g.mem()[1])
def settle(g, saved):
    if m == "tb": return run_to(g, clock(saved) + 400)
    t = ticks(g); g.fence = t; return t

g = open_game(start, "1"); t0 = settle(g, start); log("start", t0)
log(g.send(f"gs trace {P}-1.trace"))
foes = spots(g, "foe_at"); log("foes", foes); aim = foes[0][0] if foes else (0, 0, 0)
armed = lambda: [s[0] for s in spots(g, "mine_at") if s[1]["armed"] == "1"]
near = lambda t: (abs(t[2]-aim[2])*20 + abs(t[0]-aim[0]) + abs(t[1]-aim[1]), t)
who = min(armed(), key=near); click(g, "select", who)
way = 1 if aim[0] > who[0] else -1
click(g, "move", (who[0] + way, who[1], who[2])); go(g); log("ran to", run_to(g, t0 + 200)); save(g, "before")
# Shoot at the floor a few tiles away: shift and a click on a tile without a unit.
who = min(armed(), key=near); click(g, "select", who)
g.send("keydown Left Shift"); time.sleep(.4)
for d in ((3, 0), (0, 3), (-3, 0), (0, -3), (4, 1)):
    if click(g, "shoot cover", (who[0] + d[0], who[1] + d[1], who[2])): break
g.send("keyup Left Shift"); time.sleep(.3); go(g); log("ran to", run_to(g, t0 + 700))
seen = spots(g, "foe_at"); log("foes", [s[0] for s in seen])
if seen:
    aim = min((s[0] for s in seen), key=lambda t: min(near(a)[0] for a in armed()))
    for w in sorted(armed(), key=near)[:2]:
        click(g, "select", w)
        if click(g, "fire", aim, "right") and m == "tb": run_to(g, g.fence + 300)
go(g); log("ran to", run_to(g, t0 + 2000)); log("view", g.send("gs view3d")); save(g, "mid"); g.send("gs trace off"); log("exit", g.quit())
a, b = health(f"{P}-before.save"), health(f"{P}-mid.save")
log("changed (owner, health, TU)", {k: (a[k], b[k]) for k in a if k in b and a[k] != b[k]})
g = open_game(f"{P}-mid.save", "2"); t1 = settle(g, f"{P}-mid.save"); log("reloaded at", t1)
log(g.send(f"gs trace {P}-2.trace")); s = armed()
if s: s = sorted(s)[0]; click(g, "select", s); click(g, "move", (s[0], s[1] + 1, s[2]))
go(g); log("ran to", run_to(g, t1 + 400)); log("view", g.send("gs view3d")); save(g, "end"); g.send("gs trace off"); log("exit", g.quit())
log("memory MB (before, peak while saving)", peaks)

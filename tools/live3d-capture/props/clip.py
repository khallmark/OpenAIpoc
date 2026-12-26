"""clip.py NAME SAVE PORT SCRIPT.py: play SAVE in 3D on :89, run SCRIPT with g, h, kv, mid, pick, click helpers; record /tmp/NAME.mkv; the game's log is /tmp/oa-clip-NAME.log."""
import sys, os, time, subprocess, signal
sys.path.insert(0, "/home/user/workspace/repo/.amp/in/orb-backup"); os.environ["LIVE3D_TIMES"] = "1"
from bt import *
name, save, port, script = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
g = Game("clip-" + name, load=save, mod=True, port=port, fps=20, build="oa-build-o2", display=os.environ.get("BT_DISP", ":89"))
def h(*a):
    for c in a:
        if c.startswith("wait"): time.sleep(float(c[5:])); r = ""
        else: r = g.send(c)
    return r
def kv(r): return dict(x.split("=", 1) for x in r.split() if "=" in x)
def at(t, up=0):
    a, b = kv(h("gs tile_screen %d %d %d" % t)), kv(h("gs tile_screen %d %d %d" % (t[0]+1, t[1]+1, t[2])))
    return (int(a["sx"]) + int(b["sx"])) // 2, (int(a["sy"]) + int(b["sy"])) // 2 - up
def find(t):
    x, y = at(t)
    for d in range(0, 64, 4):
        for dx, dy in [(0, -d), (d, 0), (-d, 0), (0, d), (d, -d), (-d, -d)]:
            if kv(h(f"gs pick {x+dx} {y+dy}")).get("tile") == "%d,%d,%d" % t: return x + dx, y + dy
pos = [512, 320]
def glide(x, y, n=12):
    x0, y0 = pos
    for i in range(1, n + 1): h(f"move {x0+(x-x0)*i//n} {y0+(y-y0)*i//n}"); time.sleep(.04)
    pos[:] = [x, y]
def click(t, button="left", hold=None):
    p = find(t)
    if not p: print("not reachable", t); return
    glide(*p); time.sleep(.2)
    if hold: h(f"keydown {hold}"); time.sleep(.2)
    print(t, button, h("click %d %d %s" % (*p, button))); time.sleep(.3)
    if hold: h(f"keyup {hold}")
def shot(tag): h(f"screenshot /tmp/{name}-{tag}.png"); time.sleep(.4)
def view(): r = h("gs view3d"); print(r); return kv(r)
def rec():
    global R; R = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", "15", "-video_size", "1024x640", "-i", os.environ.get("BT_DISP", ":89"), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p", f"/tmp/{name}.mkv"])
R = None; h("control BUTTON_SPEED0 click", "wait 2")
try: exec(open(script).read())
finally:
    if R: R.send_signal(signal.SIGINT); R.wait()
    print("exit", g.quit())

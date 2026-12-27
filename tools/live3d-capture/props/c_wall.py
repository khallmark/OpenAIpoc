# The wall at x 15, y 13 to 16 of Rescue One, from the save of round 11 with that round's orders.
import oa_play
W = (15, 15, 1)
def calm():
    for b in ("BUTTON_RESUME", "BUTTON_OK"):
        if g.stage() == "BattleView": return
        h(f"control {b} click")
def step(sec, tag):
    end = time.time() + sec; n = 0
    while time.time() < end:
        calm(); time.sleep(.5)
        if int(time.time() * 2) % 3 == 0: h(f"screenshot /tmp/wall-{tag}-{n:02d}.png"); n += 1
h("gs centre 15 15 1", "wait 1", "scroll 512 300 2", "wait 1"); view(); shot("before"); rec(); time.sleep(1)
click(W); click(W, "right"); h("gs centre 15 15 1", "control BUTTON_SPEED1 click")
step(75, "run"); calm(); h("control BUTTON_SPEED0 click", "wait 1"); view(); shot("after"); print(h("gs time")); h(f"save {OUT}/wall-3d.save", "wait 3")

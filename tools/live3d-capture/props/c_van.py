# Rescue One: go near the Autotrans, turn around it, then look along the floor.
def key(k, sec=.15): h(f"keydown {k}"); time.sleep(sec); h(f"keyup {k}"); time.sleep(.5)
h("gs centre 20 20 1", "wait 1"); p = kv(h("gs pick 790 215")); print(p); x, y, z = p["tile"].split(",")
c = f"gs centre {x} {y} {z}"; h(c, "wait 1")
for _ in range(3): h("scroll 512 300 1", "wait .4")
h(c, "wait 1"); view(); shot("van")
if os.environ.get("REC"): rec(); time.sleep(1)
key("X", 1.3); h("wait 1"); view(); shot("turned"); key("X", 1.3); h("wait 1"); shot("turned2"); key("R", .8); h("wait 1"); view(); shot("low")

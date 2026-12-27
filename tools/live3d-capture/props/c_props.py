# Overview and close views of a battle's rooms, the same for every module. SPOTS="x,y,z ..." picks the places.
v = view(); h("wait 1"); shot("start")
for n, s in enumerate(os.environ.get("SPOTS", "").split()):
    x, y, z = s.split(","); h(f"gs centre {x} {y} {z}", "wait 1")
    if n == 0:
        for _ in range(int(os.environ.get("ZOOM", "3"))): h("scroll 512 300 1", "wait .4")
        h(f"gs centre {x} {y} {z}", "wait 1")
    view(); shot(f"s{n}")

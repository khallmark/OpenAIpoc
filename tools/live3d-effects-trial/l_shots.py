# Weapons firing side by side along the same diagonal; one held frame in 3D and Classic, plus the colours the game hands over.
W = "AUTO_CANNON_AP_CLIP MEGAPOL_LASER_POD MEGAPOL_PLASMA_POD HEAVY_LAUNCHER_HE_MISSILE".split()
calm(); h("control BUTTON_SPEED0 click", "gs centre 20 22 1", "wait 2"); out = []
for n, w in enumerate(W):
    x, y = 13 + 2 * n, 23 - 2 * n
    print(w, h(f"gs fx shot AEQUIPMENTTYPE_{w} {x+.5} {y+.5} 1.6 .7 .7 0"), flush=True)
    q = kv(h(f"gs tile_screen {x} {y} 1")); out.append(f"{w} {q['sx']} {q['sy']}")
open(OUTD / "shots.txt", "w").write("\n".join(out))
t = 0
for a in (6, 14): step(a - t); t = a; pair(f"shots{os.environ['TAG']}-{a:02d}")

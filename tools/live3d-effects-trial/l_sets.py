# The impact pictures on tiles the squad sees, at two ages, 3D and Classic.
SPOTS = [(13,23),(15,21),(17,19),(19,17),(21,15),(18,24),(20,22),(21,27),(23,25)]
SETS = {"a": "21_AP 22_LASER 23_PLASMA 24_DISRUPTOR 25_DEVASTATOR 26_STUN 27_SHIELD 28_ENZYME 29_EXPLODING_TERRAIN".split(),
        "b": "30_EXPLODING_PAYLOAD 18_SMOKE 19_ALIEN_GAS 20_STUN_GAS BATTLE_EXPLOSION_21 29_EXPLODING_TERRAIN 26_STUN".split()}
calm(); h("control BUTTON_SPEED0 click", "gs centre 20 22 1", "wait 2")
for s, ids in SETS.items():
    out = []
    for i, (x, y) in zip(ids, SPOTS):
        h(f"gs fx doodad DOODAD_{i} {x+.5} {y+.5} 1.5"); q = kv(h(f"gs tile_screen {x} {y} 1")); out.append(f"{i} {q['sx']} {q['sy']}")
    open(OUTD / f"set-{s}.txt", "w").write("\n".join(out)); t = 0
    for a in (8, 32): step(a - t); t = a; pair(f"set-{s}-{a:02d}")
    step(150)

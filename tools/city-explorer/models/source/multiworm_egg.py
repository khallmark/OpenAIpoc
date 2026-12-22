"""Multiworm egg, both ways it lies. The 05WRMEGG plate gives the veins, sores
and slit tube; the sprites give the size, and show that the body never turns:
only the tube swings between the eight facings."""

from pod_parts import *

R = "multiworm-egg"
WAYS = {R: -7.0, f"{R}-turned": -84.0}  # the tube end points near +x, or near -y
TUBE = [(4.0, 0, 2.7), (4.15, 0, 4.6), (4.15, -0.35, 6.1), (4.1, -1.7, 7.05), (4.1, -3.6, 7.15), (4.1, -5.9, 6.95)]
BODY = [(-5.1, 0, 2.55), (-2.4, 0, 2.50), (1.2, 0, 2.40), (4.5, 0, 2.05)]
# The burst sac covers an oval, wide across the original view: place, width.
RAGS = [((lx * 0.45, ly * 0.40, 0.12), math.degrees(math.atan2(ly, lx)), wide * 1.75) for lx, ly, wide in (
    (6, 0.6, 1.9), (5.2, 2.6, 1.6), (3.0, 4.2, 1.8), (0.2, 4.0, 1.7), (-3.0, 3.8, 1.7), (-5.4, 1.8, 1.8), (-6, -0.8, 1.8), (-4.2, -3.4, 1.7), (-1.2, -4.2, 1.9), (2.2, -4.0, 1.7), (5.0, -2.6, 1.7))]
FAR = (5.0, 3.0)


def frame(way):
    """Everything is built along x, then turned for the second look."""
    turn = Matrix.Rotation(math.radians(way), 3, "Z")
    return lambda p: tuple(turn @ Vector(p)), turn


def paints(R, scars, sores, lip):
    HIDE, VEIN, WET = f"{R}.hide", f"{R}.vein", f"{R}.gill"

    def hide(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.35, 0.38, 0.64), 0x96386A, 0.50)
        s.over(s.blot(0.9, 0.52, 0.70), 0xD88A9C, 0.50)
        s.over(s.ramp(s.z, 1.6, 0.2), 0x4A1C2C, 0.70)
        s.over(s.mul(s.ramp(s.z, 3.0, 4.3), s.blot(0.7, 0.4, 0.6)), 0xDCA6A0, 0.35)
        grain, lumps = s.beads(6.5), s.beads(2.2)
        s.over(s.ramp(grain, 0.55, 0.26), 0x6A2440, 0.22)
        s.over(s.near(scars, 0.16, 0.55), 0x642852, 0.65)
        s.over(s.near(sores, 0.10, 0.36), 0x3E1024, 0.85)
        s.over(s.near(lip, 0.3, 1.1), 0xC87C80, 0.55)
        fold = s.folds(s.add(s.x, s.mul(s.y, 0.7)), 5.0, 2.2, 0.55)
        # Fine veins join the raised ones, and the skin puckers between them.
        web, pucker = net(s, 0.46, 0.085), net(s, 1.25, 0.075, 0.6)
        web = s.mul(web, s.blot(0.5, 0.30, 0.44))
        s.over(web, 0x7A2A70, 0.88)
        s.over(pucker, 0x6E2848, 0.25)
        s.aged(grain, 0x46142C, 0xEEB2B4)
        s.raise_(web, 1.50)
        s.raise_(pucker, -0.35)
        s.raise_(grain, 0.40)
        s.raise_(lumps, 0.35)
        s.raise_(fold, 0.25)
        s.gloss(s.blot(1.2, 0.45, 0.7), -0.04)
        s.scales(3.0, 0x4A1430, 0xFFE0DC, dark=0.36, lit=0.55, depth=0.45, where=s.inv(s.mul(web, 0.8)))
        return s.done(0.10)

    def vein(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.5, 0.42, 0.64), 0x4A1C40, 0.70)
        s.over(s.blot(3.5, 0.55, 0.70), 0xA8688C, 0.45)
        s.raise_(s.beads(6.0), 0.6)
        return s.done(0.04)

    def wet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.6, 0.42, 0.62), 0x420A1C, 0.80)
        s.over(s.blot(3.4, 0.56, 0.68), 0xB85C68, 0.50)
        s.raise_(s.beads(3.6), 0.8)
        return s.done(0.08)

    material(HIDE, 0xBC607C, 0.40, custom=hide, grime=(0x240A14, 0.85), bevel=0, grime_size=0.9)
    material(VEIN, 0x7E3468, 0.34, custom=vein, grime=(0x1E0614, 0.85), bevel=0, grime_size=0.5)
    material(WET, 0x802840, 0.16, custom=wet, grime=(0x1C020E, 0.75), bevel=0, grime_size=0.6)
    return HIDE, VEIN, WET


def egg(R, way):
    at, turn = frame(way)
    bones = {"root": (None, (0, 0, 0), (0, 0, 1)), "sac_1": ("root", at((-2.6, 0, 0)), at((-2.6, 0, 2))), "sac_2": ("root", at((1.0, 0, 0)), at((1.0, 0, 2))), "sac_3": ("root", at((3.6, 0, 0)), at((3.6, 0, 2)))}
    line = sweep([at(p) for p in TUBE], 12)
    seg = chain(bones, "tube", "sac_3", line, 4)
    spread = lambda a: 1 / math.hypot(cos(math.radians(a - 45)) / 10.6, sin(math.radians(a - 45)) / 7.4)
    rags = [(at(p), a + way, spread(a + way) - math.hypot(p[0], p[1]), wide) for p, a, wide in RAGS]
    rag_bones(bones, rags, FAR)
    core = Vector((0, 0, 14))  # the flesh inside, parked clear of the bake
    bones["core"] = ("root", tuple(core), tuple(core + Vector((0, 0, 1))))

    f = Flesh(0.8)
    f.limb([at(p) for p in BODY], (1.95, 2.35, 2.35, 1.95), ["sac_1", "sac_2", "sac_3"], 0.8)
    for x, y, z, r, b in ((-3.6, 0.9, 3.4, 1.0, "sac_1"), (-0.8, -1.1, 2.9, 1.05, "sac_2"), (1.6, 1.2, 2.9, 1.0, "sac_2"), (-2.4, -1.2, 1.5, 1.1, "sac_1"), (4.7, 0.5, 1.7, 1.0, "sac_3")):
        f.lump(at((x, y, z)), (r, r, r * 0.8), b, 0.7)
    f.limb(line, [1.25, 1.08, 0.98, 0.92, 0.90, 0.90, 0.90, 0.92, 0.95, 0.98, 0.98, 0.90, 0.72], seg, 0.55)
    end, d = line[-1], (line[-1] - line[-2]).normalized()
    for back, r in ((-0.55, 0.46), (0.05, 0.52), (0.7, 0.62)):  # the slanted opening
        f.cut(end + d * back + Vector((0, 0, 0.10 + 0.16 * back)), (r, r, r * 0.86), 0.10)

    # The main vein loops round the body; branches climb from it.
    ray = lambda x, deg: (at((x * 1.17, 0, 2.35)), at((0, sin(math.radians(deg)), cos(math.radians(deg)))))
    veins = []
    for s in (-1, 1):
        veins += [([ray(4.6, s * 60), ray(3.0, s * 78), ray(0.8, s * 70), ray(-1.6, s * 84), ray(-3.8, s * 62)], 0.30), ([ray(2.6, s * 76), ray(2.0, s * 50), ray(1.0, s * 28), ray(0.2, s * 6)], 0.20),
                  ([ray(0.2, s * 72), ray(-0.8, s * 46), ray(-1.6, s * 30), ray(-2.8, s * 22)], 0.19), ([ray(-2.2, s * 80), ray(-2.8, s * 54), ray(-3.8, s * 38)], 0.16), ([ray(1.0, s * 72), ray(0.0, s * 98), ray(-1.2, s * 108)], 0.17), ([ray(3.6, s * 74), ray(4.4, s * 96), ray(4.0, s * 112)], 0.16)]
    scars = [f.on(*k)[0].lerp(f.on(*q)[0], t) for path, _ in veins for k, q in zip(path, path[1:]) for t in (0, 0.34, 0.67)]
    sores = [f.on(*ray(x, a)) for x, a in ((-2.2, -112 + 55), (-1.5, -58), (-0.8, -61), (-0.1, -57), (0.6, -60), (1.4, 56), (0.7, 60), (0.0, 55), (-0.7, 58), (-1.4, 54), (2.4, -40), (-3.4, -88))]
    HIDE, VEIN, WET = paints(R, scars, [p for p, _ in sores], [end])

    arm = rig("rig", bones)
    m = Mesh(R)
    f.skin(m, HIDE, 0.115, 9600, soft=0.35, floor=0.0, inside=WET)
    skin = len(m.verts)
    for path, r in veins:
        seam(f, m, path, r * 1.10, VEIN, sides=8, beads=0.07, sink=0.52)
    for p, q in sores:
        pit(m, p, q, 0.12, HIDE, WET, 10)
    for i in range(4):  # gill slits on the tube, as in the plate
        p = line[7].lerp(line[9], i / 3.5)
        q, n_ = f.on(p, at((1, 0, 0.35)))
        m.ball(q - n_ * 0.05, (0.07, 0.07, 0.24), WET, 6, 5)
    ride(f, m, skin, 0.35)
    h = Flesh(0.45)
    for x, y, z, r in ((-3.6, 0.5, 0, 1.4), (-2.2, -0.9, 0.2, 1.3), (-0.9, 0.7, 0.3, 1.5), (0.6, -0.6, 0.1, 1.5), (1.9, 0.8, 0.3, 1.3), (3.3, -0.4, 0, 1.4), (-1.6, 1.9, -0.2, 0.9), (1.2, -2.0, -0.2, 1.0), (-3.4, -1.6, -0.2, 0.9), (3.0, 1.7, -0.2, 0.9)):
        h.lump(core + turn @ Vector((x, y, z)), (r, r, r * 0.9), "core")
    h.skin(m, WET, 0.24, 800, soft=0.5)
    rag_mesh(m, rags, FAR, HIDE, WET)
    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=1.4)

    def solve(v):
        axis = turn @ Vector((1, 0, 0))
        long = lambda s: tuple(s[0] * axis[i] ** 2 + s[1] * (1 - axis[i] ** 2) if i < 2 else s[2] for i in range(3))
        pose = {b: {"size": long(v[b]), "move": at(v.get("go_" + b, (0, 0, 0)))} for b in ("sac_1", "sac_2", "sac_3")}
        aim = v.get("aim", 0.0)
        for j in range(1, 5):
            a, b = v["bend"][j - 1], v["curl"][j - 1]
            pose[f"tube_{j}"] = {"turn": Quaternion(turn @ Vector((0, 0, 1)), math.radians(aim if j == 1 else 0)) @ Quaternion(turn @ Vector((1, 0, 0)), math.radians(a)) @ Quaternion(turn @ Vector((0, 0, 1)), math.radians(b)), "size": (v["neck"],) * 3}
        k = v["gore"]
        pose["core"] = {"size": (k, k, k * v["mound"]), "move": tuple(Vector((0, 0, 1.0 + 0.4 * k + 1.4 * k * max(0, v["mound"] - 1))) - core)}
        return pose | rag_pose(rags, FAR, v["rags"], v["lift"], v["drape"])

    calm = {"sac_1": (1, 1, 1), "sac_2": (1, 1, 1), "sac_3": (1, 1, 1), "bend": (0, 0, 0, 0), "curl": (0, 0, 0, 0), "neck": 1.0, "rags": 0.0, "lift": 0.8, "drape": 0.0, "gore": 0.45, "mound": 0.8}
    aims = {d: (-45.0 * (d - 1) - way + 180) % 360 - 180 for d in range(8)}

    def breathe(x):
        w = lambda k, p=0.0: sin(TAU * (k * x + p))
        c = lambda k, p=0.0: w(k, p) - w(0, p)
        big = lambda p: (1 + 0.012 * c(2, p), 1 + 0.035 * c(2, p), 1 + 0.045 * c(2, p))
        return solve(calm | {"sac_1": big(0.0), "sac_2": big(-0.10), "sac_3": big(-0.20), "bend": tuple(3.0 * c(1, -0.10 * j) + 1.6 * c(2, 0.2 - 0.1 * j) for j in range(4)), "curl": tuple(5.0 * c(1, 0.25 - 0.10 * j) for j in range(4))})
    # A swelling runs through the sac into the tube, which kicks back.
    fire = track([
        (0.00, "l", calm),
        (0.22, "s", {"sac_1": (1.0, 1.10, 1.16), "bend": (-8, -6, -4, -2)}),
        (0.36, "s", {"sac_1": (0.98, 0.93, 0.90), "sac_2": (1.0, 1.12, 1.17), "neck": 1.04}),
        (0.46, "s", {"sac_2": (0.98, 0.95, 0.92), "sac_3": (1.0, 1.14, 1.16), "bend": (-12, -10, -6, -4), "neck": 1.16}),
        (0.53, "i", {"sac_3": (1.0, 0.92, 0.90), "bend": (10, 9, 8, 6), "neck": 1.02}),
        (0.64, "o", {"bend": (-7, -9, -9, -8), "neck": 0.96}),
        (1.20, "b", calm)])
    flat = calm | {"sac_1": (1.12, 1.55, 0.38), "sac_2": (1.04, 1.66, 0.32), "sac_3": (1.12, 1.50, 0.44), "bend": (58, 22, 14, 8), "curl": (24, 10, -14, -18), "neck": 0.72, "rags": 1.0, "lift": 0.35, "drape": 3.0, "gore": 0.98, "mound": 0.90}
    die = track([
        (0.00, "l", calm),
        (0.14, "o", {"sac_1": (1.05, 1.16, 1.24), "sac_2": (1.02, 1.12, 1.18), "bend": (-10, -14, -12, -8), "curl": (0, 10, 14, 16), "neck": 0.94}),
        (0.23, "s", {"sac_2": (1.04, 1.24, 1.34), "sac_3": (1.05, 1.18, 1.26), "bend": (8, 6, -8, -12), "curl": (0, -14, -18, -20), "rags": 0.0, "neck": 0.76}),
        (0.31, "i", {"sac_1": (1.10, 1.30, 1.30), "sac_2": (1.08, 1.38, 1.40), "sac_3": (1.08, 1.28, 1.30), "rags": 0.10, "lift": 2.2, "neck": 0.62, "gore": 0.8}),
        (0.42, "o", {"sac_1": (1.10, 1.40, 0.50), "sac_2": (1.06, 1.48, 0.38), "sac_3": (1.10, 1.36, 0.56), "rags": 0.62, "lift": 2.6, "drape": -48.0, "gore": 1.10, "mound": 1.7, "bend": (6, -20, -26, -18)}),
        (0.70, "i", flat | {"rags": 1.05, "drape": 7.0, "lift": 0.6, "mound": 0.78, "sac_2": (1.05, 1.72, 0.25)}),
        (0.80, "o", {"sac_1": (1.10, 1.50, 0.46), "sac_2": (1.03, 1.62, 0.40), "lift": 0.35, "drape": -3.0, "mound": 1.10}),
        (1.35, "s", flat)], lag={"curl": 0.03})

    act(arm, "idle", 3.0, breathe, loop=True)
    act(arm, "fire", 1.3, lambda t: solve(fire(t)))
    act(arm, "die", 1.45, lambda t: solve(die(t)))
    hold(arm, "dead", solve(flat))
    for d, a in aims.items():
        hold(arm, f"swing_{d}", solve(calm | {"aim": a}))


COMMON = {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_MULTIWORM_EGG"], "rig": "own", "inferred": ["underside", "motion of the shot, which the sprites do not show", "motion between the original frames"]}
MODELS = {R: (lambda: egg(R, WAYS[R]), COMMON | {"art": "mwegg1"}), f"{R}-turned": (lambda: egg(f"{R}-turned", WAYS[f"{R}-turned"]), COMMON | {"art": "mwegg2"})}
USES = ["creature_parts.py", "flesh_parts.py", "pod_parts.py"]

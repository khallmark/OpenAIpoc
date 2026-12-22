"""Overspawn, the city creature. The 08VRSPWN plates give the notched pincers,
snouted arms, stalks, round mouth, scars and claws; the city sprites give the
height, the reach of each arm and every action."""

from creature_parts import *
from flesh_parts import *

R = "overspawn"
HIDE, WET, HORN = f"{R}.hide", f"{R}.gill", f"{R}.claw"

# Root to wrist, as the first sprite frame holds each arm, then the claw's tip.
PINCERS = {
    "l": ([(6.6, -0.4, 33.8), (10.2, -1.6, 37.0), (12.9, -4.0, 38.6), (14.2, -7.6, 38.6)], (15.6, -14.2, 37.4)),
    "r": ([(-6.6, -0.4, 34.0), (-10.0, -1.8, 37.0), (-11.7, -4.6, 38.6), (-10.4, -8.0, 38.8)], (-6.2, -13.6, 38.0)),
}
BEAKS = {
    1: [(-6.8, -3.8, 30.5), (-10.4, -7.6, 30.4), (-13.0, -11.0, 30.4), (-15.8, -15.0, 30.2)],
    2: [(-2.6, -5.0, 25.0), (-3.0, -10.4, 27.0), (-3.4, -15.0, 29.2), (-3.8, -20.0, 30.6)],
    3: [(6.0, -3.6, 26.0), (8.6, -8.6, 28.0), (8.0, -11.4, 33.4), (5.4, -11.8, 40.0)],
    4: [(1.8, -5.0, 22.5), (3.4, -10.8, 24.6), (3.8, -13.6, 29.6), (3.2, -13.8, 36.0)],
}
STALKS = {"l": [(5.2, -1.6, 37.0), (5.9, -3.6, 41.5), (6.7, -6.2, 45.4), (7.4, -8.7, 48.9)], "r": [(-5.2, -1.6, 37.0), (-6.0, -3.8, 41.5), (-6.8, -6.0, 45.4), (-7.6, -8.7, 48.9)]}

BONES = {"root": (None, (0, 0, 0), (0, 0, 3)), "hips": ("root", (0, 0, 16), (0, 0, 24)), "chest": ("hips", (0, 0, 24), (0, 0, 36))}
for _s, _k in ((1, "l"), (-1, "r")):
    BONES[f"thigh_{_k}"] = ("hips", (_s * 6, 0, 15), (_s * 6.4, -0.8, 8.6))
    BONES[f"shin_{_k}"] = (f"thigh_{_k}", (_s * 6.4, -0.8, 8.6), (_s * 6.6, 0.4, 3))
    BONES[f"foot_{_k}"] = (f"shin_{_k}", (_s * 6.6, 0.4, 3), (_s * 7.2, -5, 1.5))
LINES, SEGS, HINGE = {}, {}, {}
for _k, (_path, _tip) in PINCERS.items():
    LINES[f"pincer_{_k}"] = _line = sweep(_path, 9)
    SEGS[f"pincer_{_k}"] = chain(BONES, f"pincer_{_k}", "chest", _line, 3)
    _d = (Vector(_tip) - _line[-1]).normalized()
    HINGE[f"pincer_{_k}"] = _d.cross(Vector((0, 0, 1))).normalized().cross(_d)
    BONES[f"thumb_{_k}"] = (f"pincer_{_k}_3", tuple(_line[-1]), _tip)
for _i, _path in BEAKS.items():
    LINES[f"beak_{_i}"] = _line = sweep(_path, 12)[:10]
    SEGS[f"beak_{_i}"] = chain(BONES, f"beak_{_i}", "chest" if _i in (1, 3) else "hips", _line, 3)
    _d = (Vector(_path[-1]) - _line[-1]).normalized()
    HINGE[f"beak_{_i}"] = _d.cross(Vector((0, 0, 1)) if abs(_d.z) < 0.75 else Vector((0, 1, 0))).normalized()
    BONES[f"jaw_{_i}"] = (f"beak_{_i}_3", tuple(_line[-1]), _path[-1])
for _k, _path in STALKS.items():
    LINES[f"stalk_{_k}"] = _line = sweep(_path, 8)
    SEGS[f"stalk_{_k}"] = chain(BONES, f"stalk_{_k}", "chest", _line, 2)


def paints(cuffs, scars, lips, snouts, pits, creases, toes):
    def hide(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.10, 0.36, 0.62), 0xA06022, 0.60)
        s.over(s.blot(0.22, 0.50, 0.68), 0xC08636, 0.50)
        rust = s.blot(0.30, 0.46, 0.60)
        s.over(rust, 0x8E3C18, 0.70)
        s.over(s.mul(rust, s.blot(0.8, 0.50, 0.62)), 0x6A220C, 0.55)
        s.over(s.ramp(s.z, 15, 3), 0x7A4818, 0.45)
        # The sprites are threaded with mauve veins over the back and legs.
        warp = n.new("VectorMath", {0: n.pos, 1: n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": 0.16, "Detail": 2.0}).outputs["Color"], 1: (9.0, 9.0, 9.0)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]
        vein = s.mul(s.ramp(n.cells(0.13, "DISTANCE_TO_EDGE", vector=warp), 0.040, 0.012), s.blot(0.10, 0.42, 0.55))
        s.over(vein, 0x6E2C30, 0.55)
        grain, lumps = s.beads(1.9), s.beads(0.62)
        s.over(s.ramp(grain, 0.55, 0.26), 0x5A2E0C, 0.30)
        s.over(s.ramp(grain, 0.82, 0.97), 0xFFDC82, 0.25)
        s.aged(grain, 0x2A1208, 0xE6A85C, low=0.85)
        # Pores of two sizes, each with a sore rim.
        for size, keep, k in ((0.62, 0.40, 0.0), (1.15, 0.42, 3.0)):
            spot = n.cells(size, vector=n.new("VectorMath", {0: n.pos, 1: (k, k, k)}, operation="ADD").outputs[0])
            where = s.blot(0.21, keep, keep + 0.10)
            s.over(s.mul(s.ramp(spot, 0.40, 0.24), where), 0x7E2C10, 0.85)
            hole = s.mul(s.ramp(spot, 0.24, 0.13), where)
            s.over(hole, 0x1C0806, 0.96)
            s.raise_(hole, -1.3)
            s.raise_(s.mul(s.ramp(spot, 0.42, 0.28), where), 0.45)
        s.over(s.near(creases, 0.35, 1.5), 0x8A3410, 0.80)
        s.over(s.near(creases, 0.10, 0.55), 0x40140A, 0.75)
        wrinkle = s.folds(s.add(s.z, s.mul(n.noise(0.12, 3), 9.0)), 1.9, 1.6, 0.20)
        s.over(s.ramp(wrinkle, 0.40, 0.04), 0x34160A, 0.62)
        scar = s.near(scars, 0.65, 1.7)
        s.over(scar, 0x94421C, 0.75)
        raw = s.near(cuffs, 1.9, 3.9)
        s.over(raw, 0x9A3A16, 0.85)
        ring = s.folds(s.add(s.y, s.mul(s.z, 0.35)), 4.6, 1.2, 0.35)
        s.over(s.mul(raw, s.inv(ring)), 0x4A1408, 0.65)
        s.over(s.near(lips, 0.45, 1.35), 0x8A2E20, 0.85)
        s.over(s.near(snouts, 0.8, 2.0), 0xC0B48A, 0.75)  # pale beaks
        s.over(s.near(pits, 0.45, 1.5), 0x6A2410, 0.80)
        s.over(s.ramp(s.z, 1.6, 0.2), 0x5A3410, 0.60)
        s.raise_(grain, 0.55)
        s.raise_(lumps, 0.30)
        s.raise_(wrinkle, 0.60)
        s.raise_(vein, 0.35)
        s.raise_(s.mul(raw, ring), 0.8)
        s.gloss(s.blot(0.3, 0.45, 0.7), -0.10)
        return s.done(0.36)

    def wet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.7, 0.42, 0.64), 0x3A0A0C, 0.80)
        k = s.folds(s.add(s.x, s.z), 5.0, 2.0, 0.5)
        s.over(s.ramp(k, 0.7, 1.0), 0x8E3A2C, 0.40)
        s.raise_(k, 0.6)
        s.raise_(s.beads(2.4), 0.5)
        return s.done(0.14)

    def horn(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.5, 0.42, 0.66), 0x8A8448, 0.60)
        k = s.folds(s.add(s.mul(s.x, 0.8), s.add(s.mul(s.y, 0.5), s.mul(s.z, 0.8))), 5.0, 1.6, 0.5)
        s.over(s.inv(k), 0x5C5426, 0.35)
        s.over(s.near(cuffs, 3.8, 8.4), 0x4A3014, 0.92)
        s.over(s.near(toes, 1.0, 2.9), 0x4A3014, 0.90)
        s.over(s.ramp(k, 0.75, 1.0), 0xEDE6C6, 0.25)
        s.raise_(k, 1.0)
        return s.done(0.05)

    material(HIDE, 0xB87830, 0.50, custom=hide, grime=(0x260E05, 0.85), bevel=0, grime_size=3.2)
    material(WET, 0x561812, 0.18, custom=wet, grime=(0x100202, 0.90), bevel=0, grime_size=2.4)
    material(HORN, 0xB8AE84, 0.28, custom=horn, grime=(0x2E1E0A, 0.80), bevel=0, grime_size=1.2)


# ------------------------------------------------------------------- motion

LIMBS = [k for k in SEGS]
DIRS = {k: [(Vector(BONES[b][2]) - Vector(BONES[b][1])).normalized() for b in dict.fromkeys(SEGS[k])] for k in LIMBS}
# Where the body can touch the ground when it lies or leans.
TOUCH = [Vector(p) for p in ((7, 6.3, 0.2), (-7, 6.3, 0.2), (7, -7, 0.2), (-7, -7, 0.2), (0, 8.4, 29), (0, 6.6, 36), (0, 5.6, 20), (6, 4.6, 9), (-6, 4.6, 9))]


def solve(v):
    """Arms are given as directions of their segments, seen from the chest."""
    body = carry(BONES, "hips", v["tilt"], v["body"])
    pose = {"hips": {"turn": v["tilt"], "move": v["body"]}, "chest": {"turn": v["chest"], "size": v["girth"]}}
    if v["topple"] or v["spin"]:
        # The sprites turn an eighth of a circle on the way down.
        turn = Matrix.Rotation(math.radians(v["spin"]), 3, "Z") @ rotation((-v["topple"], v.get("skew", 0), 0))
        heel = Vector((0, 4.5, 0))
        low = min((heel + turn @ (p - heel)).z for p in TOUCH)
        pose["root"] = {"turn": Matrix(turn), "move": tuple(heel - turn @ heel - Vector((0, 0, low - 0.2)))}
    for k in LIMBS:
        want, back = v[k], Matrix.Identity(3)
        for j, rest in enumerate(DIRS[k]):
            turn = turn_to(rest, Vector(want[3 * j:3 * j + 3])).to_matrix()
            pose[f"{k}_{j + 1}"] = (back.inverted() @ turn).to_quaternion()
            back = turn
    for k in "lr":
        pose[f"thumb_{k}"] = Quaternion(HINGE[f"pincer_{k}"], math.radians(v["pinch"] * (1 if k == "l" else -1)))
        x, y, z, pitch = v[f"foot_{k}"]
        pose |= reach(BONES, f"thigh_{k}", f"shin_{k}", (x, y, z + 3), (0.1 if k == "l" else -0.1, -1, 0), body)
        up = body.to_3x3() @ rotation(pose[f"thigh_{k}"]) @ rotation(pose[f"shin_{k}"])
        pose[f"foot_{k}"] = (up.inverted() @ rotation((pitch, 0, 0))).to_quaternion()
    for i in BEAKS:
        pose[f"jaw_{i}"] = Quaternion(HINGE[f"beak_{i}"], math.radians(v["gape"] * (1 + 0.35 * sin(i * 2.3))))
    return pose


def flat(*dirs):
    return tuple(c for d in dirs for c in Vector(d).normalized())


REST = {"body": (0, 0, 0), "tilt": (0, 0, 0), "chest": (0, 0, 0), "girth": (1, 1, 1), "topple": 0.0, "spin": 0.0, "skew": 0.0, "pinch": 0.0, "gape": 0.0,
        "foot_l": (6.6, 0.4, 0, 0), "foot_r": (-6.6, 0.4, 0, 0)} | {k: flat(*DIRS[k]) for k in LIMBS}


def sway(v, x, size=1.0, loops=1):
    """Every arm feels about on its own beat; the tips trail the roots."""
    out = dict(v)
    for n, k in enumerate(LIMBS):
        big = {"p": 7.0, "b": 12.0, "s": 5.0}[k[0]] * size
        dirs = []
        for j in range(len(DIRS[k])):
            w = lambda p: sin(TAU * loops * x + p) - sin(p)
            a, b = big * 0.62 * (j + 1) ** 0.6 * w(n * 1.7 - j * 0.7), big * 0.8 * (j + 1) ** 0.6 * w(n * 2.3 - j * 0.7 + 1)
            dirs.append(rotation((a, 0, b)) @ Vector(v[k][3 * j:3 * j + 3]))
        out[k] = flat(*dirs)
    return out


def idle(x):
    """It stands like a tree: the arms feel about and the trunk breathes."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    c = lambda k, p=0.0: w(k, p) - w(0, p)
    return solve(sway(REST, x, 1.35) | {"chest": (1.0 * c(1, 0.2), 1.6 * c(1, 0.0), 2.0 * c(1, 0.35)), "girth": (1 + 0.012 * c(2), 1 + 0.02 * c(2), 1), "pinch": 9 * max(0, w(2, 0.1)) - 9 * max(0, w(0, 0.1)), "gape": 7 * c(3, 0.2)})


def walk(x):
    """A slow, heavy tread. The trunk leans over the standing leg and the
    arms swing after it."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))

    def foot(u):
        if u < 0.60:
            return -5.0 + 10.0 * u / 0.60, 0, 0
        q = (u - 0.60) / 0.40
        return 5.0 - 10.0 * EASE["s"](q), 3.4 * sin(pi * q) ** 1.1, 16 * sin(TAU * q) * (1 - 0.3 * q)
    l, r = foot((x + 0.30) % 1), foot((x + 0.80) % 1)
    return solve(sway(REST, x, 0.8) | {"body": (1.5 * w(1, 0.0), -0.3, -1.45 + 0.45 * w(2, 0.10)), "tilt": (2.0 + 1.0 * w(2, 0.3), 3.2 * w(1, 0.0), 6.0 * w(1, 0.25)), "chest": (1.6 * w(2, 0.18), 2.2 * w(1, -0.10), -7.0 * w(1, 0.17)),
                                       "gape": 5 + 5 * w(2), "pinch": 5 + 5 * w(1), "foot_l": (6.4, *l), "foot_r": (-6.4, *r)})


def both(name, dirs):
    """One pose for a pair of limbs, mirrored."""
    return {f"{name}_l": flat(*dirs), f"{name}_r": flat(*((-x, y, z) for x, y, z in dirs))}


WIDE = REST | both("pincer", [(0.95, -0.15, 0.35), (0.80, -0.35, 0.50), (0.62, -0.45, 0.66)]) | {"pinch": 26.0, "gape": 12.0}
CLOSE = REST | both("pincer", [(0.75, -0.40, 0.55), (-0.05, -0.75, 0.68), (-0.62, -0.50, 0.62)]) | {"pinch": -8.0, "gape": 20.0, "chest": (5, 0, 0),
        "beak_1": flat((-0.75, -0.65, 0.05), (-0.20, -0.75, 0.60), (0.55, -0.15, 0.85)), "beak_2": flat((-0.2, -0.95, 0.25), (-0.10, -0.45, 0.90), (0.10, 0.10, 1.0)),
        "beak_3": flat((0.55, -0.80, 0.25), (0.10, -0.45, 0.90), (-0.45, 0.05, 0.90)), "beak_4": flat((0.3, -0.92, 0.30), (0.05, -0.35, 0.95), (-0.10, 0.15, 1.0))}
# The pincers open wide, sweep together over the mouth and open again.
GRAB = track([
    (0.00, "l", REST),
    (0.28, "s", WIDE | {"chest": (-4, 0, 0), "body": (0, 0.5, 0)}),
    (0.42, "s", {"pinch": 30.0}),
    (0.66, "i", CLOSE | {"body": (0, -0.9, -0.25), "pinch": 10.0, "foot_l": (6.6, 0.4, 0, 0)}),
    (0.76, "o", CLOSE | {"body": (0, -0.8, -0.35), "chest": (7, 0, 0)}),
    (0.92, "s", {"pinch": -4.0, "chest": (4, 4, 0)}),
    (1.08, "s", CLOSE | {"chest": (6, -4, 0), "gape": 4.0}),
    (1.40, "s", WIDE | {"pinch": 14.0, "chest": (-1, 0, 0)}),
    (1.85, "s", REST)], lag={"pincer_l": 0.02, "pincer_r": 0.05, "beak_1": 0.06, "beak_3": 0.03, "stalk_l": 0.08, "stalk_r": 0.08})
# All arms curl up before the mouth, then lash out and down together.
CURLED = CLOSE | both("pincer", [(0.80, -0.35, 0.50), (0.25, -0.60, 0.75), (-0.30, -0.35, 0.90)]) | {"beak_1": flat((-0.65, -0.75, 0.10), (-0.05, -0.55, 0.83), (0.35, 0.05, 0.94)), "beak_3": flat((0.50, -0.82, 0.28), (0.05, -0.40, 0.92), (-0.30, 0.10, 0.95)), "chest": (-6, 0, 0), "gape": 0.0, "pinch": 4.0}
LASH = REST | both("pincer", [(0.82, -0.50, 0.25), (0.45, -0.88, 0.05), (0.15, -0.98, -0.10)]) | {"beak_1": flat((-0.80, -0.60, 0.05), (-0.65, -0.75, 0.05), (-0.45, -0.88, 0.0)), "beak_2": flat((-0.25, -0.96, 0.05), (-0.22, -0.97, 0.05), (-0.18, -0.97, -0.05)),
        "beak_3": flat((0.60, -0.80, 0.10), (0.50, -0.86, 0.08), (0.35, -0.92, 0.0)), "beak_4": flat((0.28, -0.95, 0.10), (0.25, -0.97, 0.02), (0.20, -0.95, -0.12)), "chest": (3, 0, 0), "gape": 30.0, "pinch": 30.0}
SLAM = track([
    (0.00, "l", REST),
    (0.34, "s", CURLED | {"body": (0, 0.7, -0.2)}),
    (0.50, "s", {"chest": (-8, 0, 0)}),
    (0.66, "i", LASH | {"body": (0, -1.4, -0.7)}),
    (0.74, "o", LASH | {"chest": (6, 0, 0), "body": (0, -1.4, -0.8), "gape": 34.0}),
    (0.98, "s", {"gape": 6.0, "pinch": 0.0, "chest": (2, 0, 0)}),
    (1.55, "s", REST)], lag={"beak_1": 0.03, "beak_4": 0.03, "beak_2": 0.05, "stalk_l": 0.09, "stalk_r": 0.09, "pinch": 0.03})
HUGGED = REST | both("pincer", [(0.90, -0.30, 0.35), (0.45, -0.75, 0.50), (-0.10, -0.80, 0.60)]) | {"beak_1": flat((-0.70, -0.70, 0.10), (-0.40, -0.85, 0.35), (0.0, -0.80, 0.60)), "beak_3": flat((0.55, -0.80, 0.20), (0.30, -0.85, 0.40), (0.0, -0.75, 0.65)), "beak_2": flat((-0.2, -0.95, 0.2), (-0.15, -0.90, 0.40), (0, -0.8, 0.6)), "beak_4": flat((0.2, -0.95, 0.2), (0.15, -0.90, 0.40), (0, -0.8, 0.6))}
SPREAD = REST | both("pincer", [(0.86, -0.10, 0.48), (0.68, 0.05, 0.72), (0.70, 0.05, 0.70)]) | both("stalk", [(0.10, 0.35, 0.93), (0.22, 0.10, 0.97)]) | {"topple": 90.0, "spin": 45.0, "pinch": 12.0, "gape": 16.0, "girth": (1.06, 0.94, 1.0),
        "beak_1": flat((-0.82, -0.50, 0.25), (-0.78, 0.05, 0.60), (-0.66, 0.20, 0.72)), "beak_2": flat((-0.55, -0.80, 0.10), (-0.80, -0.20, 0.45), (-0.62, 0.10, 0.76)),
        "beak_3": flat((0.78, -0.58, 0.20), (0.62, -0.25, 0.72), (0.40, -0.55, 0.72)), "beak_4": flat((0.60, -0.78, 0.10), (0.84, -0.15, 0.40), (0.66, 0.15, 0.72))}
# It rocks on its heels and goes over backwards like a felled tree.
DIE = track([
    (0.00, "l", REST),
    (0.22, "o", CLOSE | {"chest": (9, 0, 0), "body": (0, -0.8, -0.8), "gape": 26.0}),
    (0.50, "s", HUGGED | {"chest": (-4, 0, 0), "topple": 5.0, "spin": 26.0, "gape": 14.0}),
    (1.18, "i", HUGGED | {"topple": 88.0, "spin": 45.0, "skew": 2.5, "chest": (-5, 0, 0), "body": (0, 0, 0)}),
    (1.28, "o", {"topple": 84.5, "girth": (1.07, 0.90, 1.0)}),
    (1.40, "i", {"topple": 90.0, "girth": (1.02, 0.98, 1.0), "chest": (0, 0, 0)}),
    (1.70, "i", SPREAD | {"skew": 0.0}),
    (1.80, "o", {"girth": (1.05, 0.95, 1.0)}),
    (2.10, "s", SPREAD | {"skew": 0.0})], lag={"beak_2": 0.05, "beak_4": 0.08, "stalk_l": -0.06, "stalk_r": -0.03})


def build():
    f = Flesh(2.2)
    f.lump((0, 0.8, 29.3), (10.2, 7.9, 11.9), "chest")
    f.lump((0, -1.2, 20.2), (10.1, 7.0, 8.7), "hips")
    f.limb([(-5.6, -0.2, 34.6), (5.6, -0.2, 34.6)], (5.4, 5.4), "chest")
    for x, y, z, r, b in ((-8.4, -2.5, 24, 2.6, "hips"), (8.6, 1.5, 25, 2.8, "hips"), (3.5, 6.6, 31, 3.4, "chest"), (-5, 6.0, 25, 3.0, "hips"), (-7.6, 3.5, 34, 2.8, "chest"), (0.5, -6.6, 17.4, 2.7, "hips")):
        f.lump((x, y, z), (r, r * 0.8, r * 1.25), b, 1.6)  # swellings under the hide
    feet, creases = [], []
    for s, k in ((1, "l"), (-1, "r")):
        f.limb([(s * 5.5, 0, 17), (s * 6.0, 0, 9)], (4.7, 4.0), f"thigh_{k}", 1.6)
        f.limb([(s * 6.0, 0, 9), (s * 6.4, 0.8, 3.9)], (4.0, 3.8), f"shin_{k}", 1.2)
        # Heavy, uneven rolls of hide: thigh, knee and ankle, set lower on one leg.
        for z, y, r, h, bone in ((13.4 + 0.5 * s, -0.2, 5.55, 2.5, "thigh"), (9.4 - 0.5 * s, 0.3, 5.05, 1.7, "shin"), (6.0 + 0.3 * s, 0.6, 5.25, 1.9, "shin")):
            x = s * lerp(6.4, 5.7, (z - 4) / 12)
            f.lump((x, y, z), (r * 0.94, r, h), f"{bone}_{k}", 0.6)
            creases += [Vector((x + r * 0.88 * sin(a), y - r * 0.94 * cos(a), z - h * 0.86)) for a in (i * TAU / 9 for i in range(9))]
        f.limb([(s * 6.5, 2.7, 3.1), (s * 7.2, -3.0, 2.2)], (3.6, 2.8), f"foot_{k}", 1.2)
        # Three toes; the outer one is the largest, as in the plate.
        for x, y, r in ((4.4, -6.4, 1.2), (7.6, -7.2, 1.35), (10.6, -5.6, 1.5)):
            f.limb([(s * lerp(7.0, x, 0.35), -2.4, 1.9), (s * x, y, 1.35)], (1.7, r), f"foot_{k}", 0.8)
            feet.append((k, Vector((s * x, y, 1.35)), Vector((s * (x - 7.0) * 0.32, -1, -0.12)).normalized(), r))
    for k in PINCERS:
        f.limb(LINES[f"pincer_{k}"], [2.8, 2.95, 2.25, 2.6, 2.05, 2.45, 2.0, 2.45, 2.1, 2.5], SEGS[f"pincer_{k}"], 0.55)
    mouths = []
    for i, path in BEAKS.items():
        line = LINES[f"beak_{i}"]
        f.limb(line, [3.2, 2.95, 2.4, 2.55, 2.0, 2.3, 1.9, 2.2, 1.85, 1.75], SEGS[f"beak_{i}"], 0.5)
        # The snout: a long upper lip and a short lower one, held apart.
        end, tip = line[-1], Vector(path[-1])
        d, far = (tip - end).normalized(), (tip - end).length + 0.7
        up = HINGE[f"beak_{i}"].cross(d)
        up = up if up.z > 0 or abs(d.z) > 0.75 else -up
        f.limb([end + up * 0.55, end + d * far * 0.55 + up * 0.80, end + d * far + up * 0.42], (1.25, 0.85, 0.24), f"beak_{i}_3", 0.45)
        f.limb([end - up * 0.60, end + d * far * 0.50 - up * 0.92, end + d * far * 0.84 - up * 0.72], (1.10, 0.66, 0.20), f"jaw_{i}", 0.40)
        for t, r in ((0.95, 0.42), (0.66, 0.40)):
            f.cut(end + d * far * t - up * 0.12, (r * 1.5, r * 1.5, r) if abs(d.z) < 0.75 else (r * 1.5, r, r * 1.5), 0.22)
        mouths += [end + d * far * 0.95 + up * 0.4, end + d * far * 0.80 - up * 0.7]
    for k in STALKS:
        f.limb(LINES[f"stalk_{k}"], [1.8, 1.2, 0.95, 0.80, 0.92, 0.74, 0.86, 0.95, 1.30], SEGS[f"stalk_{k}"], 0.7)

    # Folds of hide lap over the shoulders and the back.
    for bone, z, dip, wide in (("chest", 35.4, 1.6, 100), ("chest", 31.4, 2.2, 112), ("chest", 27.6, 1.4, 92), ("hips", 20.6, -1.2, 80)):
        arc = [math.radians(180 + wide * (i / 6 - 1)) for i in range(13)]
        line = [f.on((0, 0.5, z - dip * cos(a) * -1 + 0.35 * sin(a * 5)), (sin(a), -cos(a), 0)) for a in arc]
        f.limb([p - q * 0.75 for p, q in line], [0.35 + 1.0 * sin(pi * (0.08 + 0.84 * i / 12)) ** 0.7 for i in range(13)], bone, 0.45)
        creases += [p + q * 0.1 - Vector((0, 0, 1.15)) for p, q in line[1:-1]]

    # The mouth is a tall slot, set high between the stalks.
    lips = Vector((0, -6.6, 35.0))
    f.cut(lips + Vector((0, 0.6, -0.3)), (2.3, 4.6, 3.9), 0.5)
    ring = []
    for i in range(20):
        a = i * TAU / 20
        q = Vector((2.45 * cos(a), 0, 4.0 * sin(a)))
        p, _ = f.on(lips + Vector((q.x * 1.15, 5.2, q.z * 1.08 - 0.3)), (0, -1, 0))
        ring.append(p)

    # Scars wander down the flanks and legs; pits and sores sit between them.
    # Each is (bone, points as (centre height, degrees from the front)).
    scars = []
    down = lambda z0, z1, a, bend, n=6: tuple((lerp(z0, z1, i / (n - 1)), a + bend * sin(i * 1.3 + a) + 3 * sin(i * 2.9)) for i in range(n))
    for bone, path in (("chest", down(37, 27, 92, 5)), ("hips", down(26, 15, 86, 6)), ("chest", down(36, 28, -96, 5)), ("hips", down(27, 16, -84, 7)), ("hips", ((18.5, -46), (17.6, -34), (17.2, -20), (17.5, -8), (18.3, 4))),
                       ("chest", down(34, 26, 168, 8)), ("hips", down(25, 17, 192, 7)), ("hips", ((21.5, 26), (20.4, 36), (20.0, 47), (20.6, 58)))):
        scars.append((bone, [f.on((0, 0, z), (sin(math.radians(a)), -cos(math.radians(a)), 0)) for z, a in path]))
    for s, k in ((1, "l"), (-1, "r")):
        for bone, path in ((f"thigh_{k}", ((14.5, 78), (13, 84), (11.4, 80), (9.8, 86))), (f"shin_{k}", ((5.6, 100), (5.2, 74), (5.3, 48), (5.8, 22)))):
            scars.append((bone, [f.on((s * 6, 0, z), (s * sin(math.radians(a)), -cos(math.radians(a)), 0)) for z, a in path]))
    pits = [(bone, *f.on((x, 0, z), (sin(math.radians(a)), -cos(math.radians(a)), 0)), r) for bone, x, z, a, r in (
        ("hips", 0, 25.5, -52, 0.85), ("hips", 0, 19.5, 6, 0.8), ("hips", 0, 23.2, 55, 0.65), ("chest", 0, 30, -112, 0.8), ("chest", 0, 31, 140, 0.9), ("hips", 0, 22, 150, 0.75), ("hips", 0, 20, -140, 0.8), ("chest", 0, 36, 200, 0.7),
        ("thigh_l", 6, 12.4, 10, 0.75), ("thigh_r", -6, 11.4, -24, 0.7), ("shin_l", 6.2, 7.2, -14, 0.6), ("shin_r", -6.2, 6.8, 8, 0.75), ("thigh_l", 6, 11, 150, 0.7), ("thigh_r", -6, 13, 170, 0.7))]
    cuffs = [LINES[f"pincer_{k}"][-1] for k in PINCERS]
    paints(cuffs, [p for _, path in scars for a, b in zip(path, path[1:]) for p in (a[0], a[0].lerp(b[0], 0.5))], ring[::3], mouths, [p for _, p, _, _ in pits], creases, [p + d * r for _, p, d, r in feet])

    arm = rig("rig", BONES)
    m = Mesh(R)
    f.skin(m, HIDE, 0.44, 10600, soft=0.55, floor=0.0, inside=WET)

    m.bone = "chest"
    rows = []
    for i, p in enumerate(ring):
        d = (ring[(i + 1) % 20] - ring[i - 1]).normalized()
        side = (p - lips - Vector((0, 5, 0))).cross(d).cross(d).normalized()
        up = d.cross(side)
        rows.append([m.v(p + (side * cos(j * TAU / 7) + up * sin(j * TAU / 7)) * (0.55 + 0.07 * sin(i * 2.7))) for j in range(7)])
    m.grid([*rows, rows[0]], WET, wrap=True)
    for i in range(22):  # thin teeth all round, pointing inwards
        t = i * 20 / 22
        p = ring[int(t)].lerp(ring[(int(t) + 1) % 20], t % 1)
        d = (Vector((0, p.y + 0.4, 34.7)) - p).normalized()
        long = 1.25 + 0.35 * sin(i * 3.9)
        horn(m, [p - d * 0.2, p + d * 0.55 * long + Vector((0, -0.3, 0)), p + d * 1.15 * long], 0.30, HORN, 5)

    for bone, path in scars:
        m.bone = bone
        pts = sweep([p - q * 0.10 for p, q in path], 11)
        pts = [f.on(p - Vector(f.normal(np.array(p)[None])[0]) * 1.0, f.normal(np.array(p)[None])[0])[0] for p in pts]
        m.tube(pts, lambda t: max(0.05, 0.50 * sin(pi * min(1, max(0, 0.04 + 0.92 * t))) ** 0.6 * (1 + 0.40 * sin(t * 17) + 0.2 * sin(t * 41))), HIDE, sides=5)
    for bone, p, q, r in pits:
        m.bone = bone
        m.xf = Matrix.Translation(p) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m.lathe([(-0.5, r * 2.0), (0.02, r * 1.5), (0.22, r * 1.12), (0.05, r * 0.85), (-0.25, r * 0.6)], HIDE, axis="z", sides=11, caps=False, flow=1)
        m.lathe([(-0.25, r * 0.61), (-0.42, 0.0)], WET, axis="z", sides=11, caps=False, flow=1)
        m.xf = Matrix()

    # Crab pincers: a deep fixed finger and a slimmer one, notched inside.
    for k, (_, tip) in PINCERS.items():
        line = LINES[f"pincer_{k}"]
        end, d = line[-1], (Vector(tip) - line[-1]).normalized()
        wide = d.cross(Vector((0, 0, 1))).normalized()
        s = 1 if k == "l" else -1
        for t, thick, out, size, bone in ((s, 2.05, 1.55, 1.32, f"pincer_{k}_3"), (-s, 1.6, 1.45, 1.14, f"thumb_{k}")):
            m.bone = bone
            long = (Vector(tip) - end).length * size
            path = sweep([end - d * 0.8 + wide * t * 0.85, end + d * long * 0.32 + wide * t * (1.0 + out), end + d * long * 0.72 + wide * t * (0.7 + out * 0.8), end + d * long + wide * t * 0.30], 14)
            rows, flat_ = [], wide.cross(d).normalized()
            for i, p in enumerate(path):
                q = i / 14
                r = max(0.03, thick * (1 - q ** 2.3) ** 0.9)
                along = (path[min(14, i + 1)] - path[max(0, i - 1)]).normalized()
                inner = (-wide * t + along * along.dot(wide * t)).normalized()
                tooth = [0.0, 0.42, 0.10][i % 3] * (0.15 < q < 0.90)  # the notches
                ring_ = []
                for j in range(9):
                    a = j * TAU / 9
                    c = cos(a)
                    ring_.append(m.v(p + inner * c * r * ((1.0 - tooth) if c > 0.3 else 1.0) + flat_ * sin(a) * r * (0.62 if c < 0 else 0.62 * (1 - 0.45 * c))))
                rows.append(ring_)
            turn = (Vector(inner).cross(flat_)).dot(along) < 0
            m.grid(rows, HORN, wrap=True, flip=turn)
            m.f(rows[-1] if not turn else rows[-1][::-1], HORN)
        m.bone = f"pincer_{k}_3"
        m.tube([end - d * 1.6, end - d * 0.7, end - d * 0.1, end + d * 0.45, end + d * 0.75], lambda t: [2.15, 2.75, 2.55, 2.35, 1.5][round(t * 4)], HIDE, sides=16)

    # Stalks end in a knob with three small claws.
    for k in STALKS:
        line = LINES[f"stalk_{k}"]
        m.bone = f"stalk_{k}_2"
        d = ((line[-1] - line[-2]).normalized() + Vector((0, 0, 0.8))).normalized()
        a, b = Vector((1, 0, 0)), Vector((1, 0, 0)).cross(d).normalized()
        for i in range(3):
            o = a * cos(i * TAU / 3) + b * sin(i * TAU / 3)
            horn(m, [line[-1] + o * 0.6 + d * 0.4, line[-1] + o * 1.05 + d * 1.6, line[-1] + o * 0.75 + d * 2.6], 0.46, HORN, 7)

    for k, p, d, r in feet:
        m.bone = f"foot_{k}"
        horn(m, [p - d * 0.3 + Vector((0, 0, 0.25)), p + d * (r + 0.7) + Vector((0, 0, 0.25)), p + d * (r + 2.4) + Vector((0, 0, -0.95))], r * 0.82, HORN, 9)

    ob = m.object(arm)
    part_seams(ob)
    bake([ob], 1024, occlusion=4)

    act(arm, "idle", 3.2, idle, loop=True)
    act(arm, "walk", 1.9, walk, loop=True)
    act(arm, "grab", 1.95, lambda t: solve(GRAB(t)))
    act(arm, "slam", 1.65, lambda t: solve(SLAM(t)))
    act(arm, "die", 2.2, lambda t: solve(DIE(t)))
    hold(arm, "dead", solve(SPREAD))


MODELS = {R: (build, {"kind": "alien", "space": "city", "status": "pilot", "covers": ["CITY_OVERSPAWN"], "rig": "own",
                      "inferred": ["crown behind the stalks", "soles", "motion between the original frames"]})}
USES = ["creature_parts.py", "flesh_parts.py"]

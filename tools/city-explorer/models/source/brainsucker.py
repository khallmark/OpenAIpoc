"""Brainsucker. The 02BRSUCK plate gives the brow, ribbed trunk, pores and
pointed legs; the sprites give the size, the low stance and every action."""

from flesh_parts import *

R = "brainsucker"
HIDE, WET, EYE = f"{R}.hide", f"{R}.gill", f"{R}.eye.gill"
RIND, CREEPER = f"{R}.pod.hide", f"{R}.pod.vein"

# hip, knee and tip of each leg in the plate's stance
LEGS = {
    "fl": ((1.5, -1.9, 4.1), (3.1, -2.7, 4.3), (3.4, -3.3, 0.0)),
    "fr": ((-1.5, -1.9, 4.1), (-3.1, -2.7, 4.3), (-3.4, -3.3, 0.0)),
    "rl": ((1.7, 1.5, 4.1), (3.5, 2.1, 4.2), (3.8, 2.5, 0.0)),
    "rr": ((-1.7, 1.5, 4.1), (-3.5, 2.1, 4.2), (-3.8, 2.5, 0.0)),
}
# The pod it hatches from, as height and radius. The rest pose parks it clear of the
# body, and only the hatch clip brings it in.
POD, PARK = [(0.0, 2.75), (0.35, 3.30), (1.0, 3.55), (1.9, 3.50), (3.0, 3.05), (4.3, 2.35), (5.5, 1.60), (6.4, 0.95), (6.9, 0.45), (7.05, 0.05)], (0, 0, 20)
TRUNK = [(0, -4.35, 4.75), (0, -5.0, 3.8), (0, -5.15, 2.9), (0, -5.0, 1.8)]
BONES = {"root": (None, (0, 0, 0), (0, 0, 1)), "hips": ("root", (0, 0.4, 4.6), (0, 0.4, 6.6)), "dome": ("hips", (0, 0.4, 4.6), (0, 0.4, 7.6)),
         "head": ("hips", (0, -1.8, 5.4), (0, -4.3, 5.0)), "trunk_1": ("head", TRUNK[0], TRUNK[1]), "trunk_2": ("trunk_1", TRUNK[1], TRUNK[2]), "trunk_3": ("trunk_2", TRUNK[2], TRUNK[3])}
BONES["pod"] = ("root", PARK, (0, 0, 22))
for _k, (_hip, _knee, _tip) in LEGS.items():
    BONES[f"thigh_{_k}"] = ("hips", _hip, _knee)
    BONES[f"shin_{_k}"] = (f"thigh_{_k}", _knee, _tip)


def paints(pores, eyes):
    def hide(n, c, r):
        s = Skin(n, c, r)
        side = n.math("ABSOLUTE", s.x)
        leg = s.mul(s.ramp(side, 2.3, 3.0), s.ramp(s.z, 5.2, 4.6))
        trunk = s.mul(s.ramp(s.y, -3.3, -4.3), s.ramp(side, 2.2, 1.5))
        # Dark on the crown, ochre on the flanks, pale below.
        s.over(s.mul(s.ramp(s.z, 4.9, 3.0), s.inv(leg)), 0xBE8638, 0.8)
        # The plate's crown is nearly black from the brow over the whole dome, and
        # breaks up into red brown above the gold flanks. The sprites look down
        # on gold, so a few patches show through behind.
        crown = s.mul(s.ramp(s.add(s.add(s.z, s.mul(s.y, 0.14)), s.mul(s.n.noise(0.8, 4), 1.6)), 5.1, 6.7), s.add(0.80, s.mul(s.blot(0.8, 0.25, 0.60), 0.20)))
        gold = s.mul(s.ramp(s.add(s.z, s.mul(s.y, 0.20)), 6.2, 7.8), s.ramp(s.add(s.y, s.mul(s.n.noise(0.9, 3), 1.6)), -0.2, 2.0), s.blot(0.55, 0.48, 0.62))
        skirt = s.mul(s.ramp(s.add(s.z, s.mul(s.y, 0.16)), 3.9, 5.4), s.inv(leg), s.inv(trunk), s.blot(0.6, 0.30, 0.58))
        s.over(skirt, 0x742A12, 0.85)
        s.over(s.blot(0.9, 0.46, 0.66), 0x763612, 0.6)
        s.over(s.mul(s.blot(1.7, 0.52, 0.70), s.ramp(s.z, 7.5, 5.5)), 0xCC9440, 0.50)
        s.over(s.mul(trunk, s.ramp(s.z, 5.2, 2.2)), 0xC8924A, 0.75)
        s.over(s.mul(leg, s.ramp(s.z, 1.7, 3.9)), 0x66260F, 0.88)
        s.over(s.mul(s.ramp(side, 1.9, 2.4), s.ramp(s.add(s.z, s.mul(s.n.noise(1.4, 3), 0.9)), 2.3, 1.2)), 0xCEA268, 0.85)
        # Ribs cross the trunk; finer wrinkles run round the legs and brow.
        ribs = s.folds(s.add(s.z, s.mul(s.mul(s.x, s.x), 0.16)), 31.0, 1.7, 1.3)
        rib = s.mul(trunk, s.ramp(s.z, 1.6, 2.4), s.ramp(s.z, 5.4, 4.6))
        s.over(s.mul(rib, s.inv(ribs), s.add(0.45, s.mul(s.blot(1.6, 0.35, 0.65), 0.55))), 0x4E200C, 0.62)
        legs = s.folds(s.z, 26.0, 1.9, 1.1)
        s.over(s.mul(leg, s.inv(legs), s.ramp(s.z, 0.4, 1.4)), 0x44180A, 0.45)
        grain = s.beads(5.2)
        fine = s.folds(s.add(s.mul(s.z, 0.75), s.mul(s.y, 0.65)), 19.0, 3.4, 0.8)
        rest = s.mul(s.inv(rib), s.inv(leg))
        s.over(s.mul(rest, s.inv(fine)), 0x4E240C, 0.34)
        s.aged(grain, 0x2E0F08, 0xF0C06A, low=0.70, high=0.40)
        s.over(crown, 0x140A06, 0.95)
        s.over(s.mul(crown, s.ramp(grain, 0.62, 0.95)), 0x4A2010, 0.40)
        s.over(gold, 0xA86C2A, 0.50)
        s.over(s.ramp(grain, 0.55, 0.25), 0x4A220C, 0.35)
        sore = s.near(pores, 0.30, 0.78)
        s.over(sore, 0x8E3018, 0.72)
        s.over(s.near(eyes, 0.40, 0.80), 0x4A1C0E, 0.80)
        s.raise_(s.mul(rib, ribs), 1.0)
        s.raise_(s.mul(leg, legs), 0.45)
        s.raise_(s.mul(rest, fine), 0.5)
        s.raise_(grain, 0.30)
        s.gloss(s.blot(1.3, 0.4, 0.7), 0.12)
        s.gloss(crown, 0.34)
        s.scales(5.0, 0x1C0905, 0xFFE0A0, dark=0.72, lit=0.95, where=s.inv(s.mul(rib, 0.75)), depth=0.8, stretch=(0.8, 0.8, 2.3))
        s.over(s.mul(trunk, s.ramp(s.z, 3.2, 4.8), s.ramp(s.z, 6.1, 5.3), s.blot(1.1, 0.30, 0.62)), 0x8A3814, 0.35)
        # Bright gold wherever the crown does not cover it, as lit in the plate.
        s.c = n.mix(s.inv(crown), s.c, (1.75, 1.70, 1.60), "MULTIPLY")
        s.over(crown, 0x120805, 0.40)  # still nearly black under the scales
        return s.done(0.13)

    def rind(n, c, r):
        """The Brainsucker Pod of the UFOpaedia: a gold crown over dark green."""
        s = Skin(n, c, r)
        s.over(s.ramp(s.add(s.z, s.mul(s.n.noise(0.9, 3), 1.8)), PARK[2] + 5.0, PARK[2] + 2.2), 0x15220E, 0.95)
        s.over(s.blot(0.8, 0.45, 0.66), 0x6E5418, 0.45)
        s.raise_(s.beads(4.0), 0.5)
        s.scales(6.0, 0x0C1406, 0xFFE8A0, dark=0.60, lit=0.50)
        return s.done(0.08)

    material(RIND, 0xB48A34, 0.36, custom=rind, grime=(0x060A04, 0.4), bevel=0, grime_size=0.6)
    material(CREEPER, 0x9A6228, 0.36, vary=(0x5E3812, 1.4, 0.6), grime=(0x120A04, 0.6), bevel=0, grime_size=0.4)
    material(HIDE, 0xC87028, 0.40, custom=hide, grime=(0x200A05, 0.85), bevel=0, grime_size=0.9)
    material(WET, 0x4A1410, 0.25, vary=(0x120404, 1.6, 0.8), grime=(0x080202, 0.9), bevel=0, grime_size=0.5)
    material(EYE, 0x8E2E40, 0.08, vary=(0x64162A, 1.6, 0.9), grime=(0x120408, 0.9), bevel=0, grime_size=0.5)


def solve(v):
    """Turn one moment of a clip into bones; feet are planted in the world."""
    body = carry(BONES, "hips", v["tilt"], v["body"])
    pose = {"hips": {"turn": v["tilt"], "move": v["body"]}, "dome": {"turn": v.get("sway", (0, 0, 0)), "size": v.get("dome", (1, 1, 1))}, "head": {"turn": v["head"], "size": v.get("face", (1, 1, 1))}}
    wide, tall, x, y, lean = v.get("pod", (0, 0, 0, 0, 0))
    pose["pod"] = {"size": (max(0.002, wide), max(0.002, wide), max(0.002, tall)), "turn": (lean, 0.6 * lean, 0), "move": (x - PARK[0], y - PARK[1], 0.05 - PARK[2])}
    for i, a in enumerate(v["trunk"], 1):
        pose[f"trunk_{i}"] = {"turn": (a, 0, v.get("curl", 0) * i * 0.5), "size": v.get(f"gulp{i}", (1, 1, 1))}
    for k in LEGS:
        s = 1 if k[1] == "l" else -1
        pose |= reach(BONES, f"thigh_{k}", f"shin_{k}", v[k], v.get("knee", (s, 0.45 if k[0] == "f" else -0.45, 0.35)) if "knee_" + k not in v else v["knee_" + k], body)
    return pose


LOW = {"body": (0.3, -0.45, -0.45), "tilt": (0, 0, 0), "head": (-16, 0, 0), "trunk": (7, 8, 10), "curl": 0, "sway": (0, 0, 0), "dome": (1, 1, 1),
       "fl": (1.8, -2.6, 0.3), "fr": (-1.4, -3.7, 0), "rl": (3.0, 3.6, 0), "rr": (-2.9, 3.4, 0)}
HANG = LOW | {"body": (0, 1.9, 0.55), "head": (6, 0, 0), "trunk": (0, 0, 0), "fl": (3.0, -0.9, 0.0), "fr": (-3.0, -0.9, 0.0), "rl": (3.3, 3.9, 0), "rr": (-3.3, 3.9, 0)}
FLAT = LOW | {"body": (0.2, -1.2, -3.55), "tilt": (3, 5, 4), "head": (-20, 6, -9), "trunk": (-26, -14, -10), "curl": 9, "dome": (1.12, 1.16, 0.34), "face": (1.1, 1.0, 0.62),
              "fl": (3.0, -5.6, 0.25), "fr": (-4.6, -3.3, 0.25), "rl": (5.0, 3.4, 0.25), "rr": (-3.7, 4.8, 0.25)}


def idle(x):
    """It sniffs about; the weight drifts from side to side, and one foot taps."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    tap = max(0, sin(TAU * 4 * (x - 0.55))) * (0.55 < x < 0.80)
    return solve(LOW | {"body": (0.3 + 0.16 * w(1), -0.45 + 0.05 * w(2), -0.45 + 0.06 * w(2, 0.2)), "tilt": (0.8 * w(2, 0.1), 1.8 * w(1, -0.06), 0),
                        "head": (-16 + 2.5 * w(2, 0.3), 0, 7 * w(1, 0.2)), "trunk": (7 + 5 * w(3, 0.05), 8 + 8 * w(3, -0.07), 10 + 11 * w(3, -0.19)), "curl": 8 * w(2, 0.4),
                        "dome": (1 + 0.018 * w(2), 1 + 0.012 * w(2), 1 + 0.03 * w(2)), "sway": (1.0 * w(2, -0.1), -1.3 * w(1, -0.16), 0),
                        "fl": (1.8 + 0.25 * tap, -2.6 - 0.5 * tap, 0.05 + 0.8 * tap)})


def walk(x):
    """A quick skitter on diagonal pairs. Each foot stays down for more than
    half of the cycle, and the heavy dome trails behind every step."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    feet = {}
    for k, (px, py, at) in {"fl": (1.9, -2.7, 0.0), "fr": (-1.7, -2.9, 0.53), "rl": (3.0, 3.0, 0.47), "rr": (-2.9, 3.0, 0.98)}.items():
        t = (x + at) % 1
        if t < 0.58:
            feet[k] = (px, py - 1.15 + 2.3 * t / 0.58, 0)
        else:
            q = (t - 0.58) / 0.42
            feet[k] = (px * (1 + 0.10 * sin(pi * q)), py + 1.15 - 2.3 * EASE["s"](q), 1.25 * sin(pi * q ** 0.8))
    return solve(LOW | feet | {"body": (0.3 + 0.16 * w(1, 0.1), -0.45, -0.42 + 0.17 * w(2, 0.14)), "tilt": (1.6 * w(2, 0.3), 3.0 * w(1, 0.02), 2.6 * w(1, 0.25)),
                               "head": (-15 + 2.6 * w(2, 0.05), 0, -3.4 * w(1, 0.16)), "trunk": (7 + 3 * w(2, 0.0), 8 + 6 * w(2, -0.12), 10 + 9 * w(2, -0.24)), "curl": 5 * w(1, -0.1),
                               "sway": (-1.8 * w(2, 0.18), -2.4 * w(1, -0.12), 0), "dome": (1, 1, 1 - 0.025 * w(2, 0.02))})


def jump(x):
    """In the air: the legs dangle and the trunk feels for a head."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    c = lambda k, p=0.0: w(k, p) - w(0, p)
    return solve(HANG | {"body": (0, 1.9, 0.55 + 0.10 * c(1)), "tilt": (1.6 * c(1, 0.1), 1.2 * c(1, 0.3), 0), "trunk": (4 * c(1, 0.2), 6 * c(1, 0.05), 9 * c(1, -0.1)),
                         "fl": (3.0, -0.9 + 0.35 * c(1, 0.1), 0.25 * c(1, 0.6)), "fr": (-3.0, -0.9 + 0.35 * c(1, 0.5), 0.2 * c(1, 0.2)),
                         "rl": (3.3, 3.9 + 0.3 * c(1, 0.35), 0.2 * c(1, 0.8)), "rr": (-3.3, 3.9 + 0.3 * c(1, 0.8), 0.25 * c(1, 0.4))})


def suck(x):
    """Clamped on a head: it grips, and gulps run up the trunk to the dome."""
    beat = lambda p: max(0, sin(TAU * (x + p))) ** 2
    zero = lambda p: beat(p) - max(0, sin(TAU * p)) ** 2
    g = lambda p: (1 + 0.30 * beat(p), 1 + 0.12 * beat(p), 1 + 0.30 * beat(p))
    pull = zero(0.05)
    return solve(HANG | {"body": (0, 1.9 - 0.15 * pull, 0.55 - 0.42 * pull), "tilt": (4 * pull, 1.5 * sin(TAU * x), 0), "head": (6 + 5 * pull, 0, 0), "trunk": (2 * pull, -3 * pull, -4 * pull),
                         "gulp3": g(0.12), "gulp2": g(-0.04), "gulp1": g(-0.20), "dome": (1 + 0.05 * zero(-0.38), 1 + 0.05 * zero(-0.38), 1 + 0.07 * zero(-0.38)),
                         "fl": (3.0 - 0.45 * pull, -0.9, 0.25 * pull), "fr": (-3.0 + 0.45 * pull, -0.9, 0.25 * pull), "rl": (3.3 - 0.4 * pull, 3.9 - 0.2 * pull, 0), "rr": (-3.3 + 0.4 * pull, 3.9 - 0.2 * pull, 0)})


# Crouch, spring, throw the front legs out, then swing under them.
LEAP = track([
    (0.00, "l", LOW),
    (0.05, "s", {"body": (0.1, 0.2, 0.25), "fl": (2.9, -2.6, 0), "fr": (-2.6, -3.0, 0), "rl": (3.4, 3.6, 0), "rr": (-3.3, 3.5, 0)}),
    (0.16, "o", {"body": (0, 0.55, -1.75), "tilt": (5, 0, 0), "head": (-14, 0, 0), "dome": (1.05, 1.04, 0.92), "fl": (3.3, -3.6, 0), "fr": (-3.1, -3.8, 0), "rl": (3.6, 4.4, 0), "rr": (-3.5, 4.3, 0)}),
    (0.26, "s", {"body": (0, 0.7, 1.3), "tilt": (-8, 0, 0), "dome": (0.96, 0.97, 1.08), "fl": (2.6, -2.2, 0.6), "fr": (-2.4, -2.6, 0.4), "rl": (3.0, 3.9, 0), "rr": (-2.9, 3.8, 0)}),
    (0.36, "s", {"body": (0, 0.9, 1.5), "tilt": (-20, 0, 0), "head": (-8, 0, 0), "trunk": (-8, -10, -12), "fl": (2.0, -5.0, 3.2), "fr": (-1.7, -5.4, 3.6), "rl": (2.7, 4.6, 0), "rr": (-2.6, 4.5, 0.1)}),
    (0.45, "o", {"body": (0, 1.3, 1.9), "tilt": (-30, 0, 0), "dome": (1, 1, 1), "fl": (1.7, -6.0, 7.4), "fr": (-1.5, -6.3, 7.8), "rl": (2.4, 4.6, 0.7), "rr": (-2.4, 4.4, 1.0)}),
    (0.58, "s", {"body": (0, 1.8, 1.4), "tilt": (-14, 0, 0), "head": (2, 0, 0), "fl": (2.6, -4.2, 4.0), "fr": (-2.5, -4.5, 4.4), "rl": (2.7, 2.4, 0.9), "rr": (-2.6, 2.2, 1.2)}),
    (0.86, "b", HANG)], lag={"trunk": 0.05, "dome": 0.03, "head": 0.02})

# It rears, topples on its belly and empties like a sack.
DIE = track([
    (0.00, "l", LOW | {"face": (1, 1, 1)}),
    (0.18, "o", {"body": (0.2, 1.0, 1.0), "tilt": (-34, 6, 0), "head": (-14, 0, 8), "trunk": (-20, -20, -24), "dome": (0.96, 1.0, 1.05), "fl": (2.4, -6.2, 6.4), "fr": (-2.8, -5.6, 5.2), "rl": (2.8, 3.0, 0), "rr": (-2.7, 3.2, 0)}),
    (0.30, "s", {"body": (0.3, 0.6, 0.9), "tilt": (-28, 9, 2)}),
    (0.52, "i", {"body": (0.3, -1.3, -2.5), "tilt": (12, 8, 5), "head": (-22, 4, -8), "trunk": (-10, 6, 12), "dome": (1.0, 1.0, 1.02), "fl": (2.7, -6.2, 0.3), "fr": (-4.3, -4.0, 0.3), "rl": (4.2, 3.2, 0.2), "rr": (-3.4, 4.2, 0.2)}),
    (0.62, "o", {"body": (0.3, -1.2, -3.2), "tilt": (6, 7, 5), "dome": (1.16, 1.14, 0.62), "face": (1.06, 1, 0.8)}),
    (0.74, "s", {"body": (0.25, -1.2, -2.95), "dome": (1.06, 1.08, 0.72)}),
    (1.40, "o", FLAT)], lag={"trunk": 0.06, "head": 0.03})

# Knocked over: it rolls on its side, kicks, and the legs curl in like a spider's.
CURL = LOW | {"body": (1.7, 0.4, -1.75), "tilt": (9, 128, 10), "head": (16, 0, 8), "trunk": (26, 30, 32), "curl": 0,
              "fl": (-2.2, -2.7, 0.5), "fr": (-1.5, -3.2, 4.9), "rl": (-2.6, 2.2, 0.6), "rr": (-1.8, 1.7, 4.7), "knee_fl": (-0.9, -0.5, 0.7), "knee_fr": (0.1, -0.5, 1), "knee_rl": (-0.9, 0.5, 0.7), "knee_rr": (0.1, 0.5, 1)}
DOWN = track([
    (0.00, "l", LOW),
    (0.14, "o", {"body": (0.7, 0, 0.3), "tilt": (-4, 26, 4), "fr": (-1.2, -3.8, 1.4), "rr": (-2.4, 3.2, 1.6)}),
    (0.40, "i", {"body": (1.6, 0.3, -1.3), "tilt": (5, 140, 6), "dome": (1, 1, 1), "fl": (-3.6, -4.2, 1.6), "fr": (-2.6, -4.6, 6.4), "rl": (-3.8, 3.4, 1.9), "rr": (-2.4, 3.2, 6.8),
                  "knee_fl": (-0.9, -0.5, 0.7), "knee_fr": (0.1, -0.5, 1), "knee_rl": (-0.9, 0.5, 0.7), "knee_rr": (0.1, 0.5, 1)}),
    (0.52, "o", {"tilt": (7, 119, 9), "dome": (1.04, 1.03, 0.92), "body": (1.65, 0.35, -1.7)}),
    (0.70, "s", {"tilt": (8, 133, 10), "fl": (-2.7, -3.5, 1.2), "rr": (-2.4, 2.4, 5.7)}),
    (1.20, "s", CURL | {"dome": (1.02, 1.02, 0.95)})], lag={"trunk": 0.08},
    base={"knee_fl": (1, 0.45, 0.35), "knee_fr": (-1, 0.45, 0.35), "knee_rl": (1, -0.45, 0.35), "knee_rr": (-1, -0.45, 0.35)})

# Out of the pod: folded flat, one shove, then it shakes itself upright.
PACK = LOW | {"body": (0, 0, -2.0), "tilt": (6, 0, 0), "head": (14, 0, 0), "trunk": (24, 26, 28), "dome": (0.90, 0.92, 0.86), "fl": (1.7, -2.4, 0.5), "fr": (-1.7, -2.4, 0.5), "rl": (1.9, 1.9, 0.5), "rr": (-1.9, 1.9, 0.5)}
HATCH = track([
    (0.00, "l", PACK | {"pod": (1.0, 1.0, 1.6, 0.6, 0)}),
    (0.16, "s", {"body": (0, 0.1, -2.25), "dome": (0.96, 0.96, 0.76), "pod": (1.10, 0.92, 1.7, 0.7, 2)}),
    (0.36, "o", {"pod": (1.12, 0.46, 3.9, 2.6, 6), "body": (0, -0.5, 0.35), "tilt": (-9, 0, 0), "head": (-4, 0, 0), "dome": (0.95, 0.96, 1.10), "fl": (2.4, -3.2, 0), "fr": (-2.3, -3.0, 0), "rl": (2.6, 2.8, 0), "rr": (-2.5, 2.7, 0)}),
    (0.52, "i", {"pod": (0.95, 0.16, 4.2, 2.9, 0), "body": (0.1, -0.45, -0.95), "tilt": (3, 3, 0), "dome": (1.04, 1.04, 0.94), "trunk": (4, -4, -8)}),
    (0.64, "s", {"pod": (0.90, 0.14, 4.2, 2.9, 0), "tilt": (0, -5, -5), "head": (-18, 0, 9)}),
    (0.76, "s", {"tilt": (0, 4, 4), "head": (-18, 0, -8)}),
    (0.94, "s", {"pod": (0.55, 0.12, 3.9, 2.7, 0)}),
    (1.12, "s", LOW | {"pod": (0.0, 0.0, 3.7, 2.6, 0)})], lag={"trunk": 0.05, "dome": 0.02})


def build():
    f = Flesh(0.8)
    f.lump((0, 0.4, 5.62), (3.02, 3.15, 2.92), "dome")
    f.lump((0, 0.2, 4.05), (2.2, 2.6, 1.45), "hips")
    for s in (-1, 1):  # swollen temples, where the pores sit
        f.lump((s * 1.95, -1.35, 6.05), (1.12, 1.25, 1.05), "dome")
        f.limb([(s * 0.14, -5.86, 4.86), (s * 0.72, -5.78, 5.22), (s * 1.50, -4.95, 5.78)], (0.24, 0.40, 0.44), "head", 0.13)  # brow
        f.lump((s * 0.95, -4.75, 4.35), (0.58, 0.72, 0.50), "head", 0.30)  # cheek
    f.limb([(0, -1.2, 5.8), (0, -3.1, 5.5), (0, -4.3, 5.05)], (2.1, 1.80, 1.48), "head")
    f.limb(TRUNK, (1.30, 1.10, 0.88, 0.56), ["trunk_1", "trunk_2", "trunk_3"], 0.5)
    for k, (hip, knee, tip) in LEGS.items():
        s = 1 if k[1] == "l" else -1
        mid = tuple(lerp(a, b, 0.42) + c for a, b, c in zip(knee, tip, (s * 0.12, 0, 0)))
        f.limb([hip, knee], (1.0, 0.84), f"thigh_{k}", 0.6)
        f.limb([knee, mid, (tip[0], tip[1], 0.12)], (0.84, 0.62, 0.10), f"shin_{k}", 0.35)

    # Pores: a cluster on each temple and two on the inner side of each leg.
    pores = []
    for s in (-1, 1):
        for turn, up, r in ((44, 32, 0.24), (60, 25, 0.33), (78, 32, 0.30), (66, 8, 0.17), (97, 26, 0.27), (117, 30, 0.23), (136, 24, 0.19)):
            a, b = math.radians(turn), math.radians(up)
            pores.append((*f.on((s * 0.4, -0.2, 5.3), (s * sin(a) * cos(b), -cos(a) * cos(b), sin(b))), r, "dome"))
        for k in ("fl", "rl") if s > 0 else ("fr", "rr"):
            _, knee, tip = LEGS[k]
            for t, r in ((0.26, 0.17), (0.50, 0.22)):
                pores.append((*f.on(Vector(knee).lerp(Vector(tip), t), (-s * 0.75, -1, 0)), r, f"shin_{k}"))
    end = Vector(TRUNK[-1])
    f.cut(end + Vector((0, 0.03, -0.62)), (0.27, 0.27, 0.50), 0.12)
    eyes = []
    for s in (-1, 1):
        p, q = f.on((s * 0.60, -3.4, 4.76), (s * 0.12, -1, 0.0))
        eyes.append((p, q))
        f.cut(p + q * 0.02, (0.40, 0.46, 0.34), 0.14)
    for p, q, r, _ in pores:
        f.cut(p + q * r * 0.30, (r, r, r * 1.2), 0.08)
    paints([p for p, *_ in pores], [p for p, _ in eyes])

    arm = rig("rig", BONES)
    m = Mesh(R)
    f.skin(m, HIDE, 0.14, 13200, soft=0.28, floor=0.0, inside=WET)
    for p, q, r, bone in pores:  # a swollen lip round each pore
        m.bone = bone
        m.xf = Matrix.Translation(p) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m.lathe([(-0.14, r * 1.9), (0.0, r * 1.5), (0.045, r * 1.18), (0.01, r * 0.94), (-0.12, r * 0.88), (-0.14, r * 1.9)], HIDE, axis="z", sides=12, caps=False, flow=1)
    m.xf = Matrix()
    m.bone = "head"
    for p, q in eyes:
        m.ball(p - q * 0.26, 0.36, EYE, 16, 10)
        # A thick, slanted lid closes round it.
        m.xf = Matrix.Translation(p) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-28 if p.x > 0 else 28), 4, "Z")
        m.lathe([(-0.24, 0.66), (0.02, 0.53), (0.12, 0.44), (0.10, 0.36), (-0.08, 0.30)], HIDE, axis="z", sides=16, caps=False, flow=1, squash=(1.12, 0.80))
        m.xf = Matrix()
    m.bone, m.xf = "pod", Matrix.Translation(PARK)
    m.lathe(POD, RIND, axis="z", sides=24, caps=True, flow=1)
    on = lambda a, z: Vector((sin(math.radians(a)), -cos(math.radians(a)), 0)) * (curve(POD, z)[0] + 0.02) + Vector((0, 0, z))
    for turn in (20, 140, 255):  # creepers climb it and fork
        for path, r in (([(4, 0.3), (8, 1.4), (0, 2.6), (6, 3.8), (-4, 5.2)], 0.15), ([(2, 2.4), (18, 3.2), (24, 4.2)], 0.10), ([(7, 1.2), (-14, 1.9), (-22, 3.0)], 0.10)):
            m.tube([on(a + turn, z) for a, z in path], lambda t, r=r: r * (1 - 0.75 * t), CREEPER, sides=6)
    m.xf = Matrix()
    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=1.2)

    act(arm, "idle", 3.2, idle, loop=True)
    act(arm, "walk", 0.62, walk, loop=True)
    act(arm, "leap", 0.96, lambda t: solve(LEAP(t)))
    act(arm, "jump", 1.0, jump, loop=True)
    act(arm, "suck", 1.0, suck, loop=True)
    act(arm, "hatch", 1.2, lambda t: solve(HATCH(t)))
    act(arm, "down", 1.3, lambda t: solve(DOWN(t)))
    act(arm, "die", 1.5, lambda t: solve(DIE(t)))
    hold(arm, "dead", solve(FLAT))


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_BRAINSUCKER"], "rig": "own",
                      "inferred": ["back of the dome", "inside of the pod", "motion between the original frames"]})}
USES = ["creature_parts.py", "flesh_parts.py"]

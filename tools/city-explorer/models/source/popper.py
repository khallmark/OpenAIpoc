"""Popper. The 09POPPER plate gives the skull, slit eyes, maw and purple
veins; its autopsy plate the hunched back, spines, two bent legs and spurred
feet; the sprites give the size, the drooping neck and the run."""

from flesh_parts import *

R = "popper"
HIDE, WET, FANG, EYE = f"{R}.hide", f"{R}.gill", f"{R}.claw", f"{R}.eye.gill"

NECK = [(0, -1.0, 8.9), (0, -3.3, 9.9), (0, -5.5, 9.4), (0, -7.0, 8.2)]
SKULL, MOUTH = Vector((0, -7.55, 7.75)), Vector((0, -8.95, 6.35))
LEGS = {k: ((s * 1.9, 1.5, 6.9), (s * 2.5, -1.5, 4.5), (s * 2.4, 0.9, 1.0), (s * 2.5, -2.3, 0.35)) for s, k in ((1, "l"), (-1, "r"))}
BONES = {"root": (None, (0, 0, 0), (0, 0, 1)), "hips": ("root", (0, 1.6, 7.6), (0, 1.6, 9.6)),
         "neck_1": ("hips", NECK[0], NECK[1]), "neck_2": ("neck_1", NECK[1], NECK[2]), "neck_3": ("neck_2", NECK[2], NECK[3]),
         "head": ("neck_3", NECK[3], (0, -8.6, 6.9)), "jaw": ("head", (0, -7.0, 6.6), (0, -8.6, 5.4))}
for _k, (_hip, _knee, _ankle, _toe) in LEGS.items():
    BONES[f"thigh_{_k}"] = ("hips", _hip, _knee)
    BONES[f"shin_{_k}"] = (f"thigh_{_k}", _knee, _ankle)
    BONES[f"foot_{_k}"] = (f"shin_{_k}", _ankle, _toe)


def paints(eyes, lips):
    def hide(n, c, r):
        s = Skin(n, c, r)
        side = n.math("ABSOLUTE", s.x)
        s.over(s.blot(0.45, 0.38, 0.64), 0x1A6C6A, 0.70)
        s.over(s.blot(1.1, 0.50, 0.68), 0x5EAEAA, 0.50)
        s.over(s.ramp(s.z, 7.2, 4.6), 0x124C4C, 0.60)
        s.over(s.mul(s.ramp(s.z, 3.0, 0.4), s.blot(1.2, 0.4, 0.6)), 0x7A7098, 0.40)  # the sprites' mauve shins
        s.over(s.mul(s.ramp(s.z, 9.6, 11.2), s.blot(0.8, 0.40, 0.62)), 0x94D0C6, 0.35)
        # Swollen veins wander over the hide and branch.
        warp = n.new("VectorMath", {0: n.pos, 1: n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": 0.55, "Detail": 2.0}).outputs["Color"], 1: (2.6, 2.6, 2.6)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]
        far = n.cells(0.36, "DISTANCE_TO_EDGE", vector=warp)
        where = s.blot(0.38, 0.40, 0.52)
        vein, halo = s.mul(s.ramp(far, 0.052, 0.020), where), s.mul(s.ramp(far, 0.18, 0.04), where)
        small = s.mul(s.ramp(n.cells(0.85, "DISTANCE_TO_EDGE", vector=warp), 0.040, 0.014), s.blot(0.5, 0.50, 0.62))
        s.over(halo, 0x0A3038, 0.80)
        grain = s.beads(7.5)
        s.over(s.ramp(grain, 0.55, 0.26), 0x0C3C40, 0.35)
        s.over(s.ramp(grain, 0.80, 0.97), 0xA8F0E4, 0.22)
        s.aged(grain, 0x06262A, 0x9CDCD0, low=0.80)
        s.over(small, 0x6A3A54, 0.80)
        s.over(vein, 0x7A3E58, 0.92)
        s.over(s.mul(vein, s.ramp(far, 0.035, 0.005)), 0xC98A9C, 0.38)
        s.over(s.near(eyes, 0.42, 0.72), 0x5C2A44, 0.85)
        s.over(s.near(lips, 0.22, 0.58), 0x74304A, 0.85)
        wrinkle = s.folds(s.add(s.mul(s.y, 0.8), s.mul(s.z, 0.6)), 9.0, 2.6, 0.6)
        s.raise_(grain, 0.28)
        s.raise_(wrinkle, 0.30)
        s.raise_(vein, 1.15)
        s.raise_(small, 0.45)
        s.gloss(vein, 0.04)
        # Pebbled in the hollows and below, and smooth where the light falls.
        up = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        s.scales(6.0, 0x031A1E, 0xD8FFF4, dark=0.80, lit=0.60, depth=0.8, where=s.mul(s.inv(s.mul(vein, 0.7)), s.add(0.30, s.mul(s.ramp(up, 0.75, -0.10), 0.70))))
        return s.done(0.13)

    def wet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.8, 0.42, 0.64), 0x4A0A1C, 0.75)
        s.over(s.ramp(s.y, -8.6, -7.4), 0x120208, 0.92)
        s.over(s.near(lips, 0.20, 0.55), 0x74424E, 0.90)  # the plate's dull, fleshy lips
        k = s.folds(s.add(s.x, s.mul(s.z, 0.5)), 16.0, 2.0, 1.4)
        s.raise_(k, 0.6)
        s.raise_(s.beads(7.0), 0.5)
        return s.done(0.05)

    def horn(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(2.6, 0.42, 0.66), 0xB08A64, 0.55)
        k = s.folds(s.add(s.x, s.mul(s.y, 0.6)), 26.0, 1.0, 2.0)
        s.over(s.inv(k), 0x6E4A34, 0.28)
        s.raise_(k, 1.0)
        return s.done(0.012)

    def eye(n, c, r):
        """Yellow iris, dark rim and an upright slit; the mask runs from the
        centre of the eye outwards."""
        s = Skin(n, c, r)
        m = n.attr()
        s.over(s.ramp(m, 0.45, 1.0), 0x5A4A08, 0.85)
        s.over(s.blot(6.0, 0.45, 0.65), 0xF0DC50, 0.45)
        s.over(s.ramp(m, 1.05, 1.30), 0x1A0C10, 0.95)
        return s.done(0.01)

    material(HIDE, 0x348E8E, 0.38, custom=hide, grime=(0x031817, 0.90), bevel=0, grime_size=0.9)
    material(WET, 0x702238, 0.20, custom=wet, grime=(0x160208, 0.85), bevel=0, grime_size=0.6)
    material(FANG, 0xE4D2B2, 0.26, custom=horn, grime=(0x4A2620, 0.85), bevel=0, grime_size=0.3)
    material(EYE, 0xC8B01E, 0.08, custom=eye, bevel=0)


def solve(v):
    """Feet are planted in the world; the neck follows the hips."""
    tilt, move = v["tilt"], v["body"]
    body = carry(BONES, "hips", tilt, move)
    pose = {"hips": {"turn": tilt, "move": move, "size": v.get("girth", (1, 1, 1))}}
    for i in (1, 2, 3):
        pose[f"neck_{i}"] = (v["neck"][i - 1], v.get("twist", 0) * 0.3, v.get("look", 0) * 0.34)
    pose["head"] = (v["head"], v.get("twist", 0) * 0.4, v.get("look", 0) * 0.3)
    pose["jaw"] = (v.get("jaw", 0), 0, 0)
    for k in LEGS:
        s = 1 if k == "l" else -1
        x, y, z, pitch = v[k]  # the ball of the foot; pitch lifts the heel
        foot = Vector(LEGS[k][3]) - Vector(LEGS[k][2])
        turn = Euler((math.radians(pitch), math.radians(v.get("roll_" + k, 0)), math.radians(v.get("splay_" + k, 0)))).to_matrix()
        ankle = Vector((x, y, z + 0.35)) - turn @ foot
        pose |= reach(BONES, f"thigh_{k}", f"shin_{k}", ankle, v.get("knee_" + k, (s * 0.22, -1, 0.1)), body)
        up = body.to_3x3() @ rotation(pose[f"thigh_{k}"]) @ rotation(pose[f"shin_{k}"])
        pose[f"foot_{k}"] = (up.inverted() @ turn).to_quaternion()
    return pose


STAND = {"body": (0, 0, -0.15), "tilt": (0, 0, 0), "neck": (4, 2, 2), "head": 0, "jaw": 0, "look": 0, "twist": 0, "l": (2.4, -2.1, 0.0, 0.0), "r": (-2.3, -1.2, 0.0, 0.0)}
# Lower the hips and both world-space foot targets together. act() seats the skin on the floor.
FLOP = STAND | {"body": (0.3, 0.6, -5.1), "tilt": (-4, 7, 0), "neck": (25, -12, -13), "head": -26, "jaw": 9, "look": -10, "twist": 10, "girth": (1.12, 1.05, 0.86),
                "l": (3.5, 5.6, -0.35, 0.0), "r": (-4.6, 8.8, 0.15, -20.0), "splay_l": 175.0, "splay_r": 160.0, "roll_l": 0.0, "roll_r": -30.0, "knee_l": (0.8, -1.0, 0.25), "knee_r": (-1.0, 0.1, 0.5)}


def idle(x):
    """It treads from foot to foot; the heavy head swings and snaps."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    c = lambda k, p=0.0: w(k, p) - w(0, p)
    step = lambda a: max(0, sin(pi * (x - a) / 0.14)) if a < x < a + 0.14 else 0
    slide = lambda a: smoothstep(a, a + 0.14, x)
    snap = math.exp(-((x - 0.62) / 0.022) ** 2)
    return solve(STAND | {"body": (0.34 * c(1, 0.1), 0.10 * c(2), -0.15 + 0.10 * c(2, 0.2)), "tilt": (1.6 * c(2, 0.1), 2.6 * c(1, 0.05), 0), "girth": (1 + 0.022 * c(3), 1, 1 + 0.018 * c(3)),
                          "neck": (4 + 2.5 * c(2, 0.0), 2 + 3 * c(2, -0.1), 2 + 4 * c(2, -0.2)), "head": 4 * c(2, -0.28), "look": 15 * c(1, -0.08) + 4 * c(3, 0.1), "twist": 7 * c(1, -0.16), "jaw": 5 + 4 * c(3, 0.2) - 17 * snap,
                          "l": (2.4, -2.1 + 0.9 * (slide(0.18) - slide(0.70)), 0.55 * (step(0.18) + step(0.70)), 14 * (step(0.18) + step(0.70))),
                          "r": (-2.3, -1.2 - 0.9 * (slide(0.44) - slide(0.86)), 0.55 * (step(0.44) + step(0.86)), 14 * (step(0.44) + step(0.86)))})


# One leg through the six frames of the run: along, height and heel pitch.
STRIDE = [(1.9, 0.05, 32.0), (6.6, 1.9, 96.0), (3.4, 0.9, 78.0), (-2.6, 1.3, 14.0), (-5.0, 0.9, -12.0), (-2.4, 0.0, 0.0)]


def walk(x):
    """A loping run: a long reach, a hard push, and the body bobs twice."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))

    def foot(u):
        n = len(STRIDE)
        i, t = int(u * n) % n, (u * n) % 1
        a, b, c, d = (STRIDE[(i + k) % n] for k in (-1, 0, 1, 2))
        return tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d))
    l, r = foot(x), foot((x + 0.5) % 1)
    return solve(STAND | {"body": (0.45 * w(1, 0.12), 0, 0.05 + 0.40 * w(2, 0.12)), "tilt": (3.0 * w(2, 0.0), 4.0 * w(1, 0.08), 5.0 * w(1, 0.30)), "neck": (1 + 4 * w(2, -0.05), 1 + 4 * w(2, -0.14), 2 + 5 * w(2, -0.22)), "head": 5 * w(2, -0.30),
                          "look": -7 * w(1, 0.22), "twist": -5 * w(1, 0.0), "jaw": 7 + 6 * w(2, 0.3), "l": (2.1, l[0], max(0, l[1]), l[2]), "r": (-2.1, r[0], max(0, r[1]), r[2])})


# The legs give way: it pitches on its belly and the neck slaps down last.
DIE = track([
    (0.00, "l", STAND),
    (0.12, "o", {"body": (0, 0.8, 0.45), "tilt": (-13, -4, 0), "neck": (-12, -12, -10), "head": -14, "jaw": 22, "look": 12, "l": (2.4, -2.1, 0, 0), "r": (-2.6, -0.6, 0.3, 18)}),
    (0.26, "s", {"body": (0.2, 0.5, -0.5), "tilt": (-6, 5, 0), "neck": (-4, -10, -12), "jaw": 16, "l": (2.6, -2.3, 0, 0), "r": (-3.2, 2.6, 1.2, 50), "splay_l": 0.0, "splay_r": 20.0, "roll_l": 0.0, "roll_r": 0.0, "knee_l": (0.4, -1.0, 0.1), "knee_r": (-0.5, -1.0, 0.2)}),
    (0.50, "i", {"body": (0.3, 0.2, -4.9), "tilt": (6, 9, 0), "neck": (12, -10, -14), "head": -6, "girth": (1.18, 1.08, 0.78), "jaw": 5, "l": (3.6, 1.6, 0.3, 10), "r": (-4.2, 7.0, 1.0, -10), "splay_l": 90.0, "splay_r": 130.0, "roll_r": -20.0, "knee_l": (0.8, -1.0, 0.2), "knee_r": (-1.0, -0.2, 0.4)}),
    (0.62, "i", {"neck": (15, -12, -15), "head": -20, "jaw": 20, "body": (0.3, 0.4, -4.6), "girth": (1.06, 1.02, 0.94)}),
    (0.74, "o", {"neck": (18, -11, -13), "head": -23, "jaw": 12}),
    (1.35, "s", FLOP)], lag={"head": 0.02}, base={"splay_l": 0.0, "splay_r": 0.0, "roll_l": 0.0, "roll_r": 0.0, "girth": (1, 1, 1), "knee_l": (0.22, -1.0, 0.1), "knee_r": (-0.22, -1.0, 0.1)})


def build():
    f = Flesh(1.1)
    f.lump((0, 1.6, 8.55), (2.6, 2.95, 2.4), "hips")
    f.lump((0, 2.9, 7.5), (1.85, 1.9, 1.45), "hips")
    f.limb([(0, 0.8, 9.0), NECK[0]], (2.5, 2.15), "hips")
    f.limb(NECK, (2.10, 1.52, 1.32, 1.42), ["neck_1", "neck_2", "neck_3"], 0.9)
    f.lump(SKULL, (1.58, 1.62, 1.55), "head", 0.6)
    f.limb([(0, -8.1, 7.75), (0, -9.0, 7.35)], (1.45, 1.22), "head", 0.4)  # muzzle over the maw
    f.limb([(0, -7.2, 6.35), (0, -8.45, 5.75), (0, -8.95, 5.62)], (1.15, 1.20, 1.02), "jaw", 0.35)
    for s in (-1, 1):
        f.limb([(s * 1.05, -6.9, 7.0), (s * 1.12, -8.2, 6.45)], (0.62, 0.52), "head", 0.45)  # cheek
        f.limb([(s * 0.30, -9.05, 8.18), (s * 0.95, -8.55, 8.75), (s * 1.42, -7.5, 8.75)], (0.24, 0.36, 0.30), "head", 0.20)  # brow
    for k, (hip, knee, ankle, toe) in LEGS.items():
        s = 1 if k == "l" else -1
        f.limb([hip, Vector(hip).lerp(Vector(knee), 0.45) + Vector((s * 0.15, 0.1, 0.1)), knee], (1.50, 1.18, 0.70), f"thigh_{k}", 0.8)
        f.limb([knee, Vector(knee).lerp(Vector(ankle), 0.35) + Vector((0, 0.35, 0.1)), ankle], (0.70, 0.62, 0.42), f"shin_{k}", 0.35)
        # A long blade of a foot, with a spur behind the heel, as in the autopsy.
        f.limb([(s * 2.42, 2.3, 0.75), ankle, (s * 2.5, -0.9, 0.52), toe], (0.10, 0.52, 0.58, 0.30), f"foot_{k}", 0.35)

    f.cut(MOUTH + Vector((0, 0.35, 0.02)), (1.36, 1.85, 0.72), 0.20)
    eyes = []
    for s in (-1, 1):
        p, q = f.on((s * 0.55, -7.6, 8.0), (s * 0.52, -1, 0.28))
        eyes.append((p, (q + Vector((0, -0.5, 0.05))).normalized()))
        f.cut(p + q * 0.05, (0.42, 0.42, 0.42), 0.14)
    ring, n = [], 26
    for i in range(n):
        a = i * TAU / n
        ring.append(f.on(MOUTH + Vector((1.32 * cos(a), 1.6, 0.72 * sin(a) + 0.02)), (0.10 * cos(a), -1, 0.0))[0])
    paints([p for p, _ in eyes], ring[::3])

    arm = rig("rig", BONES)
    m = Mesh(R)
    f.skin(m, HIDE, 0.15, 12400, soft=0.30, floor=0.0, inside=WET)

    # Lips: a rolled edge, tied to the skull above and the jaw below.
    mid = sum(ring, Vector()) / n
    bone = lambda p: {"head": k, "jaw": 1 - k} if 0 < (k := smoothstep(-0.30, 0.25, p.z - mid.z)) < 1 else ("head" if k else "jaw")
    rows = []
    for i, p in enumerate(ring):
        d = (ring[(i + 1) % n] - ring[i - 1]).normalized()
        side = (p - mid - Vector((0, 4, 0))).cross(d).cross(d).normalized()
        up = d.cross(side)
        r_ = 0.17 + 0.03 * sin(i * 2.9)
        rows.append([m.v(p + (side * cos(j * TAU / 7) + up * sin(j * TAU / 7)) * r_, bone(p)) for j in range(7)])
    m.grid([*rows, rows[0]], WET, wrap=True)
    # Uneven fangs: (degrees round the mouth, length, thickness)
    for turn, long, thick in ((72, 0.85, 0.17), (100, 0.62, 0.14), (118, 0.98, 0.18), (52, 0.70, 0.15), (138, 0.55, 0.13), (36, 0.50, 0.12), (152, 0.42, 0.11), (20, 0.34, 0.10), (86, 0.40, 0.11),
                              (-70, 0.78, 0.17), (-92, 0.52, 0.14), (-112, 0.90, 0.18), (-50, 0.60, 0.15), (-132, 0.55, 0.14), (-34, 0.48, 0.12), (-150, 0.40, 0.11), (-18, 0.32, 0.10), (-80, 0.36, 0.10)):
        a = math.radians(turn % 360)
        t = a / TAU * n
        p = ring[int(t) % n].lerp(ring[(int(t) + 1) % n], t % 1)
        up = 1 if turn > 0 else -1
        m.bone = "head" if up > 0 else "jaw"
        way = Vector((-0.35 * cos(a), 0.10, -up)).normalized()
        horn(m, [p - way * 0.10 + Vector((0, 0.06, 0)), p + way * long * 0.55 + Vector((0, -0.10, 0)), p + way * long + Vector((0, 0.05, 0))], thick, FANG, 8)

    for s, (p, q) in zip((-1, 1), eyes):
        m.bone = "head"
        m.xf = Matrix.Translation(p - q * 0.20) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4()
        rows = [[m.v((0.40 * sin(b) * cos(a), 0.40 * sin(b) * sin(a), 0.40 * cos(b)), mask=min(2, b / 0.9)) for a in (i * TAU / 16 for i in range(16))] for b in (0.06, 0.25, 0.5, 0.75, 0.9, 1.1, 1.5)]
        m.grid(rows, EYE, wrap=True, flip=True)
        m.f(rows[0], EYE)
        slit = [m.v((x, y, math.sqrt(max(0, 0.41 ** 2 - x * x - y * y)))) for x, y in ((0, 0.27), (-0.045, 0.12), (-0.055, 0), (-0.045, -0.12), (0, -0.27), (0.045, -0.12), (0.055, 0), (0.045, 0.12))]
        m.f(slit, WET)
        m.lathe([(0.02, 0.66), (0.20, 0.54), (0.30, 0.45), (0.28, 0.37), (0.10, 0.34)], HIDE, axis="z", sides=16, caps=False, flow=1, squash=(1.05, 0.95))
        m.xf = Matrix()

    # Spines down the back, and small curled horns behind the eyes.
    for at, way, bone_, long, r in (((0, -2.2, 9.0), (0, 0.25, 1), "neck_1", 0.75, 0.30), ((0.1, -0.4, 9.2), (0, 0.35, 1), "hips", 1.15, 0.42), ((-0.1, 1.2, 9.2), (0, 0.45, 1), "hips", 1.0, 0.40), ((0.1, 2.7, 8.6), (0, 0.8, 1), "hips", 0.85, 0.36), ((-0.05, 4.0, 7.6), (0, 1.4, 1), "hips", 0.65, 0.30),
                                    ((1.2, 0.6, 8.8), (0.8, 0.4, 1), "hips", 0.55, 0.28), ((-1.2, 2.2, 8.7), (-0.8, 0.5, 1), "hips", 0.6, 0.28), ((0.6, -6.6, 8.6), (0.55, 0.5, 1), "head", 0.55, 0.20), ((-0.6, -6.6, 8.6), (-0.55, 0.5, 1), "head", 0.50, 0.20), ((1.0, -6.9, 7.9), (1, 0.45, 0.35), "head", 0.50, 0.18), ((-1.0, -6.9, 7.9), (-1, 0.45, 0.35), "head", 0.55, 0.18)):
        p, q = f.on(at, way)
        w = Vector(way).normalized()
        m.bone = bone_
        horn(m, [p - q * 0.25, p + q * long * 0.5, p + w * long + Vector((0, 0.35 * long, -0.1 * long))], r, HIDE, 9)

    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=1.6)

    act(arm, "idle", 3.4, idle, loop=True)
    act(arm, "walk", 0.70, walk, loop=True)
    act(arm, "die", 1.45, lambda t: solve(DIE(t)))
    hold(arm, "dead", solve(FLOP))


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_POPPER"], "rig": "own",
                      "inferred": ["belly", "soles", "the fall between standing and lying"]})}
USES = ["creature_parts.py", "flesh_parts.py"]

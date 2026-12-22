"""Micronoid Aggregate. The 14MICRON plate gives the glassy green jelly, its
bright nerves and coloured cells, and the pseudopods; the sprites give the
outline, the pale rim and the ripple. They look the same from every side."""

from pod_parts import *

R = "micronoid-aggregate"
HIDE, NERVE = f"{R}.hide", f"{R}.vein"

# Lobes of the puddle: place, radii. Every bone stands on the ground, so a
# lobe can swell and creep without leaving it.
LOBES = [((0, 0), (8.2, 5.8, 3.0)), ((-6.4, 0.8), (4.4, 4.0, 2.2)), ((6.2, 1.6), (4.8, 4.6, 2.5)), ((-2.6, -4.6), (4.2, 3.4, 1.9)), ((3.4, -4.4), (4.4, 3.2, 1.9)), ((1.4, 5.0), (6.0, 3.0, 2.2)), ((-4.8, 4.2), (3.4, 2.8, 1.7))]
FEET = [((-7.0, -1.2), (-10.6, -2.4), 1.25), ((-3.0, -6.6), (-3.8, -8.8), 1.2), ((9.0, 0.4), (11.0, -0.6), 1.3), ((4.6, -6.0), (6.4, -7.4), 1.1), ((8.2, 4.2), (10.2, 5.6), 1.2), ((-6.0, 5.2), (-7.6, 6.6), 1.0)]
CELLS = [(-4.2, 1.2, 0), (-3.4, -1.9, 0), (0.2, 2.4, 1), (2.6, 0.4, 0), (5.2, -1.6, 0), (-1.2, -3.0, 1), (6.4, 2.8, 1), (-0.6, 0.2, 2), (3.0, 3.8, 0), (-6.6, -0.4, 1), (1.4, -4.4, 0), (7.8, 0.6, 2)]
BONES = {"root": (None, (0, 0, 0), (0, 0, 1))}
for _i, ((_x, _y), _) in enumerate(LOBES):
    BONES[f"lobe_{_i}"] = ("root", (_x, _y, 0), (_x, _y, 2))
for _i, ((_x, _y), _, _) in enumerate(FEET):
    BONES[f"pod_{_i}"] = ("root", (_x, _y, 0), (_x, _y, 2))


def nearest(x, y):
    return min((math.hypot(u - x, v - y), f"lobe_{i}") for i, ((u, v), _) in enumerate(LOBES))[1]


def paints(cells):
    def hide(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.22, 0.32, 0.56), 0x021507, 0.94)
        s.over(s.blot(0.55, 0.52, 0.70), 0x166428, 0.55)
        # Threads of light branch under the surface and meet in the cells.
        warp = n.new("VectorMath", {0: n.pos, 1: n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": 0.7, "Detail": 3.0}).outputs["Color"], 1: (2.4, 2.4, 2.4)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]
        top = s.ramp(s.z, 0.9, 1.8)
        far, thin = n.cells(0.42, "DISTANCE_TO_EDGE", vector=warp), n.cells(1.05, "DISTANCE_TO_EDGE", vector=warp)
        where = s.mul(top, s.blot(0.34, 0.36, 0.50))
        s.aged(s.beads(1.6), 0x021007, 0x2A8C3C, high=0.22)
        s.over(s.mul(s.ramp(far, 0.20, 0.02), where), 0x146A26, 0.50)
        s.over(s.mul(s.ramp(thin, 0.034, 0.006), top, s.blot(0.45, 0.46, 0.60)), 0x4CB04A, 0.60)
        s.over(s.mul(s.ramp(far, 0.022, 0.004), where), 0x9CDC60, 0.85)
        for kind, color, ring in ((0, 0xC47CD8, 0x7A2E92), (1, 0xE08A34, 0x9A4A10), (2, 0xE8F4B8, 0x5FD45A)):
            mine = [p for p, k in cells if k == kind]
            k = s.near(mine, 0.10, 1.15)
            s.over(s.mul(s.ramp(far, 0.030, 0.006), where, s.near(mine, 0.8, 2.6)), color, 0.85)  # each cell tints the threads it feeds
            s.over(s.mul(k, s.blot(2.2, 0.38, 0.60)), ring, 0.75)
            s.over(s.mul(s.near(mine, 0.10, 0.80), s.blot(4.0, 0.44, 0.58)), color, 0.80)
            s.over(s.near(mine, 0.16, 0.44), color, 0.90)
        # The thin edge: glassy white in front, rusty and violet flecks round it.
        rim = s.ramp(s.z, 1.10, 0.25)
        s.over(s.mul(rim, s.blot(0.8, 0.50, 0.64)), 0x5E4A1C, 0.35)
        s.over(s.mul(rim, s.ramp(s.y, -2.5, -5.5), s.blot(0.5, 0.44, 0.60)), 0x90F0A4, 0.60)
        ripple = s.folds(s.add(s.x, s.mul(s.y, 1.3)), 2.4, 2.4, 0.35)
        s.raise_(ripple, 1.0)
        s.raise_(s.beads(1.6), 0.45)
        s.raise_(s.mul(s.ramp(far, 0.07, 0.01), where), 0.55)
        s.gloss(s.blot(0.7, 0.45, 0.7), 0.10)
        s.scales(3.0, 0x010A03, 0xB8FFB0, dark=0.65, lit=0.55, depth=0.35, where=top, stretch=(0.7, 2.2, 1.0))  # the plate's torn fibres
        return s.done(0.17)

    def nerve(n, c, r):
        s = Skin(n, c, r)
        for kind, color in ((0, 0xD89AE8), (1, 0xF0A048), (2, 0xE8F8C8)):
            s.over(s.near([p for p, k in cells if k == kind] or [(0, 0, -99)], 0.9, 1.6), color, 0.90)
        s.over(s.blot(3.0, 0.42, 0.62), 0x3A2A4A, 0.55)
        s.over(s.ramp(s.beads(5.0), 0.55, 0.25), 0x1A2014, 0.45)
        s.raise_(s.beads(4.0), 0.7)
        return s.done(0.06)

    material(HIDE, 0x0A4A1A, 0.20, custom=hide, grime=(0x021607, 0.85), bevel=0, grime_size=1.6)
    material(NERVE, 0x9AE070, 0.22, custom=nerve, bevel=0)


def build():
    f = Flesh(1.8)
    for i, ((x, y), r) in enumerate(LOBES):
        f.lump((x, y, 0.55), r, f"lobe_{i}")
    for i, ((x, y), (u, v), r) in enumerate(FEET):
        u, v = x + (u - x) * 0.80, y + (v - y) * 0.80
        f.limb([(x, y, 1.0), ((x + u) / 2, (y + v) / 2, 0.95), (u, v, 0.90)], (r * 1.45, r * 1.30, r * 1.18), f"pod_{i}", 0.9)
    for x, y, r, b in ((-9.4, 1.6, 1.35, 1), (-1.0, -7.3, 1.45, 3), (10.0, 2.6, 1.40, 2), (2.6, 7.2, 1.45, 5), (-3.0, 6.6, 1.25, 6), (7.6, -3.6, 1.30, 4), (-6.0, -4.2, 1.35, 3)):  # bulges between them
        f.lump((x, y, 0.95), (r, r, r), f"lobe_{b}", 0.9)
    for x, y, r in ((-2.4, 1.6, 1.5), (3.6, 1.8, 1.7), (0.6, -2.2, 1.4), (5.0, -2.4, 1.2), (-5.2, -0.8, 1.2)):
        f.lump((x, y, 2.6), (r, r, 0.85), nearest(x, y), 1.0)
    cells = [(f.on((x, y, 0.6), (0, 0, 1)), k) for x, y, k in CELLS]
    paints([(p, k) for (p, _), k in cells])
    arm = rig("rig", BONES)
    m = Mesh(R)
    f.skin(m, HIDE, 0.21, 11000, soft=1.1, floor=0.0)
    skin = len(m.verts)
    for i, ((p, q), k) in enumerate(cells):  # swollen cells, with a few threads
        r = 0.44 + 0.12 * sin(i * 2.3)
        m.ball(p - q * 0.26, (r * 1.30, r, r * 0.72), NERVE, 12, 8)
        arms = 3 + (i * 2) % 3
        for j in range(arms):
            a = j * TAU / arms + i + 0.8 * sin(j * 2.7 + i)
            far = 0.45 + 0.85 * (0.5 + 0.5 * sin(j * 4.1 + i * 1.9))
            pts = []
            for t in (0.15 * far, 0.8 * far, 1.5 * far, 2.3 * far):
                b = a + 0.60 * sin(t * 2.6 + j * 1.7 + i)
                o, _ = f.on((p.x + t * cos(b), p.y + t * sin(b), 0.6), (0, 0, 1))
                pts.append(o - Vector((0, 0, 0.03 + 0.025 * t)))
            m.tube(sweep(pts, 5), lambda t: 0.085 * (1 - t) ** 1.6 + 0.020, NERVE, sides=4)
    ride(f, m, skin, 1.1)
    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=2.2)

    # Swellings travel through the jelly; each lobe has its own beat.
    def jelly(x, crawl=0.0, flat=1.0):
        w = lambda k, p: sin(TAU * (k * x + p)) - (sin(TAU * p) if not crawl else 0)
        pose = {}
        for i, ((px, py), _) in enumerate(LOBES):
            p = i * 0.37
            a, b = 0.055 * w(1, p) + 0.025 * w(2, p * 1.7), 0.055 * w(1, p + 0.3) + 0.02 * w(3, p)
            up = 0.10 * w(1, p + 0.55) + 0.05 * w(2, p) + crawl * 0.12 * sin(TAU * (x + 0.055 * py))
            pose[f"lobe_{i}"] = {"size": (1 + a, 1 + b + crawl * 0.05 * sin(TAU * (x + 0.055 * py + 0.25)), (1 + up) * flat), "move": (0.18 * w(1, p + 0.2), 0.14 * w(1, p + 0.45) - crawl * 0.65 * sin(TAU * (x + 0.055 * py + 0.1)), 0)}
        for i, ((px, py), (u, v), _) in enumerate(FEET):
            p = i * 0.29 + 0.1
            out = Vector((u - px, v - py, 0)).normalized()
            k = 0.42 * w(1, p) + 0.16 * w(2, p + 0.2)
            grip = crawl * 0.75 * sin(TAU * (x + 0.055 * py + 0.1))
            pose[f"pod_{i}"] = {"size": (1 + 0.22 * abs(out.x) * w(1, p), 1 + 0.22 * abs(out.y) * w(1, p), (1 + 0.14 * w(1, p + 0.5)) * flat), "move": (out.x * k, out.y * k - grip, 0), "turn": (0, 0, 7 * w(1, p + 0.35))}
        return pose

    def settle(t):
        """It shudders, loses its hold and runs flat."""
        f_ = track([(0.0, "l", {"flat": 1.0, "spread": 1.0, "shake": 0.0}), (0.14, "o", {"flat": 1.32, "spread": 0.92, "shake": 1.0}), (0.30, "s", {"flat": 1.12, "spread": 0.96, "shake": 0.7}),
                    (0.52, "i", {"flat": 0.62, "spread": 1.12, "shake": 0.3}), (0.72, "o", {"flat": 0.88, "spread": 1.03}), (1.3, "s", {"flat": 0.80, "spread": 1.05, "shake": 0.0})])(t)
        pose = {}
        for k, (_, at, _) in BONES.items():
            if k != "root":
                a = f_["shake"] * 0.16 * sin(t * 38 + at[0]) * (at[1] + 6) / 12
                pose[k] = {"size": (f_["spread"], f_["spread"], f_["flat"] * (1 + a)), "move": (at[0] * (f_["spread"] - 1) + a, at[1] * (f_["spread"] - 1), 0)}
        return pose
    act(arm, "idle", 3.0, jelly, loop=True)
    act(arm, "walk", 1.25, lambda x: jelly(x, 1.0), loop=True)
    act(arm, "die", 1.4, settle)
    hold(arm, "dead", settle(9))


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_MICRONOID_AGGREGATE"], "rig": "own",
                      "inferred": ["underside", "the way it creeps; the original walks with its standing frames", "the collapse; the original dead body is a standing frame"]})}
USES = ["creature_parts.py", "flesh_parts.py", "pod_parts.py"]

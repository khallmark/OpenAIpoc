"""Overspawn, the city creature. The 08VRSPWN plate gives the pincers, beaked
arms, stalks and round mouth; the city sprites give the height, the stance
and where each arm points. Its legs never move there: only the arms wave."""

from flesh_parts import *

R = "overspawn"
CLAY, WET, HORN = f"{R}.clay", f"{R}.wet.clay", f"{R}.horn.clay"

# Root to wrist, as the first sprite frame holds each arm, then thickness.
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


def build():
    material(CLAY, 0xB8A384, 0.72, bevel=0)
    material(WET, 0x6E4A46, 0.4, bevel=0)
    material(HORN, 0xDDD8C8, 0.4, bevel=0)

    bones = {"root": (None, (0, 0, 0), (0, 0, 3)), "hips": ("root", (0, 0, 16), (0, 0, 24)), "chest": ("hips", (0, 0, 24), (0, 0, 36))}
    for s, k in ((1, "l"), (-1, "r")):
        bones[f"thigh_{k}"] = ("hips", (s * 6, 0, 15), (s * 6.4, 0, 8))
        bones[f"shin_{k}"] = (f"thigh_{k}", (s * 6.4, 0, 8), (s * 6.6, 0.4, 3))
        bones[f"foot_{k}"] = (f"shin_{k}", (s * 6.6, 0.4, 3), (s * 7.2, -5, 1.5))

    f = Flesh(2.2)
    f.lump((0, 0.8, 29.3), (10.2, 7.9, 11.9), "chest")
    f.lump((0, -1.2, 20.2), (10.1, 7.0, 8.7), "hips")
    f.limb([(-5.6, -0.2, 34.6), (5.6, -0.2, 34.6)], (5.4, 5.4), "chest")
    feet = []
    for s, k in ((1, "l"), (-1, "r")):
        f.limb([(s * 5.5, 0, 17), (s * 6.0, 0, 9)], (5.2, 4.5), f"thigh_{k}", 1.6)
        f.limb([(s * 6.0, 0, 9), (s * 6.4, 0.8, 3.9)], (4.5, 4.2), f"shin_{k}", 1.2)
        f.limb([(s * 6.5, 2.7, 3.1), (s * 7.2, -3.0, 2.2)], (3.6, 2.8), f"foot_{k}", 1.2)
        # Three toes; the outer one is the largest, as in the plate.
        for x, y, r in ((4.4, -6.4, 1.2), (7.6, -7.2, 1.35), (10.6, -5.6, 1.5)):
            f.limb([(s * lerp(7.0, x, 0.35), -2.4, 1.9), (s * x, y, 1.35)], (1.7, r), f"foot_{k}", 0.8)
            feet.append((k, Vector((s * x, y, 1.35)), Vector((s * (x - 7.0) * 0.32, -1, -0.12)).normalized(), r))

    lines = {}
    for k, (path, _) in PINCERS.items():
        lines[f"pincer_{k}"] = line = sweep(path, 9)
        f.limb(line, [2.7, 2.6, 2.45, 2.3, 2.2, 2.15, 2.1, 2.1, 2.2, 2.35], chain(bones, f"pincer_{k}", "chest", line, 3), 1.0)
    for i, path in BEAKS.items():
        whole = sweep(path, 12)
        lines[f"beak_{i}"] = line = whole[:9]
        f.limb(line, [3.0, 2.6, 2.3, 2.15, 2.05, 2.0, 1.95, 1.9, 1.75], chain(bones, f"beak_{i}", "chest" if i in (1, 3) else "hips", line, 3), 0.7)
    for k, path in STALKS.items():
        lines[f"stalk_{k}"] = line = sweep(path, 8)
        f.limb(line, [1.7, 1.15, 0.92, 0.85, 0.82, 0.80, 0.80, 0.95, 1.25], chain(bones, f"stalk_{k}", "chest", line, 2), 0.7)
    arm = rig("rig", bones)

    # The mouth is a tall slot, set high between the stalks.
    lips = Vector((0, -6.6, 35.0))
    face = Matrix.Translation(lips) @ Matrix.Rotation(math.radians(-24), 4, "X")
    f.cut(lips + Vector((0, 0.6, -0.3)), (2.3, 4.6, 3.9), 0.5)

    m = Mesh(R)
    f.skin(m, CLAY, 0.55, 11200, soft=0.55, floor=0.0, inside=WET)

    m.bone = "chest"
    ring = []
    for i in range(20):
        a = i * TAU / 20
        q = Vector((2.45 * cos(a), 0, 4.0 * sin(a)))
        p, _ = f.on(lips + Vector((q.x * 1.15, 5.2, q.z * 1.08 - 0.3)), (0, -1, 0))
        ring.append(p)
    rows = []
    for i, p in enumerate(ring):
        d = (ring[(i + 1) % 20] - ring[i - 1]).normalized()
        side = (p - lips - Vector((0, 5, 0))).cross(d).cross(d).normalized()
        up = d.cross(side)
        rows.append([m.v(p + (side * cos(j * TAU / 7) + up * sin(j * TAU / 7)) * 0.55) for j in range(7)])
    m.grid([*rows, rows[0]], WET, wrap=True)
    for i, p in enumerate(ring):
        c = Vector((0, p.y + 0.4, 34.7))
        d = (c - p).normalized()
        m.tube([p - d * 0.2, p + d * 0.55 + Vector((0, -0.25, 0)), p + d * 1.35], lambda t: [0.34, 0.24, 0.02][round(t * 2)], HORN, sides=6)

    # Crab pincers: a deep fixed finger and a slimmer one, both notched.
    for k, (_, tip) in PINCERS.items():
        line = lines[f"pincer_{k}"]
        m.bone = f"pincer_{k}_3"
        end, d = line[-1], (Vector(tip) - line[-1]).normalized()
        wide = d.cross(Vector((0, 0, 1))).normalized()
        flat = wide.cross(d)
        s = 1 if k == "l" else -1
        for t, thick, out, size in ((s, 1.75, 1.25, 1.0), (-s, 1.3, 1.15, 0.86)):
            reach_ = (Vector(tip) - end).length * size
            path = [end - d * 0.8 + wide * t * 0.8, end + d * reach_ * 0.32 + wide * t * (1.0 + out), end + d * reach_ * 0.72 + wide * t * (0.7 + out * 0.8), end + d * reach_ + wide * t * 0.35]
            m.tube(sweep(path, 9), lambda q, r=thick: max(0.04, r * (1 - q ** 2.2) * (1 - 0.13 * (round(q * 9) % 2))), HORN, sides=9, shape=lambda q, a: 1 - 0.28 * abs(sin(a)))
        m.tube([end - d * 0.9, end - d * 0.1, end + d * 0.5], lambda t: [2.2, 2.45, 1.7][round(t * 2)], CLAY, sides=14)

    # Beaks: two hard lips held apart, with a dark gape between them.
    for i, path in BEAKS.items():
        m.bone = f"beak_{i}_3"
        line = lines[f"beak_{i}"]
        end, tip = line[-1], Vector(path[-1])
        d = (tip - end).normalized()
        side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.75 else Vector((0, 1, 0))).normalized()
        up = side.cross(d)
        far = (tip - end).length
        for t, size in ((1, 1.0), (-1, 0.84)):
            path_ = [end - d * 0.9 + up * t * 0.55, end + d * far * 0.4 * size + up * t * 1.0, end + d * far * size + up * t * 0.35]
            m.tube(sweep(path_, 7), lambda q: max(0.04, 1.5 * (1 - q) ** 0.6), HORN, sides=9, shape=lambda q, a: 1 - 0.3 * abs(sin(a)))
        m.ball(end + d * 0.35, 1.15, WET, 10, 7)

    # Stalks end in a knob with three small claws.
    for k in STALKS:
        line = lines[f"stalk_{k}"]
        m.bone = f"stalk_{k}_2"
        d = (line[-1] - line[-2]).normalized()
        d = (d + Vector((0, 0, 0.8))).normalized()
        a, b = Vector((1, 0, 0)), Vector((1, 0, 0)).cross(d).normalized()
        for i in range(3):
            o = a * cos(i * TAU / 3) + b * sin(i * TAU / 3)
            horn(m, [line[-1] + o * 0.6 + d * 0.4, line[-1] + o * 1.05 + d * 1.6, line[-1] + o * 0.75 + d * 2.6], 0.46, HORN, 7)

    for k, p, d, r in feet:
        m.bone = f"foot_{k}"
        horn(m, [p - d * 0.3 + Vector((0, 0, 0.25)), p + d * (r + 0.7) + Vector((0, 0, 0.25)), p + d * (r + 2.4) + Vector((0, 0, -0.95))], r * 0.82, HORN, 9)

    ob = m.object(arm)
    bake([ob], 512, occlusion=4)

    # Frame 0 of the sprites is the rest pose; the arms then wave in turn.
    def wave(phase):
        pose = {"chest": (0, 0, 0)}
        for n, (name, size) in enumerate({"pincer_l": 7, "pincer_r": 7, "beak_1": 13, "beak_2": 12, "beak_3": 12, "beak_4": 12, "stalk_l": 3, "stalk_r": 3}.items()):
            for j in range(1, 3 if name.startswith("stalk") else 4):
                w = lambda x: sin(phase * TAU + x) - sin(x)
                pose[f"{name}_{j}"] = (size * 0.55 * j ** 0.5 * w(n * 1.7 - j * 0.6), 0, size * 0.7 * j ** 0.5 * w(n * 2.3 - j * 0.6 + 1))
        return pose
    clip(arm, "idle", [(k * 0.15, wave(k / 8)) for k in range(9)])


MODELS = {R: (build, {"kind": "alien", "space": "city", "status": "blockout", "covers": ["CITY_OVERSPAWN"], "rig": "own",
                      "inferred": ["crown behind the stalks", "soles"]})}
USES = ["flesh_parts.py"]

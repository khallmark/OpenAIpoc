"""The hollow corners and the low ramps of the alien buildings.

A corner, sprites 40F116 to 40F118 and their like, fills the angle between two walls
with a quarter hollow around the open corner of its tile. The hollow is a wall of
cobbles as tall as a storey. Each row of cobbles goes on in the storey above, and both
ends of the hollow run level into the flat wall of the next tile. 44F25 is the same
corner in the bare flesh of the walls around it.

A ramp, sprite 40F201 and its like, climbs along x from the top of the floor to 12 of
20 steps. People stand on it, so the lumps of its crust are only painted."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF, ROUND, UP = 12, 24, 19.99
ARC = ROUND * pi / 2
STEPS = 10
# Mortar, foot, body and crest of the cobbles, and the shade, body and crest of a ramp's crust.
STONE = {
    "amber": (0x120A0A, 0x4C231C, 0x8C5F3A, 0xDCC284),
    "rust": (0x0C0606, 0x40150F, 0x80573A, 0xE0CCA2),
    "violet": (0x100A10, 0x4A2038, 0x7E4A70, 0xD2B8C8),
    "olive": (0x0E0E08, 0x32341A, 0x66683A, 0xBCB88A),
}
CRUST = {
    "amber": (0x40180F, 0x80502C, 0xD8B45C),
    "rust": (0x3A100C, 0x70421F, 0xC6A868),
    "olive": (0x2A3014, 0x5C6430, 0xC2B480),
}


def cobbled(tones, size, tone=1.0):
    """Cobbles painted on a flat side, which meets the flat side of a neighbour."""
    mortar, foot, body, crest = map(rgb, tones)

    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        lean = n.math("MULTIPLY", z, 0.35)
        v = n.new("CombineXYZ", {0: n.math("ADD", x, lean), 1: n.math("ADD", y, lean), 2: n.math("MULTIPLY", z, 0.62)}).outputs[0]
        v = n.new("VectorMath", {0: v, 1: (1 / size,) * 3}, operation="MULTIPLY").outputs[0]
        edge, near = n.cells(1.0, "DISTANCE_TO_EDGE", v), n.cells(1.0, "F1", v)
        k = n.math("ADD", n.ramp(near, 0.72, 0.05), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 0.4))
        c = n.mix(n.ramp(k, 0.10, 0.55), foot, body)
        c = n.mix(n.math("MULTIPLY", n.ramp(k, 0.62, 1.05), 0.85), c, crest)
        c = n.mix(n.ramp(edge, 0.05, 0.17), mortar, c)
        c = n.mix(1.0, c, (tone,) * 3, "MULTIPLY")
        return c, r, (n.ramp(edge, 0.02, 0.4), 0.9)
    return make


def domed(tones):
    """Cobbles with a shape. The mask is 0 at a cobble's foot and 1 on its crest."""
    mortar, foot, body, crest = map(rgb, tones)

    def make(n, c, r):
        k = n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.55, 4), 0.5), 0.45))
        c = n.mix(n.ramp(k, 0.04, 0.32), mortar, foot)
        c = n.mix(n.ramp(k, 0.28, 0.66), c, body)
        c = n.mix(n.math("MULTIPLY", n.ramp(k, 0.66, 1.0), 0.95), c, crest)
        return c, r, (n.noise(1.6, 3), 0.12)
    return make


def fleshy(n, c, r):
    """The dull, blotched flesh of the walls."""
    s = n.noise(0.22, 5, distort=0.8)
    c = n.mix(n.ramp(s, 0.36, 0.66), rgb(0x3A1A26), rgb(0x5A2E42))
    fine = n.noise(1.3, 3)
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.52, 0.72), 0.45), c, rgb(0x6E4254))
    return c, r, (n.math("ADD", s, n.math("MULTIPLY", fine, 0.2)), 0.5)


def crusted(tones):
    """The lumpy crust of a ramp. Its sides mirror it, so it goes on in the ramp beside it."""
    shade, body, crest = map(rgb, tones)

    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        y = n.math("ABSOLUTE", y)
        v = n.new("CombineXYZ", {0: n.math("DIVIDE", n.math("SUBTRACT", x, n.math("MULTIPLY", z, 0.5)), 2.3), 1: n.math("DIVIDE", y, 3.6), 2: n.math("DIVIDE", z, 3.0)}).outputs[0]
        lump = n.ramp(n.cells(1.0, "F1", v), 0.75, 0.05)
        blot = n.noise(0.55, 4, v, 0.6)
        k = n.math("ADD", n.math("MULTIPLY", lump, 0.55), n.math("MULTIPLY", n.math("SUBTRACT", blot, 0.5), 1.5))
        c = n.mix(n.ramp(k, 0.0, 0.34), shade, body)
        c = n.mix(n.math("MULTIPLY", n.ramp(k, 0.36, 0.72), 0.9), c, crest)
        return c, r, (lump, 0.8)
    return make


def hollow(s, z, out=0.0):
    """A point on the hollow: s along the arc, z in steps, out towards its middle."""
    a, r = s / ROUND, ROUND - out
    return (min(HALF, -HALF + r * sin(a)), min(HALF, -HALF + r * cos(a)), z)


def trimmed(poly, limit, keep):
    """The part of a polygon of (s, z, out, mask) above or below a height."""
    kept = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = (p[1] - limit) * keep, (q[1] - limit) * keep
        if a <= 0:
            kept.append(p)
        if a * b < 0:
            kept.append(tuple(u + (v - u) * a / (a - b) for u, v in zip(p, q)))
    return kept


def cobble(k, ink, s, z, wide, high, thick, lean):
    """One cobble. What passes the top of the storey comes back in at its foot."""
    sides = 8
    co, si = cos(lean), sin(lean)
    rings = []
    for size, out, mask, rise in ((1, -0.25, 0, 0), (0.72, 0.74, 0.5, 0.1), (0, 1, 1, 0.26)):
        ring = []
        for j in range(sides if size else 1):
            t = (j + 0.5) * TAU / sides
            u, v = wide * size * cos(t), high * (size * sin(t) + rise)
            ring.append((s + u * co - v * si, z + (u * si + v * co) / TALL, out * thick if out > 0 else out, mask))
        rings.append(ring)
    foot, waist, (top,) = rings
    faces = [f for j in range(sides) for i in [(j + 1) % sides] for f in ([foot[j], foot[i], waist[i], waist[j]], [waist[j], waist[i], top])]
    heights = [p[1] for p in foot]
    for shift in (0, 20, -20):
        if max(heights) + shift <= 0 or min(heights) + shift >= UP:
            continue
        cut, shared = {}, {}

        def corner(p):
            key = tuple(round(c, 4) for c in p)
            if key not in shared:
                shared[key] = k.mesh.v(k.real(hollow(*p[:3])), mask=p[3])
            return shared[key]
        for face in faces:
            face = [(a, h + shift, o, m) for a, h, o, m in face]
            face = trimmed(trimmed(face, UP, 1), 0, -1)
            if len(face) < 3:
                continue
            for p in face:
                if abs(p[1] - UP) < 1e-6:
                    cut[tuple(round(c, 4) for c in p)] = p
            k.mesh.f([corner(p) for p in face[::-1]], ink)
        if len(cut) > 2:
            # Close the cobble where the storey is cut open.
            rim = [hollow(*p[:3]) for p in sorted(cut.values(), key=lambda p: p[0])]
            k.mesh.mask = 0.4
            k.face(rim, (0, 0, 0), ink)
            k.mesh.mask = 0.0


def corner(name, tones=None):
    def build():
        k, f = Plan("corner"), Finish(name, bevel=0)
        if tones:
            side = f.new("side.hide", tones[2], 0.5, custom=cobbled(tones, 5.4))
            lid = f.new("top.hide", tones[2], 0.6, custom=cobbled(tones, 3.2, 0.85))
            wall = f.new("mortar.hide", tones[0], 0.7, custom=cobbled((tones[0], tones[0], tones[1], tones[1]), 2.2))
        else:
            side = lid = wall = f.new("flesh.hide", 0x492838, 0.6, custom=fleshy)
        line = [hollow(ARC * i / STEPS, 0)[:2] for i in range(STEPS + 1)]
        with k.part():
            for p, q in zip(line, line[1:]):
                k.face([(*p, 0), (*q, 0), (*q, UP), (*p, UP)], (HALF, HALF, 10), wall)
        for a, inside in (((-HALF, HALF), (0, HALF - 1, 10)), ((HALF, -HALF), (HALF - 1, 0, 10))):
            k.face([(*a, 0), (HALF, HALF, 0), (HALF, HALF, UP), (*a, UP)], inside, side)
        for z, way, ink in ((UP, -1, lid), (0, 1, wall)):
            # A fan from the solid corner stays inside the hollow's outline.
            for p, q in zip(line, line[1:]):
                k.face([(HALF, HALF, z), (*p, z), (*q, z)], (0, 0, z + way), ink)
        if tones:
            ink = f.new("cobble.hide", tones[2], 0.42, custom=domed(tones))
            rnd = random.Random(40)
            columns, rows = 6, 4
            pitch = ARC / columns
            for i in range(columns):
                for j in range(rows):
                    wide, high = pitch * rnd.uniform(0.43, 0.55), 20 * TALL / rows * rnd.uniform(0.50, 0.64)
                    s = pitch * (i + 0.5) + rnd.uniform(-0.9, 0.9)
                    # The cobbles lean away from the middle of the hollow, as they are drawn.
                    lean = 0.6 * (s / ARC * 2 - 1) + rnd.uniform(-0.25, 0.25)
                    reach = math.hypot(wide * cos(lean), high * sin(lean))
                    s = min(ARC - reach - 0.05, max(reach + 0.05, s))
                    z = 20 / rows * (j + 0.5 * (i % 2)) + rnd.uniform(-0.8, 0.8) + 1.6
                    cobble(k, ink, s, z, wide, high, rnd.uniform(1.7, 2.4), lean)
        k.done(512, occlusion=2.5, margin=4)
    return build


def ramp(name, tones):
    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0)
        skin = f.new("skin.hide", tones[1], 0.5, custom=crusted(tones))
        flesh = f.new("flesh.hide", 0x201818, 0.7, vary=(0x33201C, 0.5, 0.6))
        low, high = 2, 12
        for y in (-HALF, HALF):
            k.face([(-HALF, y, 0), (HALF, y, 0), (HALF, y, high), (-HALF, y, low)], (0, 0, 3), skin)
        k.face([(-HALF, -HALF, low), (HALF, -HALF, high), (HALF, HALF, high), (-HALF, HALF, low)], (0, 0, 3), skin)
        k.face([(-HALF, -HALF, 0), (-HALF, HALF, 0), (-HALF, HALF, low), (-HALF, -HALF, low)], (0, 0, 3), skin)
        k.face([(HALF, -HALF, 0), (HALF, HALF, 0), (HALF, HALF, high), (HALF, -HALF, high)], (0, 0, 3), flesh)
        k.face([(-HALF, -HALF, 0), (HALF, -HALF, 0), (HALF, HALF, 0), (-HALF, HALF, 0)], (0, 0, 3), flesh)
        k.done(512, occlusion=1.0, margin=4)
    return build


GUESS = ("the hollow side", "the underside")
CORNERS = {"amber": "40F116-118", "rust": "41F116-118", "violet": "43F116-118", "olive": "44F116-118 45F117 46F116 46F118"}
RAMPS = {"amber": "40F201", "rust": "41F201", "olive": "44F201 45F201 46F201"}
MODELS = {
    **{f"alien-hollow-corner-{t}": entry(corner(f"alien-hollow-corner-{t}", STONE[t]), tags, *GUESS) for t, tags in CORNERS.items()},
    "alien-hollow-corner-flesh": entry(corner("alien-hollow-corner-flesh"), "44F25", *GUESS),
    **{f"alien-low-ramp-{t}": entry(ramp(f"alien-low-ramp-{t}", CRUST[t]), tags, "the far sides", "the underside") for t, tags in RAMPS.items()},
}

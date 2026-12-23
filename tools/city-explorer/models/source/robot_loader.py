"""Robot loader: a low green carrier driven by a red robot built into its seat,
plain or with a lifting fork. Outline from the sprites 05F19-20 and 08F38-45.

One section of the port holds 26 of them, so each part has as few sides as its
size allows, and the visor, badges and grooves are painted."""

from ground_vehicle_parts import *

USES = ["ground_vehicle_parts.py"]

# Along the body, half width, height of the crest. A section lies on the edge
# between its two tiles, where the maps cut it.
HULL = [(-9.7, 5.7, 4.0), (-6.8, 6.8, 9.6), (0.0, 7.45, 12.8), (5.5, 7.7, 13.4), (13.6, 7.2, 10.6), (20.0, 5.7, 4.0)]
# Side view of a rail that rises into the guard at the back.
RAIL = [(-9.4, 4.3), (0.0, 4.0), (8.6, 4.9), (11.8, 7.2), (21.5, 7.8), (20.9, 0.6), (-9.4, 0.6)]
ROLLER = (-9.4, 2.9)
SEAT = 8.6


def paints(p):
    def coat(n, c, r):
        # The green deepens towards the floor, as in the sprites.
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        return n.mix(n.math("MULTIPLY", n.ramp(z, 9.0, 1.0), 0.5), c, rgb(0x077A46)), r, None

    material(f"{p}.body.paint", 0x17A81C, 0.24, 0.12, custom=coat, bevel=0.12)

    def rails(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        # Two grooves pressed into each guard.
        lines = 0.0
        for at in (3.1, 5.3):
            d = n.math("ABSOLUTE", n.math("SUBTRACT", z, at))
            lines = n.math("MAXIMUM", lines, n.math("SUBTRACT", 1.0, n.ramp(d, 0.16, 0.36)))
        lines = n.math("MULTIPLY", lines, n.math("MULTIPLY", n.math("GREATER_THAN", y, 12.4), n.math("LESS_THAN", y, 19.9)))
        # A green badge in a teal ring on the end of each roller.
        u, v = n.math("SUBTRACT", y, ROLLER[0]), n.math("SUBTRACT", z, ROLLER[1])
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
        end = n.math("GREATER_THAN", n.math("ABSOLUTE", x), 9.35)
        ring = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 1.62, 1.74)), end)
        badge = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 1.18, 1.3)), end)
        c = n.mix(n.math("MULTIPLY", lines, 0.75), c, rgb(0x4A4E52))
        c = n.mix(badge, n.mix(ring, c, rgb(0x35A890)), rgb(0x12941C))
        return c, r, (n.math("SUBTRACT", 1.0, n.math("MAXIMUM", lines, n.math("MULTIPLY", ring, 0.5))), 0.16)

    material(f"{p}.rail.plate", 0xE2E4E4, 0.34, 0.15, custom=rails, bevel=0.14)

    def shell(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        band = lambda v, lo, hi, e: n.math("MULTIPLY", n.ramp(v, lo - e, lo + e), n.math("SUBTRACT", 1.0, n.ramp(v, hi - e, hi + e)))
        # The visor wraps round the front of the helmet; a dark collar holds it.
        front = n.math("LESS_THAN", n.math("ADD", n.math("SUBTRACT", y, SEAT), n.math("MULTIPLY", n.math("ABSOLUTE", x), 0.55)), 0.0)
        visor = n.math("MULTIPLY", band(z, 22.35, 23.75, 0.07), front)
        collar = band(z, 20.95, 21.75, 0.08)
        c = n.mix(n.math("MAXIMUM", visor, collar), c, rgb(0x0C0E14))
        r = n.math("SUBTRACT", r, n.math("MULTIPLY", visor, 0.16))
        return c, r, (n.math("SUBTRACT", 1.0, n.math("MAXIMUM", visor, collar)), 0.1)

    material(f"{p}.robot.paint", 0xD01C0E, 0.24, 0.1, custom=shell, bevel=0.1)
    material(f"{p}.seat.paint", 0x3FA896, 0.35, 0.1, bevel=0.08)
    material(f"{p}.arm.plate", 0xDADCDC, 0.32, 0.3, bevel=0.05)
    material(f"{p}.hand.paint", 0xE0AC14, 0.35, 0.1, bevel=0.05)
    material(f"{p}.lever.dark", 0x1C1E22, 0.5, 0.4, bevel=0.03)


def carrier(m, p, whole=True):
    """The loader, or only its back half with the works showing in the cut."""
    body, rail, seat, arm = f"{p}.body.paint", f"{p}.rail.plate", f"{p}.seat.paint", f"{p}.arm.plate"
    ribs = []
    for y, w, top in HULL if whole else HULL[2:]:
        half = [(w, 0.6), (w * 0.97, top * 0.6), (w * 0.62, top * 0.93)]
        ribs.append([(x, y, z) for x, z in half + [(0, top)] + [(-x, z) for x, z in reversed(half)]])
    skin(m, ribs, body)
    for rib, mat in ((ribs[0], body if whole else f"{p}.works.dark"), (ribs[-1], body)):
        face(m, rib, mat, (0, 5, 3))

    for s in (-1, 1):
        # The guard flares a little towards the back.
        x = lambda y: 9.0 + 0.7 * smoothstep(8, 21, y)
        side = RAIL if whole else [*RAIL[1:-1], (0.0, 0.6)]
        outer, inner = [[(s * (x(y) - d), y, z) for y, z in side] for d in (0, 1.9)]
        middle = (s * 8.2, 6, 2.5)
        face(m, outer, rail, middle)
        face(m, inner, rail, middle)
        for k in range(len(RAIL) - 2):
            face(m, [outer[k], outer[k + 1], inner[k + 1], inner[k]], rail, (s * 8.2, 6, 1.5) if k < 4 else middle)
        if whole:
            # Without the side that lies on the floor and the end against the body.
            ends = [[(s * a, ROLLER[0] + 2.3 * cos(t), ROLLER[1] + 2.3 * sin(t)) for t in ((k / 4 - 0.375) * pi for k in range(8))] for a in (5.6, 9.4)]
            skin(m, ends, rail, inside=(s * 7.5, *ROLLER))
            face(m, ends[1], rail, (0, *ROLLER))
        else:
            face(m, [outer[0], outer[-1], inner[-1], inner[0]], rail, middle)

    lathe = lambda profile, mat: m.lathe(profile, mat, axis="z", at=(0, SEAT, 0), sides=8, caps=False)
    lathe([(11.2, 4.4), (13.9, 2.9), (13.9, 2.9, arm), (15.9, 2.7, arm)], seat)
    top = lathe([(15.3, 2.5), (18.5, 3.85), (21.3, 1.95), (23.0, 2.8), (24.7, 2.05)], f"{p}.robot.paint")[-1][0]
    crown = m.v((0, SEAT, 25.5))
    for a, b in zip(top, top[1:] + top[:1]):
        m.f((a, b, crown), f"{p}.robot.paint")
    # The left hand holds a tall lever, the right one a low lever.
    for s, hand in ((1, (3.4, 1.4, 19.9)), (-1, (-2.6, 2.0, 16.7))):
        m.tube([(s * 3.3, SEAT - 0.4, 19.4), (s * 4.5, SEAT - 3.2, 16.5), (hand[0], hand[1], hand[2] - 0.2)], 0.55, arm, 3, caps=False)
        m.ball(hand, (0.95, 0.95, 1.3), f"{p}.hand.paint", 4, 2)
        m.tube([(hand[0] * 0.9, hand[1] - 0.2, 11.6), (hand[0], hand[1], hand[2] - 0.4)], 0.36, f"{p}.lever.dark", 3, caps=False)


def fork(m, p):
    """Two tines on a slim gate. Its feet reach back to the rollers."""
    steel = f"{p}.rail.plate"
    for s in (-1, 1):
        m.prism([(-23.7, 0.6), (-10.2, 0.6), (-10.2, 2.1), (-23.7, 1.1)], s * 6.7 - 1.1, s * 6.7 + 1.1, steel, bevel=0)
        m.box((s * 6.9 - 0.6, -10.4, 0.6), (s * 6.9 + 0.6, -9.2, 28.2), steel, 0)
    m.box((-7.5, -10.4, 28.2), (7.5, -9.2, 29.6), steel, 0)
    m.box((-6.3, -10.2, 5.4), (6.3, -9.4, 6.7), steel, 0)


def rear(p):
    """The lone back half that one map leaves in a corner, on a single tile."""
    def build():
        paints(p)
        material(f"{p}.works.dark", 0x2B2119, 0.7, 0.3, bevel=0.05)
        m = Mesh("rear")
        carrier(m, p, whole=False)
        works, pipe = f"{p}.works.dark", f"{p}.lever.dark"
        for x, X, z, Z in ((-5.6, -1.2, 1.4, 5.2), (0.2, 5.4, 1.4, 4.0), (-3.6, 3.4, 6.2, 9.4)):
            m.box((x, -0.1, z), (X, 0.5, Z), works, 0)
        for x in (-4.4, 4.4):
            m.tube([(x, 0.1, 5.0), (x, 0.1, 8.2), (x * 0.6, 0.1, 9.8)], 0.5, pipe, 5)
        ob = m.object()
        bake([ob], 512, occlusion=3)
        # The paint is laid out for the whole loader, so it moves to its tile last.
        ob.data.transform(Matrix.Translation((0, -11.4, -0.5)))
    return build


def loader(p, forked):
    def build():
        paints(p)
        m = Mesh("loader")
        carrier(m, p)
        if forked:
            fork(m, p)
        ob = m.object()
        bake([ob], 1024, occlusion=3)
        ob.data.transform(Matrix.Translation((0, 0, -0.5)))
    return build


def about(covers):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": ["underside", "face of the robot"]}


MODELS = {
    "robot-loader": (loader("robot-loader", False), about(["05F20", "08F38", "08F39", "08F41", "08F42", "08F43", "08F44", "08F45"])),
    "robot-loader-rear": (rear("robot-loader-rear"), about(["05F20"])),
    "robot-loader-fork": (loader("robot-loader-fork", True), about(["05F19", "05F20"])),
}

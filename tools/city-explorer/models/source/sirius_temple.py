"""The Church of Sirius' square altars and its gilt thorn spire. A gilt feather
in high relief covers each face of an altar, and curled horns rise at two of
its corners. One altar holds a red bowl, the other a red pyramid."""

from statue_parts import *

HALF, HIGH = 6.3, 11.2


def altar(m, dark, gilt, bronze, horn):
    m.box((-HALF - 0.7, -HALF - 0.7, 0), (HALF + 0.7, HALF + 0.7, 0.8 * T), dark, 0.3)
    m.box((-HALF + 0.5, -HALF + 0.5, 0.8 * T), (HALF - 0.5, HALF - 0.5, (HIGH - 0.6) * T), dark, 0.1)
    m.box((-HALF - 0.1, -HALF - 0.1, (HIGH - 0.7) * T), (HALF + 0.1, HALF + 0.1, HIGH * T), gilt, 0.3)
    up = lambda p: (p[0], p[1], p[2] * T)
    for turn in range(4):
        with m.at(turn=turn * 90):
            # Barbs hang from the feather's spine, each row over the next.
            for row in range(6):
                for s in (-1, 1):
                    y, z = HALF - 0.5, HIGH - 0.7 - row * 1.36
                    root, low, rib, tip = map(up, ((0, y + 0.75, z), (0, y + 0.6, z - 2.2), (s * 2.7, y + 1, z - 1.35), (s * (HALF - 0.75), y + 0.12, z - 2.9)))
                    inside = up((0, 0, z - 2))
                    m.face([root, rib, tip], inside, gilt)
                    m.face([low, rib, tip], inside, bronze)
                    m.face([root, low, rib], inside, gilt)
            with m.at((HALF - 0.1, HALF - 0.1, 0), 45):
                m.tube([(0, 0, 0.8 * T), (0, 0, HIGH * T)], 0.55, dark, sides=5)
                if turn % 2:
                    path = [(-0.4, 0, -0.1), (1.1, 0, 1.2), (2, 0, 3), (1.6, 0, 5), (0.2, 0, 6.1), (-1.2, 0, 5.9)]
                    keys = [(i, x, y, (HIGH + z) * T) for i, (x, y, z) in enumerate(path)]
                    m.tube([curve(keys, i / 2) for i in range(11)], lambda t: lerp(0.65, 0.12, t), horn, sides=6)
                    m.tube([up((x, 0, HIGH + z)) for x, z in ((0.2, -0.4), (1.8, 0.1), (2.4, 1.3))], lambda t: lerp(0.4, 0.08, t), horn, sides=5)


def brazier(top):
    R = f"temple-brazier-{top}"

    def build():
        dark = stone(f"{R}.block.dark", 0x2A1C22, 0x140C10, 0.5)
        gilt = metal(f"{R}.gilt.trim", 0xD08A3A, 0.32, 0x6A3416)
        bronze = metal(f"{R}.bronze.plate", 0xA85A2C, 0.4, 0x4A2010)
        horn = coat(f"{R}.horn.claw", 0x1C1024, 0.3, bevel=0.05)
        red = lacquer(f"{R}.{top}.paint", 0x96201C, 0.16, 0x4A1414)
        m = Prop()
        altar(m, dark, gilt, bronze, horn)
        if top == "pyramid":
            m.loft([square(r, z * T) for r, z in ((4.9, HIGH), (4.9, HIGH + 0.35), (0.08, 17.9))], red)
        else:
            m.turned([(r, (HIGH + h) * T) for r, h in ((2.8, 0), (1.7, 0.4), (1.8, 0.7), (4, 1.4), (6, 2.7), (7.1, 4.3), (7.4, 5.4), (7, 5.6), (6.1, 4.3), (3.8, 2.9), (0, 2.4))], red, 22)
        finish(m, angle=40)
    return build


def blade(m, foot, tip, w, z, top, front, back):
    """A long leaf with a raised rib, from a wide foot to a point."""
    d = Vector((tip[0] - foot[0], tip[1] - foot[1]))
    way = d.normalized()
    across = Vector((-way.y, way.x))
    at = lambda t, s, lift: (foot[0] + d.x * t + across.x * s * w - way.x * lift, foot[1] + d.y * t + across.y * s * w - way.y * lift, lerp(z, top, t) * T)
    rows = [[at(t, -s, 0), at(t, 0, lift), at(t, s, 0)] for t, s, lift in ((0, 1, 1.5), (0.35, 0.78, 1.2), (0.75, 0.38, 0.7))]
    inside, point = at(0.4, 0, -3), at(1, 0, 0)
    for a, b in zip(rows, rows[1:]):
        for j, mat in ((0, back), (1, front)):
            m.face([a[j], a[j + 1], b[j + 1], b[j]], inside, mat)
    for j, mat in ((0, back), (1, front)):
        m.face([rows[2][j], rows[2][j + 1], point], inside, mat)
    rear = [rows[0][0], rows[1][0], rows[2][0], point, rows[2][2], rows[1][2], rows[0][2]]
    m.face(rear, at(0.4, 0, 3), back)
    m.face(rows[0], at(0.4, 0, 0.3), back)


def thorns():
    R = "thorn-spire"
    gilt = metal(f"{R}.gilt.trim", 0xD08A3A, 0.32, 0x6A3416)
    bronze = metal(f"{R}.bronze.plate", 0x8E5A24, 0.4, 0x40200E)
    core = metal(f"{R}.core.dark", 0x4A1E14, 0.5)
    thorn = coat(f"{R}.thorn.claw", 0x1C1024, 0.3, bevel=0.05)
    m = Prop()
    m.loft([circle(8, r, z, pi / 8) for r, z in ((11.2, 0), (10.8, 0.7), (9, 1.4))], thorn)
    m.loft([circle(8, r, z * T, pi / 8) for r, z in ((7.6, 0.8), (3.9, 8.5), (0.3, 16.6))], core)
    for i in range(8):
        a = (i + 0.5) * pi / 4
        c, s = cos(a), sin(a)
        blade(m, (9.4 * c, 9.4 * s), (0.2 * c, 0.2 * s), 2.7, 0.6, 17.9, gilt, bronze)
    # On either side stand a short blade and two thorns.
    for a in (0.75 * pi, 1.75 * pi):
        c, s = cos(a), sin(a)
        blade(m, (12.8 * c, 12.8 * s), (6.6 * c, 6.6 * s), 2.7, 0, 9, gilt, bronze)
        for r, path in ((2.6, ((5.5, 4), (8.4, 9.4), (11.9, 15.4))), (2.3, ((7.5, 2), (9.4, 6.4), (12.4, 11)))):
            m.tube([(q * c, q * s, z * T) for q, z in path], lambda t: lerp(r, 0.1, t), thorn, sides=5)
    finish(m, angle=30)


USES = ["statue_parts.py"]
MODELS = {
    "temple-brazier-bowl": prop(brazier("bowl"), ["36F109"], ["back", "which corners carry horns"]),
    "temple-brazier-pyramid": prop(brazier("pyramid"), ["36F110"], ["back", "which corners carry horns"]),
    "thorn-spire": prop(thorns, ["36F111"], ["back"]),
}

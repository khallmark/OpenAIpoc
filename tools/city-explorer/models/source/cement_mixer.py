"""Cement mixer: a steel drum on a stand, tipped to pour into a trough. Outline
from the sprites 27F98-99 and 27F144-153, which cover three tiles by two and
two floors. The mouth looks along +X, as on the maps."""

from ground_vehicle_parts import *

USES = ["ground_vehicle_parts.py"]
R = "cement-mixer"
STEEL, INSIDE, RING, POST, FOOT, TROUGH, CEMENT = (f"{R}.{n}" for n in (
    "drum.trim", "mouth.dark", "ring.paint", "post.trim", "foot.plate", "trough.paint", "cement.plate"))

LEAN = math.radians(19.3)
START = Vector((-28, 0, 37.9))  # the back of the drum, on its axis
# Along the drum from there, and out from its axis.
SHELL = [(-4.3, 0.0), (-4.3, 4.0), (-3.8, 8.2), (-2.5, 13.0), (-0.4, 16.5), (3, 18.4), (8, 19.5), (15, 20.1), (23, 20.1), (30, 19.5), (36, 18.0), (40, 15.6), (44, 11.9), (47.5, 8.9), (50, 7.8), (52.8, 7.5)]
RINGS = [(2.2, 19.2), (13.0, 21.1), (24.5, 21.2), (36.0, 19.3)]
HALF, STUDS = 2.3, 88
DRUM = Matrix.Translation(START) @ Matrix.Rotation(LEAN, 4, "Y")


def paints():
    def turned(n):
        """Along the drum, and the angle round it."""
        back = DRUM.inverted()
        at = lambda row: n.new("VectorMath", {0: n.pos, 1: tuple(row[:3])}, operation="DOT_PRODUCT").outputs["Value"]
        u, v, w = (n.math("ADD", at(back[i]), back[i][3]) for i in range(3))
        return u, n.math("ARCTAN2", w, v)

    def brushed(n, c, r):
        # Fine turning marks round the drum and one welded seam at the neck.
        u, _ = turned(n)
        marks = n.noise(1.0, 3, n.new("CombineXYZ", {0: n.math("MULTIPLY", u, 2.4)}).outputs[0], 0.6)
        weld = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", u, 47.4)), 0.16, 0.42))
        c = n.mix(n.math("MULTIPLY", n.ramp(marks, 0.35, 0.7), 0.35), c, rgb(0x9AA3AC))
        c = n.mix(n.math("MULTIPLY", weld, 0.4), c, rgb(0x5C646C))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", marks, 0.5), 0.14)), (weld, 0.03)

    material(STEEL, 0xC9CFD4, 0.27, 0.8, custom=brushed, bevel=0.1)

    def studs(n, c, r):
        # Three rows of raised gold studs on a brown band.
        u, a = turned(n)
        turn = n.math("MULTIPLY", n.math("ADD", n.math("DIVIDE", a, TAU), 0.5), float(STUDS))
        on = 0.0
        for at, _ in RINGS:
            near = n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", u, at)), HALF - 0.12)
            row = n.math("DIVIDE", n.math("ADD", n.math("SUBTRACT", u, at), HALF), 2 * HALF / 3)
            far = lambda v: n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
            d = n.math("MAXIMUM", far(row), far(turn))
            on = n.math("MAXIMUM", on, n.math("MULTIPLY", near, n.math("SUBTRACT", 1.0, n.ramp(d, 0.27, 0.36))))
        c = n.mix(on, rgb(0x7E4414), rgb(0xE9BE1C))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", on, 0.1)), (on, 0.35)

    material(RING, 0xC98A1C, 0.42, 0.25, custom=studs, bevel=0.1)
    material(INSIDE, 0x101114, 0.7, 0.3, bevel=0)
    material(POST, 0x7C7F7C, 0.42, 0.6, bevel=0.1)
    material(FOOT, 0x7A5A48, 0.6, 0.1, bevel=0.1)
    material(TROUGH, 0x84701C, 0.5, 0.15, wear=(0xD8AC3C, 0.5), bevel=0.16)
    material(CEMENT, 0x9A9CA0, 0.75, 0.0, vary=(0x84868C, 0.35, 0.5), bevel=0)


def drum(m):
    m.xf = DRUM
    m.lathe(SHELL, STEEL, axis="x", sides=44, caps=False, flow=1)
    # A rolled lip round the dark mouth.
    m.lathe([(52.3, 7.4), (52.8, 8.6), (54.8, 8.7), (55.5, 7.9), (55.1, 7.0), (55.1, 7.0, INSIDE), (46.0, 6.7), (43.0, 0.0)], STEEL, axis="x", sides=30, caps=False, flow=1)
    for u, r in RINGS:
        m.lathe([(u - HALF, r - 2.6), (u - HALF, r - 0.25), (u - HALF, r - 0.25), (u - HALF + 0.25, r), (u + HALF - 0.25, r), (u + HALF, r - 0.25), (u + HALF, r - 0.25), (u + HALF, r - 2.6)],
                RING, axis="x", sides=44, caps=False, flow=1)
    m.xf = Matrix()


def stand(m):
    """Two posts on each side carry the second and third ring on rollers."""
    side, turn = 11.0, []
    for u, r in RINGS[1:3]:
        # The point of the ring below its middle, at this distance out.
        deep = math.sqrt(r * r - side * side)
        turn.append(DRUM @ Vector((u, side, -deep)))
    for p in turn:
        for s in (-1, 1):
            x, y, top = p.x, s * side, p.z
            m.box((x - 3.5, y - 2.8, 0), (x + 3.5, y + 2.8, 1.3), FOOT, 0.25)
            m.lathe([(1.3, 1.45), (top - 2.6, 1.45)], POST, axis="z", at=(x, y, 0), sides=12, caps=False)
            keep = Matrix.Translation((x, y, top - 1.9)) @ Matrix.Rotation(LEAN, 4, "Y")
            m.xf = keep
            m.lathe([(-2.5, 1.95), (2.5, 1.95)], RING, axis="x", sides=14)
            m.box((-3.3, -0.7, -2.0), (-2.6, 0.7, 0.7), POST, 0)
            m.box((2.6, -0.7, -2.0), (3.3, 0.7, 0.7), POST, 0)
            m.box((-3.3, -1.5, -2.9), (3.3, 1.5, -2.1), POST, 0)
            m.xf = Matrix()
        m.box((p.x - 0.8, -side + 1.3, 5.6), (p.x + 0.8, side - 1.3, 7.2), POST, 0.15)
    for s in (-1, 1):
        m.box((turn[0].x + 1.3, s * side - 0.8, 5.6), (turn[1].x - 1.3, s * side + 0.8, 7.2), POST, 0.15)


def trough(m):
    ring = lambda x, y, z: [(22.2 + a * x, b * y, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # Outside up, over a flat rim, and down inside to the cement.
    rows = [ring(6.6, 6.6, 0), ring(12.0, 12.2, 12.2), ring(12.0, 12.2, 13.0), ring(10.9, 11.1, 13.0), ring(8.5, 8.7, 5.4)]
    skin(m, rows[:2], TROUGH, wrap=True, smooth=False)
    skin(m, rows[1:3], TROUGH, wrap=True, smooth=False)
    for i in range(4):
        k = (i + 1) % 4
        face(m, [rows[2][i], rows[2][k], rows[3][k], rows[3][i]], TROUGH, (22.2, 0, 0))
        a, b = Vector(rows[3][i]), Vector(rows[3][k])
        face(m, [rows[3][i], rows[3][k], rows[4][k], rows[4][i]], TROUGH, (a + b) - Vector((22.2, 0, 8)))
    # The heap under the mouth, and the stream that feeds it.
    heap = []
    for r, z in ((1.0, 5.6), (0.72, 7.0), (0.42, 8.6), (0.18, 9.4), (0.0, 9.6)):
        row = []
        for i in range(24):
            a = (i + 0.5) * TAU / 24
            k = (abs(cos(a)) ** 5 + abs(sin(a)) ** 5) ** -0.2 if r > 0.9 else 1
            row.append((23.4 + 9.0 * r * k * cos(a) - 1.2 * (r > 0.9), 9.0 * r * k * sin(a), z))
        heap.append(row)
    skin(m, heap, CEMENT, wrap=True, inside=(22.2, 0, 2))
    mouth = DRUM @ Vector((52.5, 0, -4.6))
    path = [(mouth.x, 0, mouth.z), (mouth.x + 1.7, 0, mouth.z - 0.8), (mouth.x + 2.5, 0, mouth.z - 3.2), (mouth.x + 2.8, 0, 8.6)]
    rows = []
    for (x, y, z), w, d, tip in zip(path, (4.2, 4.0, 3.2, 3.6), (0.9, 1.1, 1.5, 1.9), (1.2, 0.7, 0.15, 0.0)):
        rows.append([(x + d * cos(k * TAU / 14) * cos(tip), w * sin(k * TAU / 14), z + d * cos(k * TAU / 14) * sin(tip)) for k in range(14)])
    skin(m, rows, CEMENT, wrap=True)


def build():
    paints()
    m = Mesh("mixer")
    drum(m)
    stand(m)
    trough(m)
    bake([m.object()], 1024, occlusion=6)


MODELS = {R: (build, {
    "kind": "prop", "space": "ground", "status": "pilot", "covers": [f"27F{n}" for n in (98, 99, *range(144, 154))],
    "inferred": ["back end of the drum", "posts on the far side", "cross bars of the stand"]})}

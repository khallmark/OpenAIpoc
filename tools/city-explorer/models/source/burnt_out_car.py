"""Burnt-out car: the shell of a two-door saloon with one door hanging open.
Outline from the sprites 28F19-25. The maps also scatter its tiles singly, so
it is hollow sheet metal that can be cut anywhere.

Points are (x, f, z): x to the car's left, f towards the nose, z up. The car
stands a little askew on its tiles."""

from ground_vehicle_parts import *

USES = ["ground_vehicle_parts.py"]
ASH, CHAR, RUST, SOOT, RIM, WIRE, BUMPER = "ash.paint", "char.paint", "rust.plate", "soot.dark", "rim.trim", "wire.dark", "bumper.paint"

PLACE = Matrix.Translation((1.3, -1.0, 0)) @ Matrix.Rotation(math.radians(5.7), 4, "Z")
P = lambda x, f, z: (x, -f, z)

SILL, AXLE, ARCH, WHEEL = 2.2, 4.4, 5.1, 4.1
WHEELS = (22.4, -22.4)
HINGE, LATCH = 12.6, -4.4  # ends of the door opening
# f, half width, height of the crease where the side meets the lid.
CREASE = [(-34, 9.3, 9.5), (-31, 10.0, 10.8), (-25, 10.35, 11.4), (-18, 10.4, 11.6), (0, 10.45, 11.6), (14, 10.4, 11.3), (20, 10.3, 10.8), (28, 10.1, 9.9), (33, 9.7, 8.8), (34.4, 9.0, 7.6)]


class Shell(Mesh):
    """Puts the name of the model before each finish."""

    def slot(self, name):
        return super().slot(f"{self.name}.{name}")


def paints(p):
    def scorched(light, dark, low):
        """Bare metal: broad bleached streaks across the lids, and sides that
        the fire left dark from the ground up."""
        def custom(n, c, r):
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            cloud = n.ramp(n.noise(1.0, 3, n.scaled((0.05, 0.30, 0.05)), 0.5), 0.34, 0.66)
            c = n.mix(cloud, rgb(dark), rgb(light))
            across = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[0])
            c = n.mix(n.math("MULTIPLY", n.ramp(across, 0.55, 0.9), 0.62), c, rgb(low))
            c = n.mix(n.math("MULTIPLY", n.ramp(z, 11.6, 4.0), 0.88), c, rgb(low))
            return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 0.5, cloud), 0.12)), None
        return custom

    material(f"{p}.{ASH}", 0xC4C6C4, 0.62, 0.15, custom=scorched(0xCDCFCC, 0x8E9492, 0x36342B), bevel=0.12)
    material(f"{p}.{CHAR}", 0x7D8886, 0.66, 0.15, custom=scorched(0x84908D, 0x5C6563, 0x272821), bevel=0.12)
    material(f"{p}.{RUST}", 0x6C5D42, 0.82, 0.0, vary=(0x574632, 0.12, 0.6), bevel=0.1)
    material(f"{p}.{SOOT}", 0x1B1C1A, 0.88, 0.0, vary=(0x2A2A27, 0.15, 0.6), bevel=0.05)
    material(f"{p}.{RIM}", 0x66564A, 0.7, 0.15, vary=(0x51433A, 0.2, 0.5), bevel=0.08)
    material(f"{p}.{WIRE}", 0x585A5B, 0.7, 0.5, bevel=0.03)
    material(f"{p}.{BUMPER}", 0x86301C, 0.66, 0.0, vary=(0x6A2716, 0.12, 0.6), bevel=0.15)


def side(m, s, fs, low, high, mat, bulge=0.45, thick=0.4):
    """Body side between two heights, following the crease in plan."""
    rows = []
    for f in fs:
        w, _ = curve(CREASE, f)
        a, b = low(f), high(f)
        rows.append([P(s * (w - 0.55 * (1 - k / 4) ** 2 + bulge * sin(pi * k / 4) - (0.35 if k == 4 else 0)), f, lerp(a, b, k / 4)) for k in range(5)])
    sheet(m, rows, thick, mat, SOOT, P(0, (fs[0] + fs[-1]) / 2, 6))


def lid(m, fs, mat, crown, dent, thick=0.35, rust=None, lap=0.06):
    """Bonnet or boot lid: crowned across, buckled a little by the heat."""
    rows = []
    for f in fs:
        w, z = curve(CREASE, f)
        row = []
        for k in range(9):
            u = k / 4 - 1
            # The edge laps over the side of the body.
            row.append(P(u * (w + lap), f, z + 0.1 + crown * (1 - abs(u) ** 3) + dent(u, f)))
        rows.append(row)
    sheet(m, rows, thick, (lambda i, j: RUST if rust and rust(i) else mat), SOOT, P(0, sum(fs) / len(fs), -40))


def span(a, b, n):
    return [lerp(a, b, k / n) for k in range(n + 1)]


def body(m):
    crease = lambda f: curve(CREASE, f)[1]

    def sill(f):
        reach = min((abs(f - w) for w in WHEELS))
        return max(SILL, AXLE + math.sqrt(ARCH**2 - reach**2)) if reach < ARCH else SILL

    def stations(a, b, wheel):
        # Close together over the arch, so its edge stays round.
        arc = [wheel + (ARCH - 1e-7) * cos(k * pi / 10) for k in range(10, -1, -1)]
        return [a, lerp(a, arc[0], 0.5), arc[0] - 0.02, *arc, arc[-1] + 0.02, lerp(arc[-1], b, 0.5), b]

    for s in (-1, 1):
        side(m, s, stations(HINGE + 0.2, 34.0, WHEELS[0]), sill, crease, ASH)
        side(m, s, stations(-33.8, LATCH - 0.4, WHEELS[1]), sill, crease, CHAR)
        # Sill under the door.
        m.box((s * 10.2 - 0.7, -HINGE, 1.3), (s * 10.2 + 0.7, -LATCH, 2.9), CHAR, 0.2)
        for f in WHEELS:
            wheel(m, s, f)
            well(m, s, f)
    # The right door is still shut.
    side(m, -1, span(LATCH, HINGE, 4), lambda f: 3.0, crease, ASH)

    heat = lambda u, f: 0.22 * sin(0.42 * f + 1.4 * u) * (1 - u * u)
    lid(m, [14.6, 16, 18, 21, 24, 27, 30, 32, 33.3, 34.2], ASH, 1.0, heat, rust=lambda i: i == 8)
    lid(m, [-34.0, -33.2, -32, -29, -26, -23, -20.5, -19.2], CHAR, 0.8, lambda u, f: 0.16 * sin(0.5 * f + u), rust=lambda i: i == 0)
    # Scuttle under the windscreen and shelf under the rear window.
    lid(m, [11.6, 12.6, 14.2], RUST, 0.7, lambda u, f: 0)
    lid(m, [-18.9, -17.4, -14.6], RUST, 0.5, lambda u, f: 0, lap=-0.9)
    nose(m)
    tail(m)
    # Floor and the two bulkheads.
    m.box((-9.8, -16.6, 1.4), (9.8, 16.6, 1.9), SOOT, 0)
    for y, Y in ((-33.6, -16.6), (16.6, 33.4)):
        m.box((-5.5, y, 1.4), (5.5, Y, 1.9), SOOT, 0)
    m.box((-9.8, -12.4, 1.9), (9.8, -11.9, 11.0), SOOT, 0)
    m.box((-9.8, 17.0, 1.9), (9.8, 17.5, 11.2), SOOT, 0)


def well(m, s, f):
    """Sooty half drum over a wheel."""
    rows = [[P(x, f + (ARCH + 0.05) * cos(k * pi / 10), max(1.9, AXLE + (ARCH + 0.05) * sin(k * pi / 10))) for k in range(11)] for x in (s * 5.6, s * 9.9)]
    # It is seen from the wheel's side.
    skin(m, rows, SOOT)
    m.faces[-10:] = [q[::-1] for q in m.faces[-10:]]
    face(m, rows[0], SOOT, P(0, f, AXLE))


def wheel(m, s, f):
    """A bare rim. The tyre burnt away, so the car sits low."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation(P(s * 7.9, f, WHEEL)) @ Matrix.Rotation(0 if s > 0 else pi, 4, "Z")
    m.lathe([(-1.7, 3.0), (-1.7, WHEEL), (-1.0, WHEEL - 0.6), (1.2, WHEEL - 0.6), (1.4, WHEEL), (1.9, WHEEL - 0.1), (1.0, WHEEL - 1.1), (0.7, 2.3), (1.4, 1.2), (1.45, 0.0)], RIM, axis="x", sides=18, flow=1)
    for k in range(5):
        a = k * TAU / 5
        m.lathe([(0.95, 0.42), (1.02, 0.0)], SOOT, axis="x", at=(0, 1.85 * cos(a), 1.85 * sin(a)), sides=6, caps=False, flow=1)
    m.xf = keep


def nose(m):
    # Front panel with empty lamp sockets and a slot where the grille was.
    w = 9.1
    z = lambda x: curve(CREASE, 34.2)[1] + 0.95 * (1 - abs(x / w) ** 3)
    f = lambda x: 34.0 + 0.7 * (1 - (x / w) ** 2)
    rows = [[P(x, f(x) - 0.4 * (k == 0), lerp(3.4, z(x), k / 2)) for x in span(-w, w, 8)] for k in range(3)]
    sheet(m, rows, 0.4, ASH, SOOT, P(0, 20, 5))
    for s in (-1, 1):
        m.lathe([(-f(6.6) - 0.35, 1.75), (-f(6.6) - 0.5, 1.6), (-f(6.6) - 0.35, 1.35), (-f(6.6) - 0.35, 1.35, SOOT), (-f(6.6) + 0.1, 1.2, SOOT), (-f(6.6) + 0.12, 0.0, SOOT)], RIM, at=(s * 6.6, 0, 5.9), sides=14, caps=False, flow=1)
    m.box((-4.4, -35.15, 5.0), (4.4, -34.0, 6.9), SOOT, 0.1)
    for h in (5.45, 6.05, 6.65):
        m.box((-4.3, -35.4, h - 0.12), (4.3, -35.0, h + 0.12), RIM, 0)
    bar = [P(-9.9, 31.0, 4.0), P(-9.8, 33.6, 3.95), P(-8.2, 35.6, 3.85), P(-4, 36.4, 3.7), P(0, 36.6, 3.5), P(4, 36.4, 3.3), P(8.2, 35.5, 3.05), P(9.7, 33.2, 2.9), P(9.8, 31.2, 2.8)]
    # It hangs lower on the left.
    m.tube(bar, 1.2, BUMPER, 10, shape=lambda t, a: 1 + 0.45 * abs(sin(a)) - 0.25 * abs(cos(a)))


def tail(m):
    w = 9.4
    f = lambda x: -34.0 - 0.4 * (1 - (x / w) ** 2)
    rows = [[P(x, f(x), lerp(3.2, 9.45 + 0.75 * (1 - abs(x / w) ** 3), k / 2)) for x in span(-w, w, 8)] for k in range(3)]
    sheet(m, rows, 0.4, CHAR, SOOT, P(0, -20, 6))
    for s in (-1, 1):
        m.box((s * 7.0 - 1.9, 34.1, 6.4), (s * 7.0 + 1.9, 34.75, 8.4), SOOT, 0.15)
    bar = [P(-10.0, -31.4, 4.4), P(-9.7, -33.8, 4.4), P(-7.5, -35.3, 4.4), P(0, -35.8, 4.3), P(7.5, -35.3, 4.4), P(9.7, -33.8, 4.4), P(10.0, -31.4, 4.4)]
    m.tube(bar, 0.85, RUST, 8, shape=lambda t, a: 1 + 0.4 * abs(sin(a)) - 0.2 * abs(cos(a)))


def cabin(m):
    # The roof has sagged in the middle. Its front edge has rusted through its paint.
    edge = [(5.4, 17.2), (4.4, 17.6), (1, 18.0), (-3, 18.15), (-7, 18.0), (-11, 17.6), (-13.6, 16.9)]
    rows = []
    for f, z in edge:
        sag = 0.55 * max(0, 1 - ((f + 3) / 8) ** 2)
        rows.append([P(u * 8.3, f - 0.9 * u * u * (1 if f > 0 else -0.6), z - 0.9 * abs(u) ** 4 - sag * (1 - u * u) ** 2) for u in span(-1, 1, 8)])
    sheet(m, rows, 0.4, lambda i, j: RUST if i == 0 else ASH, SOOT, P(0, -4, -40))
    for s in (-1, 1):
        # Windscreen pillar, door pillar, and the frame of the small rear window.
        rod = lambda pts, r, mat=ASH: m.tube([P(s * x, f, z) for x, f, z in pts], r, mat, 6, shape=lambda t, a: 1 + 0.35 * abs(cos(a)))
        rod([(9.7, 13.3, 11.3), (9.05, 9.2, 14.2), (8.2, 4.6, 16.6)], 0.5)
        rod([(10.0, LATCH - 0.7, 2.6), (10.0, LATCH - 0.7, 11.4), (9.2, LATCH - 0.8, 14.2), (8.2, LATCH - 0.9, 16.9)], 0.62)
        rod([(8.2, 4.4, 16.6), (8.35, -3, 17.0), (8.2, -11.5, 16.4)], 0.42)
        # The broad quarter panel, with its window left open.
        lean = lambda f, z: P(s * (10.15 - 0.36 * (z - 11.4)), f, z)
        rows = [[lean(lerp(a, b, k / 3), z) for k in range(4)] for z, a, b in ((11.3, -10.6, -20.6), (12.8, -10.9, -19.1), (14.8, -10.5, -16.7), (16.6, -9.4, -13.6))]
        sheet(m, rows, 0.45, ASH, SOOT, P(0, -14, 13))
    # Header rail over the empty windscreen.
    m.tube([P(x, 5.1 - 0.9 * (x / 8.3) ** 2, 16.9 - 0.5 * (x / 8.3) ** 4) for x in span(-8.2, 8.2, 8)], 0.45, RUST, 6)


def inside(m):
    # Dashboard, steering column and wheel; the car is driven from the left.
    m.prism([(-14.2, 6.6), (-10.6, 7.4), (-10.4, 9.6), (-14.2, 10.9)], -9.5, 9.5, SOOT, bevel=0.3)
    m.tube([P(4.6, 11.5, 8.6), P(4.6, 7.9, 10.2)], 0.3, WIRE, 5)
    hub, u, v = Vector(P(4.6, 7.9, 10.2)), Vector((1, 0, 0)), Vector((0, 0.41, 0.91))
    hoop = [hub + (u * cos(k * TAU / 14) + v * sin(k * TAU / 14)) * 2.3 for k in range(15)]
    m.tube(hoop, 0.24, WIRE, 5, caps=False)
    for k in (1, 6, 10.5):
        a = k * TAU / 14
        m.tube([hub, hub + (u * cos(a) + v * sin(a)) * 2.2], 0.17, WIRE, 4, caps=False)
    # Only the springs and frames of the seats are left.
    for x, f, w in ((-5.0, 3.4, 3.4), (5.0, 3.4, 3.4), (0, -8.2, 8.6)):
        m.box((x - w, -f - 2.6, 2.0), (x + w, -f + 3.4, 3.4), SOOT, 0.15)
        base = [(x - w, f + 2.8, 4.6), (x - w, f - 3.2, 4.2), (x - w * 0.9, f - 5.6, 12.4), (x + w * 0.9, f - 5.6, 12.4), (x + w, f - 3.2, 4.2), (x + w, f + 2.8, 4.6)]
        m.tube([P(*p) for p in base + base[:1]], 0.3, WIRE, 5, caps=False)
        for k in range(1, 5):
            t = k / 5
            m.tube([P(x - w, f + 2.8 - 6 * t, 4.6 - 0.4 * t), P(x, f + 2.8 - 6 * t, 4.0), P(x + w, f + 2.8 - 6 * t, 4.6 - 0.4 * t)], 0.17, WIRE, 4, caps=False)
            q = lerp(1, 0.9, t)
            m.tube([P(x - w * q, f - 3.2 - 2.4 * t, 4.2 + 8.2 * t), P(x, f - 3.9 - 2.4 * t, 4.2 + 8.2 * t), P(x + w * q, f - 3.2 - 2.4 * t, 4.2 + 8.2 * t)], 0.17, WIRE, 4, caps=False)


def door(m):
    """The left door, swung wide on its front hinges."""
    keep, long = m.xf, HINGE - LATCH - 0.3
    m.xf = keep @ Matrix.Translation(P(10.6, HINGE, 0)) @ Matrix.Rotation(math.radians(6), 4, "Z")
    rows = [[(long * i / 6, -0.45 * sin(pi * k / 4), lerp(2.9, 11.3 - 0.06 * i, k / 4)) for k in range(5)] for i in range(7)]
    sheet(m, rows, 0.5, ASH, SOOT, (long / 2, 9, 7))
    # The lining has gone, which leaves the braces.
    for z in (3.5, 9.4):
        m.box((0.7, 0.3, z), (long - 0.6, 0.75, z + 0.9), WIRE, 0)
    for x in (0.9, long / 2, long - 0.9):
        m.box((x - 0.45, 0.28, 3.5), (x + 0.45, 0.7, 10.3), WIRE, 0)
    m.box((long - 4.2, -0.85, 8.7), (long - 1.4, -0.3, 9.4), RIM, 0.1)
    for z in (4.6, 9.2):
        m.box((-1.2, -0.4, z - 0.5), (0.3, 0.5, z + 0.5), WIRE, 0)
    m.xf = keep


def build():
    paints("burnt-out-car")
    m = Shell("burnt-out-car")
    m.xf = PLACE
    body(m)
    cabin(m)
    inside(m)
    door(m)
    bake([m.object()], 1024, occlusion=5)


def boot():
    """The back of a car, cut off ahead of the rear window. The maps use its
    tile alone as litter."""
    paints("burnt-out-car-boot")
    m = Shell("burnt-out-car-boot")
    m.xf = Matrix.Translation((0, -26.6, -1.3))
    for s in (-1, 1):
        side(m, s, span(-33.8, -18.4, 4), lambda f: SILL, lambda f: curve(CREASE, f)[1], CHAR)
    lid(m, [-34.0, -33.2, -32, -29, -26, -23, -20.5, -18.2], CHAR, 0.8, lambda u, f: 0.16 * sin(0.5 * f + u), rust=lambda i: i == 0)
    tail(m)
    m.box((-9.8, 18.6, 1.4), (9.8, 33.6, 1.9), SOOT, 0)
    # The spare wheel still stands in its well.
    m.lathe([(18.9, 2.3), (18.9, 3.4), (19.3, 3.75), (21.7, 3.75), (22.1, 3.4), (22.1, 0.0)], SOOT, at=(-4.4, 0, 5.7), sides=20, caps=False)
    m.lathe([(19.8, 0.0), (19.8, 1.4), (19.5, 1.9), (18.95, 2.5)], RIM, at=(-4.4, 0, 5.7), sides=20, caps=False, flow=-1)
    bake([m.object()], 512, occlusion=5)


ABOUT = {"kind": "prop", "space": "ground", "status": "pilot"}
MODELS = {
    "burnt-out-car": (build, {**ABOUT, "covers": [f"28F{n}" for n in range(19, 26)], "inferred": ["right side", "tail panel", "seat frames and steering wheel"]}),
    "burnt-out-car-boot": (boot, {**ABOUT, "covers": ["28F25"], "inferred": ["tail panel", "spare wheel"]}),
}

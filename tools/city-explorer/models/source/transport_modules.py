"""Transport modules: one open crate, three interiors (plates V32 to V34;
VEHEQUIP icons 39 to 41).

The original always shows the crate without roof and front wall. The origin is
the middle of its underside and the open side faces forward."""

from equipment_parts import *

USES = ["equipment_parts.py"]
W, D, H = 2.80, 2.76, 2.09  # 2 x 2 cells; depth and height from the plate's perspective
# The strap across each side wall, from the top at the back to the bottom at the front.
F0, F1, Z0, Z1 = -D / 2 + 0.17, D / 2 - 0.19, 0.22, H - 0.17
RUN = Vector((0, F1 - F0, Z0 - Z1))


# ------------------------------------------------------------------ patterns


def drilled(pitch, rails):
    """A row of round holes along the middle of the strap; rails adds another
    along the top rail."""
    d = RUN.normalized()

    def paint(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs

        def row(along, across):
            a = n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", along, pitch)), 0.5)
            b = n.math("DIVIDE", across, pitch)
            return n.math("SUBTRACT", 1.0, n.ramp(n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b))), 0.26, 0.33))
        y = n.math("SUBTRACT", x[1], (F0 + F1) / 2)
        z = n.math("SUBTRACT", x[2], (Z0 + Z1) / 2)
        dot = lambda p, q: n.math("ADD", n.math("MULTIPLY", y, p), n.math("MULTIPLY", z, q))
        k = row(dot(d.y, d.z), dot(-d.z, d.y))
        if rails:
            k = n.math("MAXIMUM", k, row(x[1], n.math("SUBTRACT", x[2], H - 0.08)))
        return n.mix(k, c, rgb(0x050506)), n.math("ADD", r, n.math("MULTIPLY", k, 0.3)), (n.math("SUBTRACT", 1.0, k), 0.02)
    return paint


def tread(n, c, r):
    """Raised pips of a steel floor."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    a, b = (n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", v, 0.14)), 0.5)) for v in x[:2])
    k = n.math("SUBTRACT", 1.0, n.ramp(n.math("MAXIMUM", a, b), 0.26, 0.36))
    return n.mix(k, c, rgb(0x8D8F94)), r, (k, 0.015)


def slabs(n, c, r):
    """Dark, cracked slate."""
    v = n.new("VectorMath", {0: n.pos, 1: n.new("TexNoise", {"Vector": n.pos, "Scale": 2.2, "Detail": 3}).outputs[1]}, operation="ADD").outputs[0]
    k = n.ramp(n.cells(2.6, "DISTANCE_TO_EDGE", v), 0.03, 0.09)
    s = n.ramp(n.noise(5, 5, rough=0.7), 0.35, 0.7)
    tone = n.mix(s, c, rgb(0x7D8092))
    tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.7, 3), 0.52, 0.7), 0.5), tone, rgb(0x6B4A44))
    return n.mix(k, rgb(0x101116), tone), r, (n.math("ADD", k, n.math("MULTIPLY", s, 0.4)), 0.02)


def surfaces(p, *names, rails=False):
    M = coat(p, "steel", "black", "graphite", *names)

    def own(name, slot, *look, **more):
        material(f"{p}.{slot}", *look, **more)
        setattr(M, name, f"{p}.{slot}")
    own("sheet", "sheet.dark", 0x33353B, 0.55, 0.5, vary=(0x41444C, 1.6, 0.8), wear=(0x5E626B, 0.4), bevel=0.02, **SOOT)
    own("strap", "strap.dark", 0x4A4D54, 0.45, 0.7, custom=drilled(0.20, rails), wear=(0x767B84, 0.5), bevel=0.02)
    own("post", "post.plate", 0x8B8A86, 0.55, 0.4, vary=(0x77767A, 5, 0.6), grime=(0x2A2A2C, 0.5), wear=(0xC2C2C0, 0.4), bevel=0.03)
    own("lining", "lining.plate", 0x585A62, 0.55, 0.4, vary=(0x474952, 1.2, 0.8), grime=(0x1C1D21, 0.5), bevel=0.02)
    own("floor", "floor.plate", 0x4A4C51, 0.5, 0.6, custom=tread, bevel=0.01)
    return M, own


# ------------------------------------------------------------------ the crate


def shell(M):
    """Floor, back and side walls, with framed and cross-braced outsides."""
    m = Mesh("crate")
    x, y = W / 2, D / 2
    m.box((-x + 0.08, -y + 0.015, 0.015), (x - 0.08, y - 0.03, 0.12), M.post, 0.015)
    m.box((-x + 0.17, -y + 0.05, 0.10), (x - 0.17, y - 0.10, 0.15), M.floor, 0)
    m.box((-x + 0.12, y - 0.09, 0.10), (x - 0.12, y - 0.06, H - 0.02), M.sheet, 0)
    m.box((-x + 0.12, y - 0.16, 0.10), (x - 0.12, y - 0.09, H - 0.05), M.lining, 0)
    for s in (-1, 1):
        # A thin sheet in a deep frame; the front post is the thick light edge.
        def part(a, b, f0, f1, z0, z1, mat, bevel=0.02):
            lo, hi = sorted((s * a, s * b))
            m.box((lo, f0, z0), (hi, f1, z1), mat, bevel)
        part(x - 0.14, x - 0.10, -y + 0.05, y - 0.05, 0.10, H - 0.04, M.sheet, 0)
        part(x - 0.17, x - 0.135, -y + 0.05, y - 0.05, 0.10, H - 0.05, M.lining, 0)
        part(x - 0.26, x, -y, -y + 0.15, 0.0, H, M.post)
        part(x - 0.16, x, y - 0.18, y, 0.0, H, M.sheet)
        part(x - 0.19, x - 0.01, -y + 0.10, y - 0.10, H - 0.15, H - 0.01, M.strap)
        part(x - 0.15, x - 0.01, -y + 0.10, y - 0.10, 0.01, 0.20, M.sheet)
        # Cross brace: a round tube, broken at the crossing, over a drilled strap.
        for a, b in ((0.03, 0.44), (0.56, 0.97)):
            m.tube([(s * (x - 0.06), lerp(F1, F0, t), lerp(Z1, Z0, t)) for t in (a, b)], 0.05, M.black, sides=8)
        m.xf = Matrix.Translation((s * (x - 0.085), (F0 + F1) / 2, (Z0 + Z1) / 2)) @ Matrix.Rotation(math.atan2(RUN.z, RUN.y), 4, "X")
        n = RUN.length / 2 - 0.06
        m.box((-0.04, -n, -0.10), (0.04, n, 0.10), M.strap, 0.01)
        m.xf = Matrix()
    # Outside of the back wall, framed like the sides; its top edge is light.
    m.box((-x + 0.10, y - 0.17, H - 0.15), (x - 0.10, y - 0.01, H - 0.01), M.post, 0.02)
    m.box((-x + 0.10, y - 0.14, 0.01), (x - 0.10, y - 0.01, 0.20), M.sheet, 0.02)
    return m


BACK = D / 2 - 0.16  # inner face of the back wall


def door(m, M, mat):
    """Door in the back wall with three pale handles."""
    m.box((0.02, BACK - 0.03, 0.17), (1.10, BACK + 0.02, H - 0.17), mat, 0.012)
    m.box((-0.02, BACK - 0.008, 0.16), (0.02, BACK + 0.02, H - 0.16), M.black, 0)
    for x0, x1, z in ((0.69, 1.16, 1.76), (0.70, 1.16, 1.02), (0.70, 1.16, 0.45)):
        m.box((x0, BACK - 0.08, z - 0.03), (x1, BACK - 0.01, z + 0.03), M.white, 0.012)


# ------------------------------------------------------------------ interiors


def cargo(p):
    """Two roller tracks in the floor."""
    M, _ = surfaces(p, "chrome", "white")
    m = shell(M)
    door(m, M, M.lining)
    for cx in (-0.70, 0.49):
        m.box((cx - 0.27, -1.28, 0.13), (cx + 0.27, 0.80, 0.158), M.black, 0)
        for e in (-0.27, 0.27):
            m.box((cx + e - 0.015, -1.28, 0.13), (cx + e + 0.015, 0.80, 0.19), M.steel, 0)
        for k in range(13):
            m.lathe([(-0.24, 0.045), (0.24, 0.045)], M.chrome, axis="x", at=(cx, -1.20 + k * 0.16, 0.165), sides=6)
    return [m.object()], None


def pleats(m, mat, path, n=5, w=0.21, deep=0.036):
    """A quilted sheet along a side profile, (y, z), with n upright folds."""
    rows = []
    for k, p in enumerate(path):
        a, b = path[max(0, k - 1)], path[min(len(path) - 1, k + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        rows.append([m.v((lerp(-w, w, i / (2 * n)), p[0] - (i % 2) * deep * d.y, p[1] + (i % 2) * deep * d.x)) for i in range(2 * n + 1)])
    m.grid(rows, mat)


def seat(M):
    """One seat facing forward, its feet on the floor at the origin."""
    m = Mesh("seat_1")
    side = lambda points, a, b, mat, bevel: m.prism(points, a, b, mat, bevel=bevel)
    for s in (-1, 1):
        across = lambda a, b: sorted((s * a, s * b))
        # Black side frame on two splayed white feet.
        side([(-0.24, 0.17), (-0.27, 0.27), (0.26, 0.27), (0.22, 0.17)], *across(0.24, 0.29), M.black, 0)
        for y0, y1 in ((-0.20, -0.33), (0.18, 0.31)):
            side([(y0 - 0.035, 0.22), (y0 + 0.035, 0.22), (y1 + 0.045, 0.0), (y1 - 0.045, 0.0)], *across(0.235, 0.295), M.white, 0)
        # Red bolsters beside the seat and the back, in white shells.
        side([(-0.40, 0.33), (-0.36, 0.50), (-0.10, 0.54), (0.30, 0.52), (0.30, 0.29), (-0.34, 0.27)], *across(0.20, 0.33), M.leather, 0.035)
        side([(-0.35, 0.29), (-0.33, 0.44), (0.28, 0.46), (0.28, 0.29)], *across(0.325, 0.355), M.white, 0)
        side([(0.10, 0.50), (0.24, 1.12), (0.31, 1.17), (0.39, 1.12), (0.30, 0.44), (0.18, 0.42)], *across(0.19, 0.33), M.leather, 0.035)
        # Arm rest on a pale bracket.
        side([(-0.20, 0.70), (-0.20, 0.77), (0.20, 0.79), (0.20, 0.72)], *across(0.31, 0.41), M.leather, 0.015)
        side([(-0.02, 0.44), (0.06, 0.72), (0.12, 0.72), (0.07, 0.44)], *across(0.34, 0.375), M.white, 0)
    # Pleated cushions, tucked between the bolsters.
    pleats(m, M.cream, [(-0.33, 0.27), (-0.40, 0.34), (-0.36, 0.48), (-0.22, 0.52), (0.26, 0.50)])
    pleats(m, M.cream, [(0.17, 0.44), (0.27, 1.12), (0.31, 1.18)])
    side([(0.20, 0.44), (0.29, 1.14), (0.35, 1.14), (0.27, 0.42)], -0.195, 0.195, M.leather, 0)
    m.xf = Matrix.Translation((0, 0.31, 1.14)) @ Matrix.Rotation(math.radians(-10), 4, "X")
    m.box((-0.18, -0.07, 0.03), (0.18, 0.07, 0.31), M.leather, 0.045)
    m.box((-0.115, -0.09, 0.07), (0.115, -0.05, 0.24), M.cream, 0.018)
    m.xf = Matrix()
    return m.object()


def passenger(p):
    """Four seats, two by two, and a long bulging window in each side."""
    M, own = surfaces(p, "white", "leather", "cream", rails=True)
    own("pane", "pane.dark", 0x07240D, 0.12, 0.2, vary=(0x051708, 2, 0.6), bevel=0)
    m = shell(M)
    # Window: a rounded slot, seen as green glass outside and dark inside.
    mid, z, half, r = 0.62, 1.05, 0.48, 0.24
    slot = lambda g: [(mid + (r + g) * cos(a), z + (half if a < pi else -half) + (r + g) * sin(a)) for a in [pi * k / 6 for k in range(7)] + [pi + pi * k / 6 for k in range(7)]]
    for s in (-1, 1):
        for g, a, b, mat in ((0.05, 0.12, -0.02, M.black), (0.0, 0.05, -0.045, M.pane), (0.02, 0.19, 0.15, M.black)):
            m.prism(slot(g), *sorted((s * (W / 2 - a), s * (W / 2 - b))), mat, bevel=0)
        # Grab rail inside, beside the window.
        x = s * (W / 2 - 0.22)
        m.tube([(x + s * 0.06, 0.18, 1.62), (x, 0.18, 1.58), (x, 0.18, 0.62), (x + s * 0.06, 0.18, 0.58)], 0.02, M.steel, sides=5, caps=False)
    first = seat(M)
    # The seats share one map, so the first is baked away from the crate.
    first.location = 0, 0, 50
    return [m.object(), first], lambda: seats(first)


def seats(first):
    """The icon gives the spacing."""
    first.location = SPOTS[0]
    for k, at in enumerate(SPOTS[1:]):
        place(first, f"seat_{k + 2}", at)


SPOTS = [(x, y, 0.15) for y in (-0.72, 0.50) for x in (0.58, -0.58)]


def bio(p):
    """A cell: red padded walls, a slate floor, a barred vent, a lamp, and
    chains on the side walls."""
    M, own = surfaces(p, "white", "pale")
    own("pad", "pad.suit", 0xA0120E, 0.36, 0.0, custom=pebbled(0xE03A2C, 11, 0.045), grime=(0x2A0403, 0.6), grime_size=0.4, bevel=0.02)
    # The cell has its own thick, hammered edges and stone floor.
    own("post", "hammered.plate", 0x8F908F, 0.36, 0.7, custom=pebbled(0xD9DAD8, 7, 0.03), grime=(0x3A3A3C, 0.4), bevel=0.03)
    M.lining = M.pad
    own("floor", "slate.plate", 0x4C4E5C, 0.6, 0.1, custom=slabs, bevel=0)
    m = shell(M)
    door(m, M, M.pad)
    m.box((-W / 2 + 0.26, -D / 2 + 0.045, 0.12), (W / 2 - 0.26, -D / 2 + 0.075, 0.165), M.pad, 0)
    # Vent with bars.
    m.box((0.12, BACK - 0.036, 1.38), (0.74, BACK - 0.01, 1.62), M.black, 0)
    for k in range(10):
        x = 0.12 + 0.62 * k / 9
        m.box((x - 0.011, BACK - 0.05, 1.37), (x + 0.011, BACK - 0.02, 1.63), M.steel, 0)
    for s in (-1, 1):
        x = s * (W / 2 - 0.17)
        lo, hi = sorted((x, x - s * 0.04))
        m.box((lo, -0.35, 1.76), (hi, 0.35, 1.84), M.pale, 0.01)
        for y in (-0.92, 0.92):
            # A bracket and a chain of flat links, turned by turns.
            lo, hi = sorted((x + s * 0.01, x - s * 0.05))
            m.box((lo, y - 0.055, 1.18), (hi, y + 0.055, 1.38), M.steel, 0.012)
            for k in range(8):
                z = 1.14 - k * 0.125
                flat = k % 2
                ring = [(0.030 * cos(a), 0.078 * sin(a)) for a in (TAU * (i + 0.5) / 6 for i in range(6))]
                pts = [m_at(x - s * 0.045, y, z, u, v, flat) for u, v in ring]
                link(m, pts, 0.011, M.steel)
    return [m.object()], None


def m_at(x, y, z, u, v, flat):
    return Vector((x, y + u, z + v)) if flat else Vector((x + u, y, z + v))


def link(m, pts, r, mat):
    """A closed loop of three-sided bar."""
    c = sum(pts, Vector()) / len(pts)
    e = [(p - c).normalized() for p in pts]
    side = e[0].cross(e[1]).normalized()
    rows = [[m.v(p + d * r * cos(a) + side * r * sin(a)) for a in (0, TAU / 3, 2 * TAU / 3)] for p, d in zip(pts, e)]
    m.grid(rows + rows[:1], mat, wrap=True, flip=True)


def module(p, fill):
    def make():
        parts, after = fill(p)
        finish(parts)
        if after:
            after()
    return make


MODELS = {
    f"{p}-module": (module(f"{p}-module", fill), pod([2, 2], "general", item, inferred=["back and right outside walls", "underside", *more]))
    for p, fill, item, more in (
        ("cargo", cargo, "CARGO_MODULE", []),
        ("passenger", passenger, "PASSENGER_MODULE", []),
        ("bio-transport", bio, "BIO-TRANSPORT_MODULE", ["lamp and chains on the left wall"]))
}

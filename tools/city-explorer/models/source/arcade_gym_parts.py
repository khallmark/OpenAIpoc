"""Shared shapes and surfaces for the gym, range, casino and arcade props.

Sizes are measured on the map sprites, whose floors are 20 steps high; H turns
those steps into model units. The front of every prop faces -Y."""

from kit import *

H = 1.633  # one step of map height


def surface(model):
    """Shorthand: mat(key, slot, colour, ...) names a material of this model."""
    def mat(key, slot, color, rough=0.5, metal=0.0, **more):
        name = f"{model}.{key}.{slot}"
        material(name, color, rough, metal, **more)
        return name
    return mat


def grain(dark, along=(2.4, 0.16, 2.4), amount=0.55):
    """Clean wood: long soft streaks, no stains. The small number is the way the grain runs."""
    def paint(n, c, r):
        broad = n.noise(1.0, 3, n.scaled(along), 0.5, 0.35)
        fine = n.noise(1.0, 3, n.scaled(tuple(3.1 * a for a in along)), 0.55)
        k = n.math("ADD", n.math("MULTIPLY", n.ramp(broad, 0.36, 0.66), 0.75), n.math("MULTIPLY", n.ramp(fine, 0.42, 0.68), 0.35))
        return n.mix(n.math("MULTIPLY", k, amount, clamp=True), c, rgb(dark)), n.math("ADD", r, n.math("MULTIPLY", fine, 0.12)), (fine, 0.02)
    return paint


def twist(dark, pitch=1.3):
    """Laid rope: slanted strands."""
    def paint(n, c, r):
        p = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
        s = n.math("SINE", n.math("MULTIPLY", n.math("ADD", p["Z"], n.math("MULTIPLY", n.math("ADD", p["X"], p["Y"]), 1.2)), TAU / pitch))
        k = n.ramp(s, -0.95, 0.1)
        return n.mix(k, rgb(dark), c), r, (k, 0.06)
    return paint


def slab(m, lo, hi, mat):
    """Box of 12 triangles; the baked bevel rounds its edges."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    m.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, axis="z", bevel=0)


def loft(m, rings, mat, caps=(True, True), smooth=False):
    """Skin over rings that rise and run anticlockwise seen from above. mat may be a function of the band."""
    pick = mat if callable(mat) else lambda b: mat
    for b, (lo, hi) in enumerate(zip(rings, rings[1:])):
        # A flat shaded band keeps its own corners.
        m.grid([[m.v(p) for p in lo], [m.v(p) for p in hi]], pick(b), wrap=True, smooth=smooth)
    if caps[0]:
        m.cap([m.v(p) for p in rings[0]], pick(0), flip=True)
    if caps[1]:
        m.cap([m.v(p) for p in rings[-1]], pick(len(rings) - 2))


def smooth_loft(m, rings, mat, caps=(True, True)):
    rows = [[m.v(p) for p in r] for r in rings]
    m.grid(rows, mat, wrap=True)
    if caps[0]:
        m.cap(rows[0], mat, flip=True)
    if caps[1]:
        m.cap(rows[-1], mat)


def rect(a, b, z, x=0, y=0):
    return [(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z)]


class moved:
    """Draw inside another frame: with moved(m, matrix): ..."""

    def __init__(self, m, xf):
        self.m, self.xf = m, xf

    def __enter__(self):
        self.old, self.m.xf = self.m.xf, self.m.xf @ self.xf

    def __exit__(self, *_):
        self.m.xf = self.old


def turn(deg, axis="Z", at=(0, 0, 0)):
    return Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, axis)


def slope(a, b):
    """Frame on the strip between two (y, z) points of a side profile, b above a, seen from
    the front: local x runs right (+X), y up the strip and z off it. Returns it and half its height."""
    a, b = Vector((0, *a)), Vector((0, *b))
    x, y = Vector((1, 0, 0)), (b - a).normalized()
    z = x.cross(y)
    xf = Matrix((x, y, z)).transposed().to_4x4()
    return Matrix.Translation((a + b) / 2) @ xf, (b - a).length / 2


def quad(m, x0, y0, x1, y1, mat, lift=0.05):
    m.f([m.v(p) for p in ((x0, y0, lift), (x1, y0, lift), (x1, y1, lift), (x0, y1, lift))], mat, False)


def disc(m, at, r, mat, sides=16, lift=0.05, stretch=1.0):
    m.f([m.v((at[0] + r * cos(i * TAU / sides), at[1] + r * stretch * sin(i * TAU / sides), lift)) for i in range(sides)], mat, False)


def picture(m, w, h, rows, inks, lift=0.06, warp=lambda x, y: (x, y)):
    """Coloured cells, joined along each row. A letter without an ink stays empty."""
    dy, dx = 2 * h / len(rows), 2 * w / len(rows[0])
    for i, row in enumerate(rows):
        j = 0
        while j < len(row):
            k = j
            while k < len(row) and row[k] == row[j]:
                k += 1
            if row[j] in inks:
                x0, x1, y1 = j * dx - w, k * dx - w, h - i * dy
                m.f([m.v((*warp(x, y), lift)) for x, y in ((x0, y1 - dy), (x1, y1 - dy), (x1, y1), (x0, y1))], inks[row[j]], False)
            j = k


def rim(m, w, h, t, d, mat):
    """Raised rectangular frame round a panel, drawn in the panel's plane."""
    lines = [rect(w - i, h - i, z) for i, z in ((0, 0), (0.12, d), (t, d), (t + 0.08, 0))]
    loops = [[m.v(p) for p in l] for l in lines]
    for a, b in zip(loops, loops[1:]):
        ids = [[m.v(m.xf.inverted() @ m.verts[i]) for i in l] for l in (a, b)]
        m.grid(ids, mat, wrap=True, smooth=False)


def knob(m, at, r, h, mat, sides=8):
    """Domed button that stands on the drawing plane."""
    z = at[2] if len(at) > 2 else 0
    m.lathe([(z, r), (z + h * 0.6, r * 0.95), (z + h, r * 0.5)], mat, axis="z", at=(at[0], at[1], 0), sides=sides)


def finish(m, size=512, occlusion=3.0):
    bake([m.object()], size, occlusion=occlusion)


def entry(build, covers, *inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}

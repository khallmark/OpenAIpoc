"""Colours, materials and small modules shared by every hand-held item.

Change a colour or a finish here and rebuild: all items that use it follow.
Look(id).chrome creates the material on first use and returns its name."""

from contextlib import contextmanager

from kit import *

# ---------------------------------------------------------------- patterns


def split(n):
    return n.new("SeparateXYZ", {0: n.pos}).outputs


def knurled(n, c, r):
    """Diamond wire mesh round an upright handle."""
    x, y, z = split(n)[:3]
    a = n.math("MULTIPLY", n.math("ARCTAN2", x, y), 14 / TAU)
    k = n.math("MULTIPLY", z, 6.5)
    ridge = lambda v: n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
    d = n.math("MINIMUM", ridge(n.math("ADD", a, k)), ridge(n.math("SUBTRACT", a, k)))
    wire = n.math("SUBTRACT", 1.0, n.ramp(d, 0.03, 0.13))
    return n.mix(wire, c, rgb(0x8E8C86)), n.math("SUBTRACT", r, n.math("MULTIPLY", wire, 0.3)), (wire, 0.02)


def studded(n, c, r):
    """Rubber with rows of square studs."""
    f = n.new("TexVoronoi", {"Vector": n.pos, "Scale": 4.2, "Randomness": 0.12}, distance="CHEBYCHEV").outputs["Distance"]
    s = n.math("SUBTRACT", 1.0, n.ramp(f, 0.2, 0.3))
    return n.mix(s, c, rgb(0x0B0B0C)), n.math("SUBTRACT", r, n.math("MULTIPLY", s, 0.15)), (s, 0.035)


def hammered(n, c, r):
    d = n.cells(15.0)
    return n.mix(n.ramp(d, 0.1, 0.7), c, n.mix(1.0, c, (0.55, 0.6, 0.58), "MULTIPLY")), r, (n.math("MULTIPLY", d, -1.0), 0.016)


def pebbled(n, c, r):
    h = n.noise(26, 2)
    return n.mix(n.ramp(h, 0.45, 0.75), c, rgb(0x34363A)), r, (h, 0.02)


def carved(scale, crack):
    """Bone or stone plates parted by narrow cracks."""
    def make(n, c, r):
        warp = n.new("VectorMath", {0: n.pos, 1: n.new("TexNoise", {"Vector": n.pos, "Scale": scale * 1.3, "Detail": 2}).outputs[1]}, operation="ADD").outputs[0]
        d = n.cells(scale, "DISTANCE_TO_EDGE", warp)
        gap = n.math("SUBTRACT", 1.0, n.ramp(d, 0.0, 0.06))
        h = n.math("ADD", n.math("MULTIPLY", gap, -1.0), n.math("MULTIPLY", n.noise(scale * 4, 4), 0.35))
        return n.mix(n.math("MULTIPLY", gap, 0.65), c, rgb(crack)), r, (h, 0.035)
    return make


def fleshy(scale, dark, depth=0.05):
    """Wrinkled hide: bright folds and dark, wet creases."""
    def make(n, c, r):
        h = n.noise(scale, 6, rough=0.62, distort=0.9)
        t = n.ramp(h, 0.38, 0.62)
        return n.mix(t, rgb(dark), c), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 0.5, t), 0.3)), (h, depth)
    return make


def grained(dark, scale=1.6):
    """Red hide of the alien devices: long dark strokes."""
    def make(n, c, r):
        s = n.noise(scale, 5, n.scaled((1.0, 1.0, 3.4)), 0.6, 1.4)
        t = n.ramp(s, 0.32, 0.47)
        return n.mix(t, rgb(dark), c), r, (s, 0.035)
    return make


def corrugated(axis, pitch, light, dark):
    """Ribbed golden acrylic: bright and dark bars along one axis."""
    def make(n, c, r):
        w = n.math("FRACT", n.math("MULTIPLY", split(n)[axis], pitch))
        d = n.math("ABSOLUTE", n.math("SUBTRACT", w, 0.5))
        c = n.mix(n.ramp(d, 0.30, 0.48), c, rgb(light))
        return n.mix(n.math("SUBTRACT", 1.0, n.ramp(d, 0.02, 0.16)), c, rgb(dark)), r, (d, 0.03)
    return make


def waffled(n, c, r):
    """Square pits of the Vortex Mine and the Psiclone."""
    x, y, z = split(n)[:3]
    a = n.math("MULTIPLY", n.math("ARCTAN2", x, y), 26 / TAU)
    b = n.math("MULTIPLY", n.math("ARCTAN2", z, n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))), 26 / TAU)
    ridge = lambda v: n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
    e = n.math("MAXIMUM", ridge(n.math("ADD", a, b)), ridge(n.math("SUBTRACT", a, b)))
    t = n.ramp(e, 0.32, 0.46)
    return n.mix(t, rgb(0x070606), c), r, (t, 0.05)


# --------------------------------------------------------------- palette

DIRT = 0x1E1D20
# name: (slot, colour, roughness, metal, options of kit.material)
PALETTE = {
    # Metals
    "chrome": ("trim", 0xC6CAD6, 0.24, 1.0, dict(vary=(0x969CB0, 2.2, 0.5), grime=(DIRT, 0.6), wear=(0xF6F8FC, 0.5), scratch=0.3)),
    "steel": ("plate", 0x9094A2, 0.33, 1.0, dict(vary=(0x74788A, 1.6, 0.6), grime=(DIRT, 0.7), wear=(0xD8DCE6, 0.7), scratch=0.4)),
    "iron": ("plate", 0x5A5B60, 0.40, 0.9, dict(vary=(0x45464C, 2.0, 0.6), grime=(0x121214, 0.7), wear=(0xA6A8AE, 0.6), scratch=0.3)),
    "gunmetal": ("dark", 0x1D1E24, 0.36, 0.6, dict(vary=(0x292B33, 1.8, 0.7), wear=(0x71757D, 0.7), scratch=0.2)),
    "black": ("dark", 0x0E0E11, 0.30, 0.2, dict(vary=(0x1A1B20, 2.5, 0.6), wear=(0x5C5E66, 0.4))),
    "void": ("dark", 0x060607, 0.92, 0.0, dict(bevel=0)),
    "brass": ("trim", 0xC9B04C, 0.27, 1.0, dict(vary=(0xA88A32, 2.4, 0.5), grime=(0x2A200C, 0.7), wear=(0xF2E6A0, 0.5), scratch=0.25)),
    "copper": ("trim", 0xA8501E, 0.34, 1.0, dict(vary=(0x7E3812, 2.4, 0.5), grime=(0x1C0C06, 0.7), wear=(0xE08C58, 0.5))),
    # Paints
    "red": ("paint", 0xB4080A, 0.24, 0.1, dict(vary=(0x8C0406, 2.0, 0.5), grime=(0x220404, 0.6))),
    "green": ("paint", 0x3A7A08, 0.34, 0.1, dict(vary=(0x2A5E06, 1.6, 0.8), grime=(0x0E1A04, 0.6), wear=(0x7FA850, 0.35))),
    "bottle": ("paint", 0x1D3A0E, 0.28, 0.25, dict(vary=(0x14290A, 1.8, 0.7), grime=(0x070C04, 0.6), wear=(0x6E8A58, 0.45))),
    "jade": ("paint", 0x276A4E, 0.36, 0.15, dict(custom=hammered, grime=(0x08180F, 0.6), wear=(0x6CAE90, 0.3))),
    "yellow": ("paint", 0xD8D434, 0.36, 0.0, dict(vary=(0xB4AE22, 1.7, 0.7), grime=(0x4A4408, 0.5))),
    "olive": ("paint", 0x92982A, 0.36, 0.05, dict(vary=(0x74791C, 1.3, 0.8), grime=(0x24260A, 0.6), wear=(0xC4C878, 0.3))),
    "orange": ("paint", 0xE08410, 0.28, 0.05, dict(vary=(0xC46A08, 1.6, 0.7), grime=(0x3C1C04, 0.6), wear=(0xF6BC6A, 0.35))),
    "rust": ("paint", 0x98500A, 0.30, 0.45, dict(vary=(0x683206, 1.6, 0.7), grime=(0x1E0E04, 0.7), wear=(0xE8A850, 0.5))),
    "bronze": ("paint", 0x6A560E, 0.30, 0.75, dict(vary=(0x443608, 1.5, 0.8), grime=(0x100C02, 0.8), wear=(0xB8A050, 0.6))),
    "putty": ("paint", 0x9A978B, 0.52, 0.0, dict(vary=(0x85827A, 1.4, 0.7), grime=(0x3A3830, 0.6), wear=(0xD6D2C4, 0.5))),
    "ivory": ("trim", 0xD6CE9C, 0.38, 0.2, dict(vary=(0xBCB27E, 2.0, 0.5), grime=(0x3A341C, 0.5))),
    # Rubber
    "knurl": ("grip", 0x23221F, 0.62, 0.1, dict(custom=knurled)),
    "rubber": ("grip", 0x222224, 0.60, 0.0, dict(custom=studded)),
    "leather": ("grip", 0x101113, 0.62, 0.0, dict(custom=pebbled)),
    # Alien materials
    "bone": ("claw", 0xB4B2A0, 0.50, 0.0, dict(custom=carved(1.7, 0x6E6C5A), grime=(0x2C2C22, 0.6), wear=(0xE2E0CE, 0.4))),
    "hide": ("hide", 0x7E0E10, 0.34, 0.0, dict(custom=grained(0x220304), grime=(0x120202, 0.7))),
}
SMALL = dict(bevel=0.022, grime_size=0.22)


class Look:
    """Materials of one model, created when first named."""

    def __init__(self, model):
        self._model = model

    def __getattr__(self, name):
        slot, color, rough, metal, more = PALETTE[name]
        return self.new(f"{name}.{slot}", color, rough, metal, **more)

    def new(self, name, color, rough=0.4, metal=0.0, **more):
        """A finish only one model needs."""
        full = f"{self._model}.{name}"
        if full not in PAINT:
            material(full, color, rough, metal, **{**SMALL, **more})
        return full

    def glow(self, name, color, power):
        return self.new(f"{name}.glow", color, glow=power, bevel=0)

    def glass(self, name, color, alpha, rough=0.12, **more):
        return self.new(f"{name}.glass", color, rough, alpha=alpha, **{"bevel": 0, **more})


# ---------------------------------------------------------------- modules


@contextmanager
def moved(m, *steps):
    """Draw inside a local frame: a point, or (degrees, axis)."""
    base = m.xf.copy()
    for s in steps:
        m.xf = m.xf @ (Matrix.Translation(s) if len(s) == 3 else Matrix.Rotation(math.radians(s[0]), 4, s[1]))
    yield m
    m.xf = base


def begin(name, unit, origin=(0, 0, 0)):
    """A mesh drawn in plate pixels; origin is the grip in those pixels."""
    m = Mesh(name)
    m.xf = Matrix.Scale(unit, 4) @ Matrix.Translation([-c for c in origin])
    return m


def hoop(m, mat, radius, wire, at=0.0, axis="z", sides=24, seg=6, squash=(1, 1), power=1):
    """A closed ring about an axis."""
    loop = [(at - wire * sin(t), radius - wire * cos(t)) for t in [i * TAU / seg for i in range(seg + 1)]]
    m.lathe(loop, mat, axis=axis, sides=sides, caps=False, flow=1, squash=squash, power=power)


def strap(m, mat, path, side, width, thick):
    """Sweep a flat bar along a path. side is across the bar; width and thick
    may be functions of t in 0..1."""
    pts, s = [Vector(p) for p in path], Vector(side).normalized()
    last, rows = len(pts) - 1, []
    fn = lambda f: f if callable(f) else lambda t: f
    width, thick = fn(width), fn(thick)
    for k, p in enumerate(pts):
        d = (pts[min(last, k + 1)] - pts[max(0, k - 1)]).normalized()
        up = d.cross(s).normalized()
        w, h = s * width(k / last) / 2, up * thick(k / last) / 2
        rows.append((p + w + h, p - w + h, p - w - h, p + w - h))
    for i in range(4):
        m.grid([[m.v(r[i]), m.v(r[(i + 1) % 4])] for r in rows], mat)
    m.f([m.v(p) for p in rows[0][::-1]], mat, False)
    m.f([m.v(p) for p in rows[-1]], mat, False)


def loft(m, mat, rings, smooth=True, caps=(True, True)):
    """Skin a list of rings of points; each runs anticlockwise seen from its far end."""
    rows = [[m.v(p) for p in r] for r in rings]
    m.grid(rows, mat, wrap=True, smooth=smooth)
    if caps[0]:
        m.cap(rows[0], mat, flip=True)
    if caps[1]:
        m.cap(rows[-1], mat)
    return rows


def pistol_grip(m, mat, keys, sides=12, groove=0.16):
    """Moulded grip from (height, front, back, half width) rows, top first;
    front is towards -Y. The finger grooves slope down ahead."""
    rings, top, low = [], keys[0][0], keys[-1][0]
    for z, front, back, wide in keys:
        mid, deep = (front + back) / 2, (back - front) / 2
        t = (top - z) / (top - low)
        lean = groove * smoothstep(0.1, 0.3, t) * (1 - smoothstep(0.78, 0.97, t))
        rings.append([(wide * sin(a), mid + deep * cos(a), z + lean * deep * cos(a)) for a in [i * TAU / sides for i in range(sides)]])
    return loft(m, mat, rings)


def done(parts, grip=(0, 0, 0), aim=(0, -1, 0)):
    """Bake the parts into one atlas and add the grip."""
    parts = parts if isinstance(parts, list) else [parts]
    bake(parts, SPEC["budgets"]["item"]["texture"], occlusion=0.5)
    socket("grip", grip, parts[0], aim=aim)


def entry(build, key, *inferred, **more):
    return build, {"kind": "item", "space": "ground", "status": "pilot", "covers": [f"AEQUIPMENTTYPE_{key}"],
                   **({"inferred": list(inferred)} if inferred else {}), **more}

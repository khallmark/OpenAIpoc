"""Surfaces and fittings shared by the consoles, cabinets, tanks and plant
machines that stand on the Ground maps.

A prop stands on z = 0 with its front to -Y, and the origin is the middle of its
floor space. Edit SURFACES to restyle the whole family, then rebuild it."""

from types import SimpleNamespace

from kit import *

LEVEL = 32.66  # height of one map level
ATLAS = 512


def shade(color, k):
    """A hex color made darker (k < 1) or paler (k > 1)."""
    part = [(color >> s) & 255 for s in (16, 8, 0)]
    part = [c * k if k <= 1 else 255 - (255 - c) / k for c in part]
    return sum(round(min(255, c)) << s for c, s in zip(part, (16, 8, 0)))


# kind: (material slot, roughness, metal)
SURFACES = {
    "enamel": ("paint", 0.36, 0.1), "steel": ("plate", 0.38, 0.9), "chrome": ("trim", 0.18, 1.0),
    "black": ("dark", 0.85, 0.0), "rubber": ("grip", 0.75, 0.0), "lens": ("visor", 0.12, 0.2),
    "plastic": ("claw", 0.42, 0.0), "cloth": ("suit", 0.85, 0.0),
}


def surfaces(p, **wanted):
    """name=(kind, hex) makes `<p>.<name>.<slot>`; name=("light", hex, strength) glows."""
    made = SimpleNamespace()
    for name, (kind, hue, *more) in wanted.items():
        if kind == "light":
            full = f"{p}.{name}.glow"
            material(full, hue)
            PAINT[full]["glow"] = more[0]
        else:
            slot, rough, metal = SURFACES[kind]
            full = f"{p}.{name}.{slot}"
            extra = {}
            if kind in ("enamel", "steel", "black"):
                extra = dict(wear=(shade(hue, 1.4), 0.25), grime=(shade(hue, 0.5), 0.35), grime_size=0.9, bevel=0.14)
            elif kind == "chrome":
                extra = dict(grime=(shade(hue, 0.5), 0.3), grime_size=0.7, bevel=0.06)
            elif kind != "lens":
                extra = dict(grime=(shade(hue, 0.5), 0.3), grime_size=0.7, bevel=0.12)
            material(full, hue, rough, metal, **extra)
        setattr(made, name, full)
    return made


# Local axes on one upright side: x to the right as seen from outside, y up, z out.
FACES = {"front": 0, "left": 90, "back": 180, "right": -90}


class on:
    """`with on(m, "front", 5):` draws on the side that lies 5 units from the middle."""

    def __init__(self, m, side, away, at=0.0, tilt=0.0, up=0.0):
        self.m = m
        turn = Matrix.Rotation(math.radians(FACES[side]), 4, "Z")
        stand = Matrix((((1, 0, 0, at)), (0, 0, -1, -away), (0, 1, 0, up), (0, 0, 0, 1)))
        self.xf = turn @ stand @ Matrix.Rotation(math.radians(-tilt), 4, "X")

    def __enter__(self):
        self.old = self.m.xf
        self.m.xf = self.old @ self.xf
        return self.m

    def __exit__(self, *_):
        self.m.xf = self.old


def block(m, lo, hi, mat, under=False):
    """A plain box without the side it stands on. The baked normals round its
    edges, so only a shape that draws the outline needs the bevels of m.box."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    low, top = ([m.v(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))] for z in (z0, z1))
    m.grid([low, top], mat, wrap=True, smooth=False)
    m.f(top, mat, smooth=False)
    if under:
        m.f(low[::-1], mat, smooth=False)


def plate(m, x0, y0, x1, y1, h, mat, sink=0.08):
    """A panel that stands off the current side and sinks in a little."""
    block(m, (x0, y0, -sink), (x1, y1, h), mat)


def patch(m, x0, y0, x1, y1, h, mat):
    """A flat label or light, two triangles, h above the current side."""
    m.f([m.v(p) for p in ((x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h))], mat, smooth=False)


def buttons(m, x0, y0, x1, y1, rows, mats, h=0.1, fill=0.6):
    """Rows of small lights, the top row first. A space leaves a gap."""
    dy, dx, gap = (y1 - y0) / len(rows), (x1 - x0) / len(rows[0]), (1 - fill) / 2
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c != " ":
                patch(m, x0 + (j + gap) * dx, y1 - (i + 1 - gap) * dy, x0 + (j + 1 - gap) * dx, y1 - (i + gap) * dy, h, mats[c])


def dial(m, x, y, r, rim, face, h=0.5, sides=10, squash=(1, 1)):
    """A round gauge with a raised rim and a sunken face."""
    m.lathe([(-0.05, r), (h, r * 0.96), (h, r * 0.76), (h * 0.45, r * 0.72)], rim, axis="z", at=(x, y, 0), sides=sides, caps=False, squash=squash, flow=1)
    m.lathe([(h * 0.45, r * 0.73), (h * 0.5, 0)], face, axis="z", at=(x, y, 0), sides=sides, caps=False, squash=squash, flow=1)


def done(*meshes, occlusion=5, size=ATLAS):
    bake([m.object() for m in meshes], size, occlusion=occlusion, margin=4)


def prop(covers, inferred, **more):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": inferred, **more}

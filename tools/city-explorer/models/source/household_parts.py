"""Finishes and shapes shared by kitchen, bath and cleaning props.

Units are natural: 24 to a tile and 32.66 to a level. Props stand on z = 0 and
face -Y; those that hang on a wall have their back on y = 0."""

from item_parts import Look, moved, split
from kit import *

USES = ["household_parts.py", "item_parts.py"]


class Home(Look):
    """Clean household finishes: colour varies a little and joints darken."""

    def new(self, name, color, rough=0.35, metal=0.0, **more):
        dim = sum(int(((color >> s) & 255) * 0.45) << s for s in (16, 8, 0))
        base = dict(bevel=0.14, grime_size=0.9, grime=(dim, 0.45))
        return super().new(name, color, rough, metal, **{**base, **more})

    @property
    def chrome(self):
        return self.new("chrome.trim", 0xC8CCD2, 0.2, 0.85, bevel=0.06)

    @property
    def brass(self):
        return self.new("brass.trim", 0xCF9A48, 0.28, 0.7, bevel=0.06)


def outline(w, d, radii, z, steps=3, at=(0, 0)):
    """A rounded rectangle, anticlockwise from above. w and d are half sizes;
    radii and steps are one number or four, from (+x, +y) round to (+x, -y)."""
    radii = (radii,) * 4 if isinstance(radii, (int, float)) else radii
    steps = (steps,) * 4 if isinstance(steps, int) else steps
    points = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        r = max(0.05, min(radii[q], w, d))
        for i in range(steps[q] + 1):
            a = (q + i / steps[q]) * pi / 2
            points.append((at[0] + sx * (w - r) + r * cos(a), at[1] + sy * (d - r) + r * sin(a), z))
    return points


def skin(m, rows, close=True):
    """Join [(outline, material), ...] in the order of travel: up the outside,
    then down the inside. A repeated outline makes a hard edge."""
    ids = [([m.v(p) for p in ring], mat) for ring, mat in rows]
    for (a, _), (b, mat) in zip(ids, ids[1:]):
        if m.verts[a[0]] != m.verts[b[0]] or m.verts[a[3]] != m.verts[b[3]]:
            m.grid([a, b], mat, wrap=True)
    if close:
        m.cap(ids[-1][0], ids[-1][1])


def case(m, mat, w, d, z0, z1, r=1.0, roll=1.0, steps=2):
    """An upright cabinet with rounded corners whose top edge rolls over."""
    rows = [(outline(w, d, r, z0, steps), mat), (outline(w, d, r, z1 - roll, steps), mat)]
    rows += [(outline(w - roll * (1 - cos(a)), d - roll * (1 - cos(a)), r, z1 - roll * (1 - sin(a)), steps), mat) for a in (pi / 4, pi / 2)]
    skin(m, rows)


def door(m, mat, x0, x1, z0, z1, y, thick, cut=0.45):
    """A slab proud of the front at y, with a broad chamfer and an open back."""
    ring = lambda i, out: [m.v((x, y - out, z)) for x, z in ((x0 + i, z0 + i), (x1 - i, z0 + i), (x1 - i, z1 - i), (x0 + i, z1 - i))]
    for a, b in (((0, 0), (0, thick - cut)), ((0, thick - cut), (cut, thick))):
        m.grid([ring(*a), ring(*b)], mat, wrap=True, smooth=False)
    m.f(ring(cut, thick), mat, False)


def pane(m, mat, x0, x1, z0, z1, y, back=False):
    """One flat rectangle that faces the front, or the back."""
    ids = [m.v((x, y, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    m.f(ids[::-1] if back else ids, mat, False)


def handle(m, mat, a, b, y, out=1.5, r=0.42, sides=4):
    """A bar bent out of the front at y; a and b are its ends as (x, z)."""
    at = lambda t, o: (lerp(a[0], b[0], t), y - o, lerp(a[1], b[1], t))
    m.tube([at(0, -0.1), at(0.1, out), at(0.9, out), at(1, -0.1)], r, mat, sides=sides, caps=False)


def pillar_tap(m, mat, at, turn=0, size=1.0):
    """A bath tap: a bell foot, a cross head and a spout along +x."""
    with moved(m, at, (turn, "Z")):
        s = size
        m.lathe([(0, 1.15 * s), (0.9 * s, 0.62 * s), (4.3 * s, 0.45 * s)], mat, axis="z", sides=5, caps=False)
        for a, b, z in ((1.5, 0.4, 4.0), (0.4, 1.5, 4.15)):
            m.box((-a * s, -b * s, z * s), (a * s, b * s, (z + 0.8) * s), mat, 0)
        m.tube([(0.2 * s, 0, 2.1 * s), (2.3 * s, 0, 2.7 * s), (3.2 * s, 0, 1.4 * s)], 0.5 * s, mat, sides=4)


# ---------------------------------------------------------------- patterns


def between(n, value, lo, hi, soft=0.05):
    """1 where value lies between lo and hi."""
    return n.math("MULTIPLY", n.ramp(value, lo - soft, lo + soft), n.math("SUBTRACT", 1.0, n.ramp(value, hi - soft, hi + soft)))


def bars(axis, pitch, start, share, dark, depth=0.25, lo=None, hi=None, across=2):
    """Slots pressed into a flat panel, repeated along one axis."""
    def make(n, c, r):
        p = split(n)
        t = n.math("FRACT", n.math("DIVIDE", n.math("SUBTRACT", p[axis], start), pitch))
        k = between(n, t, (1 - share) / 2, (1 + share) / 2, 0.04)
        if lo is not None:
            k = n.math("MULTIPLY", k, between(n, p[across], lo, hi, 0.06))
        return n.mix(k, c, rgb(dark)), n.math("ADD", r, n.math("MULTIPLY", k, 0.3)), (n.math("MULTIPLY", k, -1.0), depth)
    return make


def burners(cx, cy, radius, hot, depth=0.12, inks=None):
    """Four hot plates on a hob, at (+-cx, +-cy). Without inks they are coils of
    `hot`; inks is a list of (inner radius, outer radius) rings instead."""
    def make(n, c, r):
        x, y, _ = split(n)[:3]
        a, b = (n.math("SUBTRACT", n.math("ABSOLUTE", v), at) for v, at in ((x, cx), (y, cy)))
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
        top = n.math("GREATER_THAN", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2], 0.9)
        if inks:
            k = None
            for lo, hi in inks:
                one = between(n, d, lo, hi, 0.04)
                k = one if k is None else n.math("MAXIMUM", k, one)
            k = n.math("MULTIPLY", k, top)
            return n.mix(k, c, rgb(hot)), r, (k, depth)
        disc = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(d, radius - 0.05, radius + 0.05)), top)
        t = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", d, 0.62)), 0.5))
        coil = n.mix(n.ramp(t, 0.24, 0.42), rgb(hot), n.mix(0.45, rgb(hot), (0, 0, 0)))
        return n.mix(disc, c, coil), n.math("ADD", r, n.math("MULTIPLY", disc, 0.25)), (n.math("MULTIPLY", disc, n.math("SUBTRACT", 1.3, t)), depth)
    return make


def finish(parts, size=512):
    parts = parts if isinstance(parts, list) else [parts]
    bake(parts, size, occlusion=5)


def prop(build, tags, *inferred):
    """tags name the sprites a model serves, such as 14F53: tileset 14, feature 53."""
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags.split(),
                   **({"inferred": list(inferred)} if inferred else {})}

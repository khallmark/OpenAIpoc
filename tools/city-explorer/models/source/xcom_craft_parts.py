"""Shared shapes for the X-COM craft. Scripts pass (x, forward, up) and this
file turns forward into Blender's -Y."""

from kit import *


def ring(rx, rz, power=2.0, n=32, foot=None):
    """Superellipse outline [(x, z), ...]; power 2 is round, 4 nearly square.
    foot flattens everything below that height."""
    out = []
    for i in range(n):
        c, s = cos((i + 0.5) * TAU / n), sin((i + 0.5) * TAU / n)
        x = rx * math.copysign(abs(c) ** (2 / power), c)
        z = rz * math.copysign(abs(s) ** (2 / power), s)
        out.append((x, z if foot is None else max(z, foot)))
    return out


def loft(m, rings, mat, ends=(True, True), smooth=True):
    """Skin a list of closed outlines and turn the faces outwards."""
    pts = [[Vector((x, -f, z)) for x, f, z in r] for r in rings]
    n, mid = len(pts[0]), [sum(r, Vector()) / len(r) for r in pts]
    volume = 0
    for a, b, c, d in zip(pts, pts[1:], mid, mid[1:]):
        for i in range(n):
            j = (i + 1) % n
            for p, q, r in ((a[i], a[j], b[j]), (a[i], b[j], b[i]), (c, a[j], a[i]), (d, b[i], b[j])):
                volume += (p - mid[0]).dot((q - mid[0]).cross(r - mid[0]))
    flip = volume < 0
    ids = [[m.v(p) for p in r] for r in pts]
    m.grid(ids, mat, wrap=True, smooth=smooth, flip=flip)
    if ends[0]:
        m.cap(ids[0], mat, flip=not flip)
    if ends[1]:
        m.cap(ids[-1], mat, flip=flip)
    return ids


def body(m, keys, mat, steps, power=2.0, n=32, foot=None, x=0.0, ends=(True, True)):
    """Loft along the craft from [(forward, half width, half height, centre z)]."""
    lo, hi = keys[0][0], keys[-1][0]
    rings = []
    for k in range(steps + 1):
        f = lerp(lo, hi, k / steps)
        rx, rz, z = curve(keys, f)
        rings.append([(x + u, f, z + w) for u, w in ring(max(rx, 0.01), max(rz, 0.01), power, n, foot and foot * rz)])
    return loft(m, rings, mat, ends)


def turned(m, profile, mat, at=(0, 0, 0), sides=20, caps=True, flow=None):
    """Lathe about the direction of travel from [(forward, radius)]."""
    m.lathe([(-f, r) for f, r in profile], mat, at=(at[0], -at[1], at[2]), sides=sides, caps=caps, flow=flow)


def lamp(m, p, x, f, z, r, depth=0.6, sides=18):
    """Chrome bezel with a domed, ribbed lens. f is the front of the bezel."""
    turned(m, [(f - depth, r * 0.92), (f - 0.12, r * 1.08), (f, r * 1.04), (f + 0.02, r * 0.90), (f - 0.10, r * 0.84)], f"{p}.trim", (x, 0, z), sides, caps=False, flow=-1)
    turned(m, [(f - 0.10, r * 0.86), (f - 0.02, r * 0.7), (f + 0.05, r * 0.4), (f + 0.07, 0)], f"{p}.lens.trim", (x, 0, z), sides, caps=False, flow=-1)


def mounts(ob, slots, exhaust):
    """Weapon and engine points as {index: (x, forward, up)}, then the exhaust."""
    for i, (x, f, z) in slots.items():
        socket(f"slot_{i:02d}", (x, -f, z), ob, aim=(0, -1, 0))
    socket("exhaust", (exhaust[0], -exhaust[1], exhaust[2]), ob, aim=(0, 1, 0))


# --------------------------------------------------------------- finishes
#
# Every craft of the family takes its colours from here. Change a value and
# rebuild to restyle all of them.

RED = (0x7A0306, 0xD50B10)      # shade and light of the X-COM lacquer
RUST = (0x3E0605, 0x901A12)     # the Wolfhound's weathered coat
CREAM = (0xB9B196, 0xE6DFC6)
WHITE = (0xB4B8C0, 0xF0F1F4)
CHROME = 0xDADCE0
BLACK = 0x17181B
GLASS = 0x07090F
FLAME = 0xFFA040                # built-in engines of the late craft


def plane(n):
    """Flat coordinates across the face: plan on top, elevation on the sides."""
    p = n.new("SeparateXYZ", {0: n.pos})
    q = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]})
    x, y, z = p.outputs
    ax, ay, az = (n.math("ABSOLUTE", o) for o in q.outputs)
    end = n.math("GREATER_THAN", ay, n.math("MAXIMUM", ax, az))
    top = n.math("GREATER_THAN", az, ax)
    pick = lambda t, a, b: n.math("ADD", n.math("MULTIPLY", t, a), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, t), b))
    return n.new("CombineXYZ", {0: pick(end, x, y), 1: pick(end, z, pick(top, x, z))}).outputs[0]


def lacquer(name, tones, seams=(2.6, 1.3), rough=0.22, metal=0.3, wear=0.45, worn=0.0, mark=0.5):
    """Coat with panel seams. seams is the panel size; None leaves it plain."""
    def coat(n, c, r):
        streak = n.noise(1.0, 4, n.scaled((1.6, 0.35, 1.6)), 0.6)
        k = n.math("ADD", 0.42, n.math("MULTIPLY", n.ramp(streak, 0.28, 0.72), 0.45))
        h = None
        if seams:
            brick = n.new("TexBrick", {"Vector": plane(n), "Scale": 1.0, "Mortar Size": 0.024, "Mortar Smooth": 0.3, "Bias": 0.0,
                                       "Brick Width": seams[0], "Row Height": seams[1], "Color1": (0, 0, 0), "Color2": (1, 1, 1), "Mortar": (0.5, 0.5, 0.5)})
            tone = n.new("SeparateColor", {"Color": brick.outputs[0]}).outputs[0]
            k = n.math("ADD", k, n.math("MULTIPLY", n.math("SUBTRACT", tone, 0.5), 0.3))
        c = n.mix(k, rgb(tones[0]), rgb(tones[1]))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 0.14))
        if worn:
            w = n.math("MULTIPLY", n.ramp(n.noise(0.9, 8, rough=0.72, distort=0.6), 0.48, 0.62), worn)
            c = n.mix(w, c, n.mix(0.65, rgb(tones[0]), (0.004, 0.003, 0.003)))
            r = n.math("ADD", r, n.math("MULTIPLY", w, 0.3))
        if seams:
            c = n.mix(n.math("MULTIPLY", brick.outputs["Fac"], mark), c, n.mix(1.0, rgb(tones[0]), (0.25, 0.25, 0.25), "MULTIPLY"))
            h = (n.math("SUBTRACT", 1.0, brick.outputs["Fac"]), 0.02)
        return c, r, h

    dirt = sum(int(((tones[0] >> b) & 255) * 0.3) << b for b in (16, 8, 0))
    material(name, tones[1], rough, metal, custom=coat, wear=(0xD8CFCB, wear), grime=(dirt, 0.6), bevel=0.05, grime_size=1.0)


def paints(p, coat=RED, **look):
    """The slots all craft share. Extra coats are added with lacquer()."""
    def brushed(n, c, r):
        s = n.noise(1.0, 4, n.scaled((5, 0.7, 5)), 0.7)
        return n.mix(n.ramp(s, 0.3, 0.75), c, rgb(0xB4B8C0)), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.2)), (s, 0.003)

    def ribbed(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
        rib = n.math("ADD", 0.5, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", x, 48.0)), 0.5))
        return n.mix(rib, rgb(0x8E97A6), c), r, (rib, 0.02)

    lacquer(f"{p}.paint", coat, **look)
    material(f"{p}.trim", CHROME, 0.20, 1.0, custom=brushed, grime=(0x33343B, 0.6), bevel=0.05, grime_size=0.8)
    material(f"{p}.dark", BLACK, 0.5, 0.7, vary=(0x2B2D32, 2, 0.8), wear=(0x70757D, 0.6), bevel=0.04)
    material(f"{p}.visor", GLASS, 0.07, 0.2, vary=(0x12172A, 0.35, 0.8), bevel=0)
    material(f"{p}.lens.trim", 0xEEF2F8, 0.16, 0.55, custom=ribbed, bevel=0)


def glow(name, color=FLAME, strength=4):
    material(name, color)
    PAINT[name]["glow"] = strength


# ----------------------------------------------------------- shared modules


def nacelle(m, p, x, z, f0, f1, r, dome, tail="cone", sides=20):
    """Red cylinder with a chrome egg for a nose. The late craft all use it.
    f0 is the front of the red part and f1 the back; dome is the nose length."""
    red, chrome, dark = f"{p}.paint", f"{p}.trim", f"{p}.dark"
    at, n = (x, 0, z), f0 - f1
    hull = [(f0 - 0.12 * r, r * 0.92), (f0, r * 0.95), (f0, r * 1.03), (f0 - 0.1 * r, r * 1.05), (f0 - 0.25 * r, r), (f0 - n * 0.4, r * 1.05), (f0 - n * 0.8, r * 0.95), (f1, r * 0.72)]
    turned(m, hull, red, at, sides, caps=False, flow=1)
    turned(m, [(f0 - 0.05 + dome * sin(a * pi / 14), r * 0.94 * cos(a * pi / 14)) for a in range(8)], chrome, at, sides, caps=False, flow=-1)
    if tail == "cone":
        turned(m, [(f1 + 0.05, r * 0.70), (f1 - 0.9 * r, r * 0.36), (f1 - 0.95 * r, r * 0.2), (f1 - 0.95 * r, 0)], chrome, at, sides, caps=False, flow=1)
    else:  # fluted nozzle
        rows = []
        for f, k, cut in ((f1 + 0.05, 0.70, 0), (f1 - 0.1 * r, 0.70, 0), (f1 - 0.15 * r, 0.64, 0.05), (f1 - tail * r, 0.60, 0.05), (f1 - tail * r, 0.48, 0), (f1 - tail * r + 0.4 * r, 0.42, 0)):
            rows.append([(x + (k - cut * (i % 2)) * r * cos(i * TAU / 24), f, z + (k - cut * (i % 2)) * r * sin(i * TAU / 24)) for i in range(24)])
        for a, b, mat in ((0, 5, chrome), (4, 6, dark)):
            tube_wall(m, rows[a:b], mat)
        turned(m, [(f1 - tail * r + 0.4 * r, r * 0.42), (f1 - tail * r + 0.4 * r, 0)], dark, at, 24, caps=False, flow=1)


def tube_wall(m, rows, mat):
    """Open wall from front to back; the outside is the first row's outside."""
    m.grid([[m.v((x, -f, z)) for x, f, z in r] for r in rows], mat, wrap=True, flip=True)


def foil(m, stations, mat, edge=None, strip=0.10):
    """Wing through stations (x, f leading, f trailing, z, thickness), or with
    z a (leading, trailing) pair. edge names the metal of the leading strip."""
    rows = []
    for x, a, b, z, t in stations:
        za, zb = z if isinstance(z, tuple) else (z, z)
        prof = [(0, 0), (strip * 0.4, 0.55), (strip, 0.8), (0.4, 1), (0.75, 0.62), (1, 0.14), (1, -0.14), (0.75, -0.62), (0.4, -1), (strip, -0.8), (strip * 0.4, -0.55)]
        rows.append([(x, lerp(a, b, c), lerp(za, zb, c) + h * t) for c, h in prof])
    faces = len(m.faces)
    loft(m, rows, mat)
    if edge:
        # Faces are stored ring by ring: the strip is the first and last two.
        i = m.slot(edge)
        for k in range((len(rows) - 1) * 11):
            if k % 11 in (0, 1, 9, 10):
                m.mats[faces + k] = i


def upright(m, x, outline, half, mat, bevel=0.05, lean=0.0):
    """Vertical plate at x from [(forward, up)]; lean shifts x per unit up."""
    before = len(m.verts)
    m.prism([(-f, z) for f, z in outline], x - half, x + half, mat, bevel=bevel)
    low = min(z for _, z in outline)
    for v in m.verts[before:]:
        v.x += lean * (v.z - low)


def slats(m, half, lo, hi, front, back, count, mat, x=0.0, lean=0.0, thick=0.05):
    """Horizontal bars across a mouth; lean moves the lower ones back."""
    for k in range(count):
        z = lerp(lo, hi, (k + 0.5) / count)
        d = lean * (hi - z)
        m.box((x - half, -(front - d), z - thick), (x + half, -(back - d), z + thick), mat, 0.012)


class Hull:
    """Body through stations (forward, half width, bottom, top) with rounded
    sections, so windows and trim can be laid on its surface."""

    def __init__(self, keys, power=2.3):
        self.keys, self.power = sorted(keys), power

    def at(self, f, a, out=0.0):
        """Surface point; a is 0 on top, half pi on the left, pi below."""
        wide, lo, hi = curve(self.keys, f)
        wide, high = max(wide, 0.02), max((hi - lo) / 2, 0.02)
        s, c = sin(a), cos(a)
        k = 2 / self.power
        s, c = math.copysign(abs(s) ** k, s), math.copysign(abs(c) ** k, c)
        return (wide + out) * s, f, (lo + hi) / 2 + (high + out) * c

    def skin(self, m, mat, f0, f1, steps, n=32, ends=(True, True), out=0.0):
        loft(m, [[self.at(lerp(f0, f1, k / steps), (i + 0.5) * TAU / n, out) for i in range(n)] for k in range(steps + 1)], mat, ends)

    def pane(self, m, place, mat, rim=None, r=0.08, nu=18, nv=8, rise=0.07):
        """Lay a panel on the skin. place(s, t) gives (forward, angle) for s
        and t in 0..1; its edges sink into the hull under a rim tube."""
        to = lambda s, t, o: (lambda p: Vector((p[0], -p[1], p[2])))(self.at(*place(s, t), o))
        rows = [[to(i / nu, j / nv, rise if 0 < i < nu and 0 < j < nv else -0.10) for i in range(nu + 1)] for j in range(nv + 1)]
        # Turn the sheet outwards, judged at its middle.
        a, b, c = rows[nv // 2][nu // 2], rows[nv // 2][nu // 2 + 1], rows[nv // 2 + 1][nu // 2]
        f, ang = place(0.5, 0.5)
        x, y, z = self.at(f, ang, 1.0)
        out = Vector((x, -y, z)) - a
        flip = (b - a).cross(c - a).dot(out) < 0
        m.grid([[m.v(p) for p in row] for row in rows], mat, flip=flip)
        if rim:
            line = [(i / nu, 0) for i in range(nu)] + [(1, j / nv) for j in range(nv)] + [(1 - i / nu, 1) for i in range(nu)] + [(0, 1 - j / nv) for j in range(nv)]
            path = []
            for s, t in line:
                p = to(s, t, r * 0.3)
                if not path or (p - path[-1]).length > 0.02:
                    path.append(p)
            m.tube([*path, path[0]], r, rim, sides=6, caps=False)


def mouth(m, p, x, z, wide, high, f0, f1, lean=0.0, power=2.8, bars=6, grow=1.0, hood="paint"):
    """Hooded intake that opens forward at f0 and runs back to f1, with bars.
    lean carries the upper lip back; grow scales the hidden back end and
    hood names the coat."""
    def lip(f, k, g=1.0):
        return [(x + a * k * g, f - lean * b, z + b * k * g) for a, b in ring(wide, high, power, 26)]
    rows = [lip(f1, 1.0, grow), lip(lerp(f0, f1, 0.3), 1.03), lip(f0 - 0.15, 1.04), lip(f0, 0.98), lip(f0, 0.88), lip(f0 - 0.9, 0.80)]
    loft(m, rows[:5] + rows[5:], f"{p}.{hood}", ends=(True, False))
    turned_back = lip(f0 - 0.9, 0.805)
    m.f([m.v((a, -f, b)) for a, f, b in turned_back], f"{p}.dark", False)
    for k in range(bars):
        b = lerp(-0.72, 0.72, k / max(1, bars - 1)) * high
        w = wide * (1 - abs(b / high) ** power) ** (1 / power) * 0.92
        m.box((x - w, -(f0 - lean * b - 0.15), z + b - 0.045), (x + w, -(f0 - lean * b - 0.75), z + b + 0.045), f"{p}.trim" if bars < 4 else f"{p}.dark", 0.012)

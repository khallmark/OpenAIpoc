"""The solid flesh that the alien rooms are cut from, as one-tile blocks.

Sprites 43F2 to 47F47 give the outlines: a wall that is drawn in at the waist, the
round nose where a wall ends, corners, ledges, and the ribbed ramp of 43SLEEP. The
living wall is mauve in 43SLEEP and green in the four other tilesets.

Where the maps set one block against the next, a block is cut flat and fills its side
of the tile. A cut has the look of the plain blocks beside it: plum on top, darker
across y and nearly black across x. The curved wall between two cuts runs straight
over a joint, and its pattern repeats every tile, so a long run has no seams.

Blocks are drawn from the storey's own zero up to 20, the foot of the next one."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

T, H = 24, 20
UNDER = 0.9995  # a hair below 20, for the viewer draws nothing at or above the next storey's foot
WAIST = 5.4  # how far a wall is drawn in at half its height
LEDGE = 12.5  # how thick a ledge is where it leaves the wall
RIBS = 7
STEPS = (0, 2.5, 6, 10, 14, 17.5, H)  # the heights at which a drawn-in wall bends


def turns(n):
    return [i * pi / 2 / n for i in range(n + 1)]


def waist(z):
    return 1 - ((z - H / 2) / (H / 2)) ** 2


# --------------------------------------------------------------- finishes


def around(n, scale, detail, lean=(0.6, 0.35), rough=0.55):
    """Noise that comes round again after one tile, across and along."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    r, parts = T / TAU, []
    for v, k in ((x, lean[0]), (y, lean[1])):
        a = n.math("MULTIPLY", v, TAU / T)
        parts += [n.math("ADD", n.math("MULTIPLY", n.math("COSINE", a), r), n.math("MULTIPLY", z, k)),
                  n.math("ADD", n.math("MULTIPLY", n.math("SINE", a), r), n.math("MULTIPLY", z, 0.7 - k))]
    vector = n.new("CombineXYZ", dict(zip("XYZ", parts))).outputs[0]
    return n.new("TexNoise", {"Vector": vector, "W": parts[3], "Scale": scale, "Detail": detail, "Roughness": rough},
                 noise_dimensions="4D").outputs[0]


def blotches(dark, light, at):
    def make(n, c, r):
        broad, fine = around(n, 0.4, 3), around(n, 1.1, 2)
        c = n.mix(n.math("MULTIPLY", n.ramp(broad, at, at + 0.07), 0.9), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.56, 0.68), 0.5), c, rgb(light))
        return c, r, (fine, 0.05)
    return make


def streaks(n, c, r):
    """The cut across x: black fibres that slant, with a little red between them."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    a = n.math("MULTIPLY", n.math("ADD", y, n.math("MULTIPLY", z, 0.45)), TAU / T)
    ring = [n.math("MULTIPLY", n.math(f, a), T / TAU) for f in ("COSINE", "SINE")]
    vector = n.new("CombineXYZ", {"X": ring[0], "Y": ring[1], "Z": n.math("MULTIPLY", z, 0.3)}).outputs[0]
    s = n.noise(0.62, 3, vector)
    c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.52, 0.45), 0.8), c, rgb(0x0C0909))
    return n.mix(n.math("MULTIPLY", n.ramp(s, 0.60, 0.67), 0.7), c, rgb(0x4E2324)), r, (s, 0.12)


# For each color: the lit wall, its middle and its foot, the wall in the shade and its
# foot, and the dark and light grains of the skin.
SKIN = {
    "mauve": (0x8C4C68, 0x9C6484, 0xCCC0C6, 0x4E2434, 0x7C4A66, 0x5C2E48, 0xB084AC),
    "green": (0x6B682C, 0x80803E, 0xC2C49E, 0x36361A, 0x5C622A, 0x46481C, 0x929250),
}


def living(tint, foot):
    """The wall of a room. What faces along y catches the light, and the skin turns pale
    at the foot of a wall that stands on the floor. foot is how far up that begins."""
    lit, middle, pale, shade, low, dark, light = map(rgb, SKIN[tint])

    def make(n, c, r):
        z = n.math("DIVIDE", n.new("SeparateXYZ", {0: n.pos}).outputs[2], TALL)
        across = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[0])
        side = n.ramp(across, 0.3, 0.8)
        grain, soft = around(n, 1.15, 3, rough=0.7), around(n, 0.5, 2)
        a, b = lit, shade
        if foot:
            near = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", soft, 0.5), 7))
            a = n.mix(n.ramp(near, 7, 0.5), n.mix(n.ramp(near, 14, 5), lit, middle), pale)
            b = n.mix(n.ramp(near, foot, foot * 0.4), shade, low)
        c = n.mix(side, a, b)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.49, 0.40), 0.75), c, n.mix(1.0, c, (0.55, 0.5, 0.52), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.55, 0.64), n.math("SUBTRACT", 0.6, n.math("MULTIPLY", side, 0.48))), c, rgb(SKIN[tint][6]))
        return c, r, (grain, 0.10)
    return make


def folds(ribbed):
    """The ribbed flesh of the ramp. Its folds lie across the way up."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        soft, grain = around(n, 0.13, 1), around(n, 1.2, 2)
        if ribbed:
            # The folds are shapes here, and the paint only fills the creases.
            wave = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.attr()), n.math("ADD", 0.72, n.math("MULTIPLY", soft, 0.5)))
        else:
            along = n.math("SUBTRACT", n.math("MULTIPLY", y, -1.0), n.math("MULTIPLY", z, 0.62))
            along = n.math("ADD", along, n.math("MULTIPLY", n.math("SUBTRACT", soft, 0.5), 9))
            wave = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", along, TAU / 6)), 0.5), 0.5)
        c = n.mix(n.ramp(wave, 0.26, 0.04), c, rgb(0x673A60))
        c = n.mix(n.math("MULTIPLY", n.ramp(wave, 0.3, 0.8), 0.7), c, rgb(0xA486B4))
        shine = n.math("MULTIPLY", n.ramp(wave, 0.86, 0.98), n.ramp(soft, 0.54, 0.64))
        c = n.mix(n.math("MULTIPLY", shine, 0.65), c, rgb(0xD8C89C))
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.54, 0.66), 0.35), c, rgb(0x7D4A6A))
        return c, r, (wave if not ribbed else grain, 0.5 if not ribbed else 0.1)
    return make


class Block(Plan):
    """A block in the tile's own units, from (0, 0, 0) to (24, 24, 20)."""

    def __init__(self, name, tint=None, foot=False):
        super().__init__("block")
        self.flats, self.spots = [], set()
        self.place = lambda p: (p[0] - T / 2, p[1] - T / 2, p[2] * UNDER)
        f = Finish(name, bevel=0)
        self.top = f.new("top.hide", 0x5D3049, 0.62, custom=blotches(0x431C2B, 0x6B3B55, 0.55))
        self.cut = f.new("cut.hide", 0x744058, 0.66, custom=blotches(0x5C2D41, 0x7E4A64, 0.45))
        self.dark = f.new("fibre.hide", 0x241A19, 0.7, custom=streaks)
        self.wall = f.new("wall.skin", 0, 0.5, custom=living(tint, foot)) if tint else None
        self.flesh = lambda ribbed=False: f.new("ribs.gill" if ribbed else "folds.gill", 0x7C547E, 0.42, custom=folds(ribbed))

    def side(self, points, ink=None):
        """A flat side. It lies in the plane its corners share and faces out of the tile."""
        flat = next(k for k in (2, 0, 1) if max(p[k] for p in points) - min(p[k] for p in points) < 1e-6)
        middle = [T / 2, T / 2, H / 2]
        middle[flat] = min(max(points[0][flat], 0.01), (T, T, H)[flat] - 0.01) if 0 < points[0][flat] < (T, T, H)[flat] else middle[flat]
        self.flats.append((points, middle, ink or (self.dark, self.cut, self.top)[flat]))

    def box(self, *names, ink=None):
        """Whole sides of the tile, such as "x-" and "y+"."""
        for name in names:
            k, v = "xyz".index(name[0]), (0, (T, T, H)["xyz".index(name[0])])[name[1] == "+"]
            a, b = [i for i in range(3) if i != k]
            ring = []
            for u, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]
                p[k], p[a], p[b] = v, u * (T, T, H)[a], w * (T, T, H)[b]
                ring.append(tuple(p))
            self.side(ring, ink)

    def skin(self, rows, into, ink=None):
        """A curved wall over rows of points. into(p) is a way from the wall into the flesh."""
        self.spots |= {tuple(p) for row in rows for p in row}
        with self.part():
            for a, b in zip(rows, rows[1:]):
                for j in range(len(a) - 1):
                    quad = [a[j], a[j + 1], b[j + 1], b[j]]
                    m = _mid(quad)
                    self.face(quad, [u + v * 0.5 for u, v in zip(m, into(m))], ink or self.wall)

    def finish(self):
        # A flat side takes up every corner of a curve that lies on its rim, so that no
        # light falls through the seam.
        spots = self.spots | {tuple(p) for points, _, _ in self.flats for p in points}
        for points, middle, ink in self.flats:
            rim = []
            for a, b in zip(points, [*points[1:], points[0]]):
                way = [v - u for u, v in zip(a, b)]
                size = sum(v * v for v in way)
                if size < 1e-9:
                    continue
                on = [(0, a)]
                for p in spots:
                    t = sum((u - v) * w for u, v, w in zip(p, a, way)) / size
                    if 1e-4 < t < 1 - 1e-4 and math.dist(p, [u + v * t for u, v in zip(a, way)]) < 1e-4:
                        on.append((t, p))
                for t, p in sorted(on):
                    if not rim or math.dist(rim[-1], p) > 1e-3:
                        rim.append(p)
            if math.dist(rim[0], rim[-1]) < 1e-3:
                rim.pop()
            self.face(rim, middle, ink)
        self.done(512, occlusion=4.0, sharp=40, margin=8)


def _mid(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


def toward(*c):
    """Into the flesh is toward this corner of it."""
    def way(p):
        d = [a - b for a, b in zip(c, p)]
        size = math.hypot(*d) or 1
        return [v / size for v in d]
    return way


def swap(p):
    return (p[1], p[0], p[2])


# ------------------------------------------------------------------ shapes


def wall(k, along):
    """A wall on the high side of the tile: across y, or across x."""
    turn = (lambda p: p) if along == "x" else swap
    line = [(T - WAIST * waist(z), z) for z in STEPS]
    k.skin([[turn((x, y, z)) for y, z in line] for x in (0, T)], lambda p: turn((0, -1, 0)))
    for x in (0, T):
        k.side([turn((x, 0, 0)), *(turn((x, y, z)) for y, z in line), turn((x, 0, H))])
    k.box("y-" if along == "x" else "x-", "z+", "z-")


def nose(k, along):
    """The round end of a wall. It leaves the flat cut at 0 over the tile's whole width."""
    turn = (lambda p: p) if along == "x" else swap
    rings = []
    for z in STEPS:
        w = waist(z)
        long, half, square = 17 - w, T / 2 - WAIST * w, 2 / (2 + 0.4 * w)
        ring = []
        for i in range(11):
            a = pi / 2 - i * pi / 10
            c, s = max(0, cos(a)), sin(a)
            ring.append(turn((long * c ** square, T / 2 + math.copysign(half * abs(s) ** square, s), z)))
        rings.append(ring)
    k.skin(rings, lambda p: toward(*turn((3, 12, p[2])))(p))
    k.side([r[0] for r in rings] + [r[-1] for r in rings[::-1]])
    k.side(rings[-1])
    k.side(rings[0])


def outer_corner(k):
    """A block without its upper corner, as if a ball round the opposite one filled it."""
    at = lambda u, v, w: (T * (1 - u), T * v, H * w)
    rows = []
    for degrees in (0, 14, 26, 35, 41.5, 45, 48.5, 55, 64, 76, 90):
        a = math.radians(degrees)
        c, s = max(0, cos(a)), sin(a)
        far = 1 / max(c, s)
        rows.append([at(c * r, s * r, math.sqrt(max(0, 2 - r * r)) if r < far or degrees != 45 else 0) for r in (1 + (far - 1) * i / 3 for i in range(4))])
    k.skin(rows, toward(T, 0, 0))
    k.side([(T, 0, H), *(r[0] for r in rows)])
    k.side([(0, 0, 0), *(r[-1] for r in rows[:6])])
    k.side([(T, T, 0), *(r[-1] for r in rows[5:])])
    k.box("x+", "y-", "z-")


def lobe(up, high=H):
    """A wall that is flat at x=0 and has drawn back to nothing in the far corner."""
    rows = []
    for a in turns(6):
        rows.append([(T * sin(a), T * math.sqrt(max(0, 1 - (sin(a) * sin(b)) ** 2)), high * (sin(b) if up else 1 - sin(b))) for b in turns(6)])
    return rows


def under_corner(k):
    rows = lobe(False)
    k.skin(rows, toward(0, 0, H))
    k.side([(T, 0, H), *rows[-1]])
    k.side([(0, 0, 0), *(r[-1] for r in rows)])
    k.box("x-", "y-", "z+")


def ledge(k, along):
    """A ledge along x or y. Its lip sags in the middle of each tile."""
    turn = (lambda p: p) if along == "x" else swap
    rows = []
    for x in (0, 3, 7.5, 12, 16.5, 21, T):
        e = 2 / (2 + 1.7 * sin(pi * x / T))
        rows.append([turn((x, T * max(0, cos(b)) ** e, H - LEDGE * sin(b) ** e)) for b in turns(7)])
    k.skin(rows, lambda p: toward(*turn((p[0] if along == "x" else p[1], 0, H)))(p))
    for x, row in ((0, rows[0]), (T, rows[-1])):
        k.side([turn((x, 0, H)), *row])
    low = H - LEDGE
    k.side([turn((0, 0, low)), turn((T, 0, low)), turn((T, 0, H)), turn((0, 0, H))])
    k.box("z+")


# A ledge that comes down on a leg, from the edges of sprites 45F45 and 44F46.
LEG = [(0, H), (0, 17), (1, 14.2), (3, 11.9), (5, 10.75), (7.5, 9.7), (10.2, 8.9), (12, 7.9), (13.3, 6.6), (14.2, 5), (15, 2.8), (17, 0)]


def leg(k, along):
    """The leg stands on the high side of x, or of y."""
    turn = (lambda p: p) if along == "y" else swap
    k.skin([[turn((x, y, z)) for x, z in LEG] for y in (0, T)], lambda p: turn((0.7, 0, 0.7)))
    for y in (0, T):
        # The side that looks into the room is living wall, as on the sprites.
        k.side([turn((T, y, 0)), turn((T, y, H)), *(turn((x, y, z)) for x, z in LEG)], k.wall if y == T else None)
    k.side([turn((17, 0, 0)), turn((T, 0, 0)), turn((T, T, 0)), turn((17, T, 0))])
    k.box("x+" if along == "y" else "y+", "z+")


def inner_corner(k):
    """A hollow corner. It is a quarter of a round room under the ceiling, and leans out
    from there until it cuts straight across the tile at the floor."""
    rows = []
    for z in (0, 5, 9, 13, 16.5, H):
        round_, row = (z / H) ** 2.2, []
        for a in turns(8):
            u = v = (1 - cos(a) + sin(a)) / 2
            row.append((T * lerp(u, 1 - cos(a), round_), T * lerp(v, sin(a), round_), z))
        rows.append(row)
    k.skin(rows, lambda p: (-0.7, 0.7, -0.2))
    k.side([(0, T, H), *rows[-1]])
    k.side([(0, T, 0), (0, 0, 0), (T, T, 0)])
    k.box("x-", "y+")


def ramp(k):
    """The ribbed ramp from the storey above down to the floor. Its line runs through the
    middle of the steps that units stand on."""
    line = [(0, 20), (3, 17.0), (5, 14.4), (7, 12.4), (10, 10.2), (14, 7.3), (18, 4.9), (22, 3.2), (T, 2.7)]
    fine = [curve(line, T * i / 96) for i in range(97)]
    run = [0]
    for i in range(96):
        run.append(run[-1] + math.hypot(T / 96, (fine[i + 1][0] - fine[i][0]) * TALL))

    def rib(x):
        """The line over the folds at x, and how deep in a crease each point lies."""
        points, marks, last = [], [], RIBS * 5
        for i in range(last + 1):
            # The folds sag in the middle of the tile and meet the next tile's at its sides.
            part = i / last
            want, j = run[-1] * (part + 0.05 * sin(pi * x / T) * sin(pi * part)), 0
            while j < 95 and run[j + 1] < want:
                j += 1
            t = min(1, (want - run[j]) / (run[j + 1] - run[j]))
            y, z = T * (j + t) / 96, lerp(fine[j][0], fine[j + 1][0], t)
            dy, dz = T / 96, (fine[j + 1][0] - fine[j][0]) * TALL
            size, swell = math.hypot(dy, dz), sin(pi * (i % 5) / 5) ** 0.7
            out = 1.05 * swell - 0.3 if 0 < i < last else 0
            points.append((x, min(T, max(0, y - dz / size * out)), min(H, max(0, z + dy / size * out / TALL))))
            marks.append(1 - swell)
        return points, marks

    ink, side = k.flesh(True), k.flesh()
    lines = [rib(x) for x in (0, 5, 12, 19, T)]
    k.spots |= {p for points, _ in lines for p in points}
    with k.part():
        # The paint finds the creases by their mark.
        for points, marks in lines:
            for p, m in zip(points, marks):
                at = k.real(p)
                k.weld.setdefault(tuple(round(v, 4) for v in at), k.mesh.v(at, mask=m))
        for (a, _), (b, _) in zip(lines, lines[1:]):
            for i in range(len(a) - 1):
                quad = [a[i], b[i], b[i + 1], a[i + 1]]
                m = _mid(quad)
                k.face(quad, (m[0], m[1] - 0.4, m[2] - 0.4), ink)
    points = lines[0][0]
    for x in (0, T):
        k.side([(x, 0, 0), *((x, y, z) for _, y, z in points), (x, T, 0)], side)
    z = points[-1][2]
    k.side([(0, T, 0), (T, T, 0), (T, T, z), (0, T, z)], side)
    k.box("y-", "z-")


def crest(k):
    """The head of the ramp: a whole block of folded flesh, level on top."""
    k.box("x-", "x+", "y+", "z+", ink=k.flesh())
    k.box("y-", "z-")


def crest_end(k):
    """The head of the ramp sinks into the ledge beside it."""
    rows = lobe(True)
    k.skin(rows, toward(0, 0, 0), k.flesh())
    k.side([(T, 0, 0), *rows[-1]])
    k.side([(0, 0, H), *(r[-1] for r in rows)], k.flesh())
    k.box("x-", "y-", "z-")


# --------------------------------------------------------------- the files


def make(name, shape, *args, tint=None, foot=False):
    def build():
        k = Block(name, tint, foot)
        shape(k, *args)
        k.finish()
    return build


def tags(sets, *numbers):
    return " ".join(f"{s}F{n}" for s in sets.split() for n in numbers)


HIDDEN = ("the sides that face away in the sprite", "the foot of the block")
MODELS = {}
for tint in ("mauve", "green"):
    pick = lambda mauve, green: mauve if tint == "mauve" else green
    for part, covers, shape, *args in (
        ("wall-y", pick("43F2 43F3", "46F3 47F2"), wall, "x"),
        ("wall-x", pick("43F5", "47F5 47F6"), wall, "y"),
        ("nose-x", pick("43F8 43F10", "47F8 47F10"), nose, "x"),
        ("nose-y", pick("43F9 43F11", "47F9 47F11"), nose, "y"),
        ("outer-corner", pick("43F39", "45F39"), outer_corner),
        ("under-corner", pick("43F41", "45F41"), under_corner),
        ("ledge-y", pick("43F42", "47F42"), ledge, "x"),
        ("ledge-x", pick("43F47", "44F47"), ledge, "y"),
        ("leg-x", pick("43F45", "45F45"), leg, "y"),
        ("leg-y", pick("43F46", "44F46"), leg, "x"),
        ("inner-corner", pick("43F27", "44F27"), inner_corner),
    ):
        name = f"alien-{tint}-{part}"
        MODELS[name] = entry(make(name, shape, *args, tint=tint, foot={wall: 13, nose: 6}.get(shape, 0)), covers, *HIDDEN)
MODELS["alien-rib-ramp"] = entry(make("alien-rib-ramp", ramp), "43F195", *HIDDEN)
MODELS["alien-rib-crest"] = entry(make("alien-rib-crest", crest), "43F196", *HIDDEN)
MODELS["alien-rib-crest-end"] = entry(make("alien-rib-crest-end", crest_end), "43F197", *HIDDEN)

"""What grows on the walls of the alien buildings: the mouth that ends a golden
pipe, clusters of warts, eyes in a ring of tendrils and the doorways of huts.

Their sprites hold no wall, so each stands in for its whole wall part. The
origin is on the wall's plane and the room lies toward +x. y runs along the wall,
to the right on a sprite, and z up."""

from alien_growth_parts import *

USES = ["alien_growth_parts.py", "creature_parts.py", "flesh_parts.py", "pod_parts.py"]


class Wall(Mesh):
    """back is how far a part may reach behind the wall's plane."""

    def __init__(self, name, back=0.0):
        super().__init__(name)
        self.back = back

    def v(self, p, weight=None, mask=None):
        i = super().v(p, weight, mask)
        self.verts[i].x = max(self.verts[i].x, 0.004 - self.back)
        return i


def pipe_mouth(R):
    """A gold bulb as wide as the pipe behind it, with a barred mouth."""
    m = Wall(R)
    gold = hide(f"{R}.bulb.skin", 0xCBA236, 0.24, dark=0x94602A, light=0xEEDC5C, size=0.16, grain=1.2, depth=0.05, amount=0.45, shade=(-1.5, -8.0, 0x6E3A24))
    lip = hide(f"{R}.lip.skin", 0xA98238, 0.3, dark=0x5E2A1C, light=0xDCC45C, size=0.5, depth=0.05)
    deep = hide(f"{R}.throat.dark", 0x1C1210, 0.6, dark=0x0C0808, light=0x34140E, depth=0.05)
    bar = hide(f"{R}.bar.gill", 0x7A2A18, 0.35, dark=0x3E120C, light=0xA0603A, size=0.5, depth=0.05)
    r, mid = 8.2, 3.6
    bulb = [(0.0, 0.01), (0.0, 7.9), (0.3, 8.15), (1.6, 8.2)] + [(mid + r * sin(a), r * cos(a)) for a in map(math.radians, (0, 12, 24, 36, 47, 55))]
    rim = [(mid + 7.35, 4.75), (mid + 7.7, 4.3), (mid + 7.5, 3.75)]
    throat = [(mid + 6.2, 3.55), (mid + 3.5, 3.3), (mid + 2.2, 2.0), (mid + 1.8, 0.01)]
    rows = [(x, q, gold) for x, q in bulb[:-1]] + [(*bulb[-1], lip)] + [(x, q, lip) for x, q in rim[:-1]] + [(*rim[-1], deep)] + [(x, q, deep) for x, q in throat]
    m.lathe(rows, gold, axis="x", sides=24, caps=False, flow=1)
    for y, h in ((-1.9, 3.0), (0, 3.6), (1.9, 3.0)):
        m.tube([(mid + 6.0, y, -h), (mid + 6.9, y, -h * 0.45), (mid + 6.9, y, h * 0.45), (mid + 6.0, y, h)], 0.5, bar, sides=6, caps=False)
    bake([m.object()], 256, occlusion=3.0, margin=4)


def warts(R):
    """Two shiny knobs, one below the other, in a crust of small warts."""
    m = Wall(R)
    crust = hide(f"{R}.crust.hide", 0x68703A, 0.42, dark=0x3C421E, light=0x9AA45C, size=0.3, grain=1.6, depth=0.12)
    wart = hide(f"{R}.wart.hide", 0x7E8842, 0.32, dark=0x4C5628, light=0xAEB86C, size=0.5, depth=0.06)
    knob = hide(f"{R}.knob.skin", 0x80844C, 0.12, dark=0x565C30, light=0xCCCCB0, size=0.35, depth=0.04)
    # Along the wall, height and size, measured from the upper knob.
    lumps = ((0, 0.4, 5.4), (0.6, -6.2, 4.8), (5.2, -11.0, 4.6), (-4.6, -8.2, 3.4))
    knobs = ((-0.4, 1.4, 3.4), (4.8, -10.2, 2.9))
    for y, z, r in lumps:
        m.ball((0.9, y, z), (r * 0.95, r, r), crust, 12, 8)
    for y, z, r in knobs:
        m.ball((4.2, y, z), r, knob, 14, 9)
    rnd, placed = random.Random(43), []
    for i in range(400):
        y, z, r = lumps[rnd.choice((0, 0, 0, 1, 1, 2, 2, 3))]
        a, lift = rnd.random() * TAU, rnd.random() * 0.85
        out = Vector((lift, cos(a) * math.sqrt(1 - lift * lift), sin(a) * math.sqrt(1 - lift * lift)))
        p, q = Vector((0.9, y, z)) + out * r * 1.04, lerp(1.0, 1.75, rnd.random())
        if p.y + q > 10.1:  # the edge of the tile
            continue
        if any((p - o).length < (q + k) * 0.78 for o, k in placed) or any((p - Vector((0.9, *c[:2]))).length < c[2] * 0.85 for c in lumps):
            continue
        if any((p - Vector((4.2, *c))).length < k + q * 0.6 for *c, k in knobs):
            continue
        placed.append((p, q))
        m.ball(tuple(p), q, wart, 7, 4)
    bake([m.object()], 256, occlusion=2.5, margin=3)


def eye(R):
    """A ball on a short neck, with a slit across it, in a ring of tendrils
    that creep over the wall."""
    m = Wall(R)
    strand = hide(f"{R}.strand.hide", 0x76803E, 0.42, dark=0x465026, light=0xAAB26C, size=0.3, depth=0.04)
    root = hide(f"{R}.root.hide", 0x7C7C3C, 0.4, dark=0x4A5024, light=0xD0A458, size=0.6, grain=1.6, depth=0.1, amount=0.8)
    neck = hide(f"{R}.neck.dark", 0x2C3016, 0.5, depth=0.05)
    ball = hide(f"{R}.ball.skin", 0x6C7434, 0.2, dark=0x4A5226, light=0x8C9044, size=0.3, depth=0.03, shade=(2.8, 6.4, 0xC0A440))
    slit = hide(f"{R}.slit.gill", 0x4E2A4C, 0.22, dark=0x2C1830, light=0x744070, depth=0.03)
    m.lathe([(0, 0.01), (0, 5.6), (0.9, 4.9), (1.8, 3.6), (2.6, 3.0)], root, axis="x", sides=14, caps=False, flow=1)
    m.lathe([(2.4, 3.1), (3.2, 2.8), (4.4, 3.6), (4.9, 3.9)], neck, axis="x", sides=14, caps=False, flow=1)
    r, at = 4.9, Vector((8.4, 0, 0))
    m.ball(tuple(at), r, ball, 18, 12)
    # The slit lies on the ball and rises along the wall.
    tilt, rows = math.radians(36), []
    for k in range(9):
        t = k / 8 * 2 - 1
        a, w = t * 0.95, 0.75 * math.sqrt(max(0, 1 - t * t)) + 0.02
        row = []
        for s in (-1, 0, 1):
            along, across = sin(a) * r, s * w
            y, z = along * cos(tilt) - across * sin(tilt), along * sin(tilt) + across * cos(tilt)
            # The slit looks a little upward, at whoever stands over it.
            p = Vector((math.sqrt(max(0, r * r - y * y - z * z)) + (0.14 if s == 0 else -0.03), y, z))
            row.append(m.v(at + Matrix.Rotation(math.radians(-34), 3, "Y") @ p))
        rows.append(row)
    m.grid(rows, slit, flip=True)
    rnd = random.Random(44)
    for i in range(40):
        a = (i + (rnd.random() - 0.5) * 0.7) * TAU / 40
        # The ring is taller than wide, and its tips end unevenly.
        far = lerp(0.72, 1.0, rnd.random()) / math.hypot(cos(a) / 11.2, sin(a) / 14.6)
        sway, lift, w = (rnd.random() - 0.5) * 0.5, lerp(0.5, 1.9, rnd.random()), lerp(0.5, 0.8, rnd.random())
        pts = []
        for k in range(6):
            t = k / 5
            q, b = lerp(3.4, far, t), a + sway * t * t + 0.09 * sin(k * 2.2 + i * 1.9) * t
            pts.append((0.5 + lift * sin(pi * min(1, t * 1.15)) * 0.8 + 0.25 * (1 - t), q * cos(b), q * sin(b)))
        m.tube(pts, lambda t: w * (1 - t) ** 0.5 + 0.1, strand if i % 5 else root, sides=4, caps=True)
        if i % 2:
            b0, b1 = Vector(pts[3]), a + sway + (0.22 if i % 4 == 1 else -0.22)
            q = far * 0.93
            tip = Vector((0.4, q * cos(b1), q * sin(b1)))
            m.tube([tuple(b0), tuple(b0.lerp(tip, 0.55) + Vector((0.5, 0, 0))), tuple(tip)], lambda t: w * 0.8 * (1 - t) ** 0.5 + 0.08, strand, sides=3)
    bake([m.object()], 512, occlusion=2.5, margin=3)


def door(R):
    """A leafy pointed hood that leans on the hut behind it. Red gills hang in
    its throat and a brown tongue lies on the sill."""
    m = Wall(R, back=9.0)
    m.xf = Matrix.Translation((-1.4, 0, 0))
    hood = hide(f"{R}.hood.hide", 0x868C50, 0.45, dark=0x525A2E, light=0xBCC090, size=0.3, grain=1.5, depth=0.14, amount=0.75)
    leaf = hide(f"{R}.leaf.hide", 0x8A9054, 0.45, dark=0x545C2E, light=0xBCC090, size=0.5, depth=0.06)
    deep = hide(f"{R}.throat.gill", 0x3A1614, 0.5, dark=0x160A0A, light=0x5D2C34, depth=0.05)
    gill = hide(f"{R}.gill.gill", 0x7E3E28, 0.35, dark=0x4C1C20, light=0xA8623C, size=0.5, depth=0.05)
    tongue = hide(f"{R}.tongue.skin", 0x94603C, 0.2, dark=0x6A3A20, light=0xCBA07A, size=0.3, depth=0.05)
    line = [(-1, 0), (-1.0, 0.16), (-0.94, 0.34), (-0.8, 0.54), (-0.58, 0.74), (-0.3, 0.9), (0, 1), (0.3, 0.9), (0.58, 0.74), (0.8, 0.54), (0.94, 0.34), (1.0, 0.16), (1, 0)]
    arch = lambda x, w, h, lean=0.0: [m.v((x - lean * t, u * w, t * h)) for u, t in line]
    rings = [arch(-7.5, 8.3, 16.0), arch(-1.5, 8.4, 16.6, 1.5), arch(0.9, 7.8, 16.0, 2.0), arch(1.9, 6.7, 14.0, 2.2), arch(1.5, 5.6, 12.2, 2.2), arch(0.2, 5.1, 11.5, 1.6), arch(-6.0, 4.3, 10.2)]
    m.grid(rings[:6], hood, flip=True)
    m.grid(rings[5:], deep, flip=True)
    m.f(rings[-1][::-1], deep, False)
    m.f([m.v((x, s * w, 0.05)) for x, s, w in ((-6, -1, 4.4), (1.6, -1, 5.6), (1.6, 1, 5.6), (-6, 1, 4.4))], deep, False)
    for y in (-3.4, -1.7, 0, 1.7, 3.4):
        top = 11.6 - abs(y) * 1.5
        m.tube([(-3.2, y * 0.8, top), (-1.2, y, top * 0.7), (-0.6, y * 1.05, 3.4)], lambda t: 0.85 - 0.5 * abs(t - 0.5), gill, sides=6)
    m.ball((0.4, 0, 1.2), (4.0, 5.0, 2.6), tongue, 16, 9)
    rnd = random.Random(47)
    # Leaves of many sizes lie over the hood, thickest along its rim.
    for i in range(100):
        t, back = rnd.random() * (len(line) - 1), rnd.random() ** 1.6 * 6.5
        k = min(len(line) - 2, int(t))
        u, up = lerp(line[k][0], line[k + 1][0], t - k), lerp(line[k][1], line[k + 1][1], t - k)
        q = max(0.0, 1 - back / 2.2)
        out = Vector((0.6 * q, u * 0.9, 0.25 + up * 0.75)).normalized()
        s, turn = lerp(0.8, 1.9, rnd.random() ** 1.4), rnd.random() * TAU
        old, m.xf = m.xf, m.xf @ Matrix.Translation((1.2 - 2.0 * up - back, u * (8.4 - q * 1.1), max(0.9, up * (16.6 - q * 1.6)))) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(turn, 4, "Z")
        m.ball((0, 0, 0), (s, s * 0.66, 0.42), leaf, 6, 4)
        m.xf = old
    bake([m.object()], 512, occlusion=3.0, margin=3)


GUESS = ["the sides away from the map's camera"]
TABLE = {
    "alien-pipe-mouth": ("39L28 39R28", pipe_mouth),
    "alien-wart-cluster": ("43R23", warts),
    "alien-tendril-orb": ("44L4 44R4", eye),
    "alien-hut-door": ("47L28 47R28", door),
}
MODELS = {R: (lambda R=R, f=f: f(R), prop(tags, GUESS)) for R, (tags, f) in TABLE.items()}

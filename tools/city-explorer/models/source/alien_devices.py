"""Alien personal devices in bone and red hide: Disruptor Shield (W50),
Teleporter (W51) and Cloaking Field (W52). Drawn in pixels of the plates."""

from item_parts import *

USES = ["item_parts.py"]


def coil(n, c, r):
    """Fine rings pressed into the yellow disc of a chip."""
    d = n.new("VectorMath", {0: n.new("TexCoord").outputs["Generated"], 1: (0.5, 0.5, 0.5)}, operation="DISTANCE").outputs["Value"]
    w = n.noise(3.0, 3, distort=2.5)
    return n.mix(n.ramp(w, 0.42, 0.58), rgb(0x7C7808), c), r, (w, 0.02)


def chip(m, look, half, disc, z, thick):
    """Green square with a yellow disc, shared by the shield and the cloak."""
    m.box((-half, -half, z - thick), (half, half, z), look.new("chip.paint", 0x5E8A14, 0.4, 0.0, vary=(0x3E6A0C, 3.0, 0.7)), 1)
    m.lathe([(z - 0.5, disc), (z + thick * 0.35, disc * 0.95), (z + thick * 0.45, 0)], look.new("coil.paint", 0xB8B014, 0.35, 0.0, custom=coil), axis="z", sides=20, caps=False)


def disruptor():
    look = Look("personal-disruptor-shield")
    bone, hide = look.bone, look.hide
    m = begin("shield", 0.0131, (0, 180, 0))
    beam = look.glow("beam", 0xC4061C, 0.3)
    # The hoop leans over, as in the front view.
    with moved(m, (13, "Y")):
        for k in range(4):
            a = [math.radians(90 * k + d) for d in (12, 28, 45, 62, 78)]
            strap(m, bone, [(57 * sin(t), 57 * cos(t), 0) for t in a], (0, 0, 1), 23, 15)
            a = [math.radians(90 * k + d) for d in (-15, 0, 15)]
            m.tube([(57 * sin(t), 57 * cos(t), 0) for t in a], 6.5, beam, sides=8, caps=False)
        with moved(m, (45, "Z")):
            chip(m, look, 33, 27, 2, 4)
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                m.tube([(30 * x, 30 * y, 0), (51 * x, 51 * y, 0)], 0.9, beam, sides=4, caps=False)
    m.lathe([(60, 6), (66, 5), (112, 5)], bone, sides=10, caps=False)
    # Hide-wrapped handle; a bone cover rides on its back half.
    m.lathe([(100, 11), (103, 15), (110, 16), (113, 13), (124, 20), (138, 25), (200, 25), (201, 22), (214, 21), (217, 24), (232, 24), (236, 21), (248, 21), (252, 23), (262, 20), (264, 8)], hide, sides=16)
    a = [math.radians(d) for d in range(-78, 79, 26)]
    strap(m, bone, [(26 * sin(t), 170, 27 * cos(t)) for t in a], (0, 1, 0), 60, 9)
    hoop(m, look.steel, 24, 3.2, 206, axis="y", sides=16, seg=5)
    for k in range(3):
        t = math.radians(120 * k + 90)
        x, z = 11 * cos(t), 11 * sin(t)
        m.lathe([(258, 4.6), (320, 4.6), (325, 2.5), (326, 0)], bone, at=(x, 0, z), sides=8, caps=False)
    done(m.object())


def teleporter():
    look = Look("personal-teleporter")
    bone, hide = look.bone, look.hide
    m = begin("bracer", 0.0078)
    black = look.new("weave.dark", 0x17171A, 0.6, 0.0, vary=(0x26262B, 9.0, 0.6))

    def shell(mat, x0, x1, a0, a1, outer, inner, steps, z=0):
        """Part of a tube; 0 degrees is the front and 90 the top."""
        r = (outer + inner) / 2
        path = [(0, -r * cos(t), z + r * sin(t)) for t in [math.radians(lerp(a0, a1, i / steps)) for i in range(steps + 1)]]
        with moved(m, ((x0 + x1) / 2, 0, 0)):
            strap(m, mat, path, (1, 0, 0), x1 - x0, outer - inner)

    shell(hide, -325, -150, -18, 180, 132, 103, 11)
    shell(hide, 155, 325, -18, 180, 132, 103, 11)
    shell(hide, -152, 157, -18, 180, 119, 103, 11)
    shell(black, -324, 324, -17, 179, 104, 100, 9)
    shell(black, -322, 322, 181, 334, 128, 101, 9)
    for s in (-1, 1):
        shell(hide, *sorted((s * 325, s * 331)), -16, 180, 126, 110, 9)
        m.lathe([(s * 318, 7), (s * 334, 7)], hide, axis="x", at=(0, 118, 0), sides=7)
    # The lid stands open on its hinge at the back.
    shell(black, -148, 150, 104, 226, 132, 106, 8, z=153)
    # Bone clasps and the blue screen wrap round the front.
    shell(bone, -222, -130, -24, 16, 152, 128, 4)
    shell(bone, -134, -88, -24, 38, 156, 118, 5)
    shell(bone, 98, 132, -24, 38, 156, 118, 5)
    shell(bone, 156, 222, -24, 16, 152, 128, 4)
    for a in (-8, 7, 22):
        t = math.radians(a)
        m.ball((-114, -156 * cos(t), 156 * sin(t)), 8, bone, sides=8, rings=5)
    shell(look.gunmetal, -90, 100, -22, 37, 150, 118, 5)
    shell(look.new("screen.paint", 0x5E9EDC, 0.18, 0.0, vary=(0x3A74C4, 1.2, 0.8)), -82, 92, -19, 34, 155, 146, 5)
    mark = look.glow("mark", 0xC00810, 0.3)
    for tri in (((0.10, 0.14), (0.47, 0.78), (0.76, 0.26)), ((0.52, 0.80), (0.90, 0.88), (0.76, 0.34))):
        (a, b, c), n = tri, 4

        def at(i, j, radius):
            u, v = (a[k] + (b[k] - a[k]) * i / n + (c[k] - a[k]) * j / n for k in (0, 1))
            t = math.radians(lerp(-19, 34, v))
            return m.v((lerp(-82, 92, u), -radius * cos(t), radius * sin(t)))

        # Sink the sides of each curved inlay into the faceted screen.
        rims = []
        for radius in (152, 156):
            ids = {(i, j): at(i, j, radius) for i in range(n + 1) for j in range(n + 1 - i)}
            for i, j in ids:
                if i + j < n:
                    face = (ids[i, j], ids[i, j + 1], ids[i + 1, j])
                    m.f(face if radius == 156 else face[::-1], mark)
                if i + j < n - 1:
                    face = (ids[i + 1, j], ids[i, j + 1], ids[i + 1, j + 1])
                    m.f(face if radius == 156 else face[::-1], mark)
            rims.append([ids[0, k] for k in range(n)] + [ids[k, n - k] for k in range(n)] + [ids[n - k, 0] for k in range(n)])
        m.grid(rims, mark, wrap=True, smooth=False)
    # Controls under the lid: a red frame and two pink levers.
    pink = look.new("lever.paint", 0xD868B0, 0.35, 0.0, vary=(0xA8428A, 2.0, 0.5))
    with moved(m, (28, "X"), (0, 0, 118)):
        for x in (-86, -42):
            m.box((x, -42, -4), (x + 9, 48, 5), mark, 0)
        for y in (-42, 39):
            m.box((-80, y, -4), (-38, y + 9, 4.5), mark, 0)
        strap(m, pink, [(18, 34, 6), (42, 26, 12), (62, 4, 14), (64, -22, 12), (52, -44, 5)], (0, 0, 1), 18, lambda t: 6 + 20 * sin(pi * t))
        m.prism([(24, 66), (70, 72), (46, 26)], -12, 18, pink, axis="z", bevel=2)
    done(m.object(), (0, 0, 0))


def cloak():
    look = Look("personal-cloaking-field")
    bone, hide = look.bone, look.hide
    m = begin("cloak", 0.0085, (45, 40, -160))
    # Bone frame out to the side, lying flat; its section runs round the window.
    lo, hi, inn = (-245, -110), (0, 110), 27
    corners = [(lo[0], lo[1], 1, 1), (hi[0], lo[1], -1, 1), (hi[0], hi[1], -1, -1), (lo[0], hi[1], 1, -1)]
    section = [(6, 18), (inn - 4, 18), (inn, 13), (inn, -18), (6, -18), (0, -11), (0, 11)]
    wide = lambda x, d: d * (1.75 if x < 0 else 1)  # the bar at the hinge is broader
    rows = [[m.v((x + wide(sx, d) * sx, y + d * sy, z)) for d, z in section] for x, y, sx, sy in corners]
    m.grid([*rows, rows[0]], bone, wrap=True, smooth=False, flip=True)
    with moved(m, (-134, 0, 0)):
        chip(m, look, 50, 43, -12, 5)
        beam = look.glow("beam", 0xF4F0B0, 0.9)
        m.box((-86, -4, -13), (62, 4, 9), beam, 0)
        m.box((-4, -84, -12), (4, 84, 8), beam, 0)
    # Hinge: a hide roller between two bone knuckles.
    for y in (-110, 82):
        m.lathe([(y, 15), (y + 4, 20), (y + 24, 20), (y + 28, 15)], bone, axis="y", at=(12, 0, 0), sides=12)
    m.lathe([(-116, 12), (-108, 12)], hide, axis="y", at=(12, 0, 0), sides=10)
    m.lathe([(108, 12), (116, 12)], hide, axis="y", at=(12, 0, 0), sides=10)
    m.lathe([(-84, 22), (84, 22)], hide, axis="y", at=(14, 0, 0), sides=14)
    # The grip hangs outwards; four finger lobes run down its front.
    with moved(m, (14, 0, 0), (-24, "Y")):
        m.prism([(-122, -22), (-118, -40), (-20, -52), (-20, -12)], -13, 13, hide, axis="x", bevel=3)
        body = [(0, -30, 98, 24), (28, -26, 100, 27), (60, -4, 82, 29), (100, 0, 76, 31), (140, 0, 102, 34), (180, 6, 140, 35), (215, 8, 150, 33), (245, 6, 143, 28), (262, 14, 118, 15)]
        lobes = [0, 28, 58, 66, 74, 86, 98, 106, 113, 125, 137, 145, 152, 164, 176, 184, 191, 205, 220, 234, 248, 258, 264]
        keys = []
        for d in lobes:
            front, rear, half = curve(body, d)
            if d >= 66:
                front -= 32 * abs(sin(pi * (d - 66) / 39.5)) ** 0.6 if d < 224 else 26 * (1 - smoothstep(236, 264, d))
            keys.append((-d, front, rear, half))
        pistol_grip(m, hide, keys, sides=12, groove=0.2)
    done(m.object())


MODELS = {
    "personal-disruptor-shield": entry(disruptor, "PERSONAL_DISRUPTOR_SHIELD", "underside"),
    "personal-teleporter": entry(teleporter, "PERSONAL_TELEPORTER", "back of the bracer", "back of the lid"),
    "personal-cloaking-field": entry(cloak, "PERSONAL_CLOAKING_FIELD", "underside of the frame"),
}

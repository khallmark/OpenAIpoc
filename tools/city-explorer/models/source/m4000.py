"""Marsec M4000 machine gun. Proportions follow the UFOpaedia W08 blueprint."""

from kit import *

U = 69.0  # blueprint pixels per unit; the grip is the origin


def at(x, y):
    """Blueprint side view to (forward along -Y, up)."""
    return (x - 785) / U, (207 - y) / U


def build():
    material("m4000.dark", 0x1B1C21, 0.36, 0.6, vary=(0x24262C, 1.8, 0.7), wear=(0x71757D, 0.75), bevel=0.05)
    material("m4000.trim", 0xB4B8C2, 0.27, 1.0, vary=(0x8E95A4, 1.5, 0.6), grime=(0x26262C, 0.7), wear=(0xF0F2F6, 0.6), scratch=0.35, grime_size=0.5)
    material("m4000.plate", 0x9A845A, 0.32, 1.0, grime=(0x1A140A, 0.8), grime_size=0.3)

    def knurl(n, c, r):
        p = n.scaled((1, 1, 1))
        x = n.new("SeparateXYZ", {0: p})
        a = n.math("ADD", n.math("MULTIPLY", x.outputs[0], 7.0), n.math("MULTIPLY", x.outputs[1], 7.0))
        d = n.math("SUBTRACT", n.math("MULTIPLY", x.outputs[0], 7.0), n.math("MULTIPLY", x.outputs[1], 7.0))
        z = n.math("MULTIPLY", x.outputs[2], 7.0)
        ridge = lambda v: n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
        h = n.math("MULTIPLY", ridge(n.math("ADD", a, z)), ridge(n.math("SUBTRACT", d, z)))
        return n.mix(n.ramp(h, 0.0, 0.2), rgb(0x0B0B0D), c), r, (h, 0.12)

    material("m4000.grip", 0x26272B, 0.72, 0.0, custom=knurl, bevel=0.04)
    m = Mesh("m4000")
    y = lambda px: at(px, 0)[0]
    z = lambda py: at(0, py)[1]
    axis = z(132)

    # Threaded barrel jacket: one continuous helix that grows to the receiver.
    rows, n, sides = [], 74, 20
    for k in range(n + 1):
        t = k / n
        px = lerp(164, 352, t)
        grow = lerp(0.30, 0.47, t)
        row = []
        for i in range(sides):
            a = i * TAU / sides
            lobe = max(0.0, 0.5 + 0.5 * cos(a - TAU * (px - 164) / 47)) ** 0.8
            r = grow + lerp(0.24, 0.40, t) * lobe
            row.append(m.v((r * cos(a), y(px), axis + r * sin(a))))
        rows.append(row)
    m.grid(rows, "m4000.dark", wrap=True, flip=True)

    # Muzzle shroud: slant-cut chrome tube around a black bore, with fins.
    rows = []
    for r, px, slant in [(0.40, 172, 0), (0.55, 166, 0), (0.60, 150, 0), (0.60, 96, 26), (0.52, 93, 26), (0.38, 122, 12), (0.34, 160, 0)]:
        rows.append([m.v((r * cos(i * TAU / 20), y(px - slant * -sin(i * TAU / 20) - slant), axis + r * sin(i * TAU / 20))) for i in range(20)])
    m.grid(rows, "m4000.trim", wrap=True)
    m.lathe([(y(165), 0.35), (y(80), 0.25), (y(80), 0.25), (y(80), 0.14), (y(80), 0.14), (y(150), 0.13), (y(150), 0.0)], "m4000.dark", at=(0, 0, axis), sides=14)
    m.prism([(y(158), z(98)), (y(126), z(98)), (y(130), z(72)), (y(153), z(72))], -0.07, 0.07, "m4000.trim", bevel=0.03)
    m.prism([(y(142), z(166)), (y(112), z(166)), (y(114), z(191)), (y(136), z(191))], -0.07, 0.07, "m4000.dark", bevel=0.03)

    # Receiver, stepped down to a stock that lifts towards the rear.
    m.prism([(y(346), z(92)), (y(346), z(168)), (y(430), z(178)), (y(545), z(172)), (y(620), z(160)), (y(778), z(140)),
             (y(778), z(108)), (y(756), z(104)), (y(756), z(96)), (y(780), z(92)), (y(780), z(80)), (y(440), z(78)), (y(400), z(88))],
            -0.42, 0.42, "m4000.dark", bevel=0.07)
    m.box((-0.47, y(505), z(150)), (0.47, y(742), z(112)), "m4000.dark", 0.05)
    # Arms of the magazine well straddle the drum.
    m.prism([(y(400), z(160)), (y(395), z(232)), (y(428), z(236)), (y(440), z(160))], -0.30, 0.30, "m4000.dark", bevel=0.06)
    # Paired silver heat covers.
    for s in (-1, 1):
        lo, hi = sorted((s * 0.18, s * 0.33))
        m.prism([(y(436), z(80)), (y(462), z(52)), (y(622), z(45)), (y(664), z(80))], lo, hi, "m4000.trim", bevel=0.04)
    m.box((-0.17, y(470), z(80)), (0.17, y(650), z(66)), "m4000.dark", 0.04)
    # Rear sight ring and its post.
    m.lathe([(y(352), 0.40), (y(352), 0.47), (y(410), 0.52), (y(422), 0.44)], "m4000.trim", at=(0, 0, axis + 0.18), sides=18, squash=(1.05, 1.0))
    m.ball((0, y(392), z(78)), (0.46, 0.62, 0.17), "m4000.trim", sides=18, rings=8)
    m.prism([(y(366), z(86)), (y(384), z(86)), (y(379), z(52)), (y(373), z(52))], -0.035, 0.035, "m4000.trim", bevel=0.015)
    for a, b in (((-0.24, 0), (0.24, 0)), ((0, -0.24), (0, 0.24))):
        m.tube([(a[0], y(375), z(48) + a[1]), (b[0], y(375), z(48) + b[1])], 0.014, "m4000.trim", sides=4)
    ring = [(0.24 * cos(a), y(375), z(48) + 0.24 * sin(a)) for a in [i * TAU / 18 for i in range(19)]]
    m.tube(ring, 0.03, "m4000.trim", sides=6, caps=False)

    # Drum magazine: plain rim slotted at the rear, four chambers, a hub.
    c, r = z(200), 1.42
    y0, y1 = y(432), y(540)
    count = 48
    rows = []
    for h, rr, cut in [(y0, r - 0.09, 0), (y0 + 0.07, r, 0), (y0 + 0.62, r, 0), (y0 + 0.62, r, 1), (y1 - 0.06, r, 1), (y1, r - 0.06, 1)]:
        row = []
        for i in range(count):
            # Narrow slots: pairs of close vertices drop below the rim.
            k, step = divmod(i, 4)
            a = (k + [0.0, 0.17, 0.20, 0.97][step]) * TAU * 4 / count
            q = rr - (0.16 if cut and step in (0, 1) else 0)
            row.append(m.v((q * cos(a), h, c + q * sin(a))))
        rows.append(row)
    for k in (0, 1, 3, 4):
        m.grid(rows[k:k + 2], "m4000.trim", wrap=True, flip=True)
    m.grid(rows[2:4], "m4000.dark", wrap=True, flip=True)
    m.cap(rows[0], "m4000.trim", flip=False)
    m.cap(rows[-1], "m4000.trim", flip=True)
    for i in range(4):
        a = (i + 0.5) * TAU / 4
        x, zz = 0.83 * cos(a), c + 0.83 * sin(a)
        m.lathe([(y0, 0.45), (y0 - 0.05, 0.41), (y0 - 0.05, 0.37), (y0 - 0.005, 0.34)], "m4000.trim", at=(x, 0, zz), sides=18, caps=False)
        m.lathe([(y0 - 0.006, 0.35), (y0 - 0.006, 0.0)], "m4000.dark", at=(x, 0, zz), sides=14, caps=False, flow=-1)
        for k in range(5):
            b = k * TAU / 5 + a
            m.lathe([(y0 - 0.12, 0.0), (y0 - 0.07, 0.06), (y0, 0.085)], "m4000.plate", at=(x + 0.20 * cos(b), 0, zz + 0.20 * sin(b)), sides=7, caps=False)
        b = a + TAU / 8
        x, zz = 1.02 * cos(b), c + 1.02 * sin(b)
        m.lathe([(y0, 0.17), (y0 - 0.04, 0.15), (y0 - 0.04, 0.10), (y0 - 0.005, 0.09), (y0 - 0.005, 0.0)], "m4000.trim", at=(x, 0, zz), sides=10, caps=False)
    m.lathe([(y0 - 0.10, 0.0), (y0 - 0.10, 0.20), (y0 - 0.06, 0.26), (y0, 0.28)], "m4000.trim", at=(0, 0, c), sides=14, caps=False)
    m.lathe([(y1, 0.62), (y1 + 0.08, 0.55), (y1 + 0.08, 0.20), (y1 + 0.02, 0.16), (y1 + 0.02, 0.0)], "m4000.dark", at=(0, 0, c), sides=16, caps=False)

    # Pistol grip with finger grooves, trigger and guard.
    path = [(0, lerp(y(757), y(792), t), lerp(z(142), z(258), t)) for t in [i / 16 for i in range(17)]]
    m.tube(path, lambda t: 0.40 + 0.05 * sin(t * TAU * 4.5) + 0.05 * t, "m4000.grip", sides=12, shape=lambda t, a: 0.72 + 0.32 * abs(sin(a)))
    m.box((-0.30, y(772), z(266)), (0.30, y(822), z(248)), "m4000.dark", 0.05)
    m.tube([(0, y(735), z(150)), (0, y(728), z(184)), (0, y(690), z(188)), (0, y(645), z(176)), (0, y(600), z(178)), (0, y(588), z(160))], 0.06, "m4000.dark", sides=6)
    m.tube([(0, y(690), z(154)), (0, y(696), z(168)), (0, y(686), z(180))], 0.05, "m4000.trim", sides=6)

    # Cranked chrome arm and knurled front handle.
    arm = [(0, y(436), z(186)), (0, y(380), z(186)), (0, y(320), z(185)), (0, y(292), z(187)), (0, y(276), z(196)), (0, y(272), z(212)), (0, y(275), z(228))]
    m.tube(arm, 0.17, "m4000.trim", sides=10)
    down = lambda t: (0, lerp(y(272), y(291), t), lerp(z(214), z(292), t))
    m.tube([down(0), down(0.04), down(0.06), down(0.94), down(0.96), down(1)], lambda t: 0.27, "m4000.grip", sides=14)
    m.tube([down(-0.02), down(0.04)], 0.31, "m4000.trim", sides=14)
    m.tube([down(0.93), down(0.97), down(1.03), down(1.07)], lambda t: [0.29, 0.34, 0.34, 0.27][round(t * 3)], "m4000.trim", sides=14)

    ob = m.object()
    bake([ob], 1024, occlusion=1.2)
    socket("grip", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("support", down(0.5), ob, aim=(0, -1, 0))
    socket("muzzle", (0, y(65), axis), ob, aim=(0, -1, 0))


MODELS = {"m4000": (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MARSEC_M4000_MACHINE_GUN"]})}

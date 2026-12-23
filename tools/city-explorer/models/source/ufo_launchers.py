"""Weapons that open out of the ships' hulls: the roof box of missiles and the
bomb launcher, closed and open. Both carry a piece of the hull as their lid."""

from alien_parts import netted
from ufo_fitting_parts import *

USES = [*SHARED, "alien_parts.py", "equipment_parts.py"]


def edging(p):
    material(f"{p}.edge.hide", 0x2A2412, 0.6, vary=(0x3E3418, 0.5, 0.6), bevel=0)
    return f"{p}.edge.hide"


def missile_box():
    """A hatch lifts a rack of red-tipped missiles clear of a steel tray. Two by
    two tiles, opening toward +x."""
    p, S = "ufo-roof-missile-box", 19.5
    m = ground(p)
    wall, floor, rim = steel(p, "wall.plate", 0x4C4C4C, 0.5, 0.7, 0x606060), steel(p, "plate", 0x8E8E8E), steel(p, "trim", 0xA9A9A9, 0.3, 0.9)
    lid, edge = hull(p), edging(p)
    material(f"{p}.dark", 0x17161A, 0.5, 0.4, bevel=0.1)
    material(f"{p}.tip.paint", 0xC8321A, 0.35, 0.1, bevel=0)
    # The roof the tray sinks into is 3.3 high, and would cover a lower floor.
    m.box((-18.3, -18.3, 3.6), (18.3, 18.3, 5.0), floor, 0.15)
    for s in (-1, 1):
        a, b = sorted((s * S, s * 18.2))
        m.box((a, -S, 0), (b, S, 10.3), wall, 0.18)
        m.box((-18.2, a, 0), (18.2, b, 10.3), wall, 0.18)
        m.box((-15, s * 8 - 0.5, 5.0), (16, s * 8 + 0.5, 5.9), rim, 0.12)
    slope = math.atan2(10.2 * T, 38)
    base, hinge = m.xf.copy(), Matrix.Translation((-19.0, 0, 6.9 * T)) @ Matrix.Rotation(-slope, 4, "Y")
    m.xf = base @ hinge
    # The hatch is a piece of the hull, so it bulges a little both ways.
    n, high = 9, lambda u, t: 1.3 + 1.6 * sin(pi * u / 41) * (1 - 0.5 * t * t) + 0.5 * (1 - t * t)
    us = [41.0 * i / (n - 1) for i in range(n)]
    ts = [-1 + 2 * i / 8 for i in range(9)]
    sheet(m, [[(u, t * 19.8, high(u, t)) for u in us] for t in ts], (0, 0, 1), lid)
    for u, way in ((us[0], -1), (us[-1], 1)):
        patch(m, [(u, t * 19.8, high(u, t)) for t in ts] + [(u, 19.8, 0), (u, -19.8, 0)], (way, 0, 0), edge)
    for t in (-1, 1):
        patch(m, [(u, t * 19.8, high(u, t)) for u in us] + [(us[-1], t * 19.8, 0), (us[0], t * 19.8, 0)], (0, t, 0), edge)
    patch(m, [(0, -19.8, 0), (41, -19.8, 0), (41, 19.8, 0), (0, 19.8, 0)], (0, 0, -1), edge)
    m.box((12, -13.6, -6.6), (38.6, 13.6, -0.05), f"{p}.dark", 0.4)
    for i in range(7):
        for j in range(4):
            m.lathe([(38.5, 0.85), (40.6, 0.0)], f"{p}.tip.paint", axis="x", at=(0, (i - 3) * 3.75, -5.65 + j * 1.55), sides=6, caps=False, flow=1)
    m.xf = base
    for s in (-1, 1):
        foot, head = Vector((-3, s * 15.6, 5.3)), hinge @ Vector((25, s * 15.6, -0.2))
        mid = foot.lerp(head, 0.5)
        rod(m, foot, mid, 0.95, wall, 8)
        rod(m, mid, head, 0.55, rim, 8)
    rod(m, (-18.9, -18.9, 6.9 * T), (-18.9, 18.9, 6.9 * T), 0.9, rim, 8)
    finish(m, 1024, tiles=(2, 2))


def ring(m, x0, x1, r, thick, outer, inner, sides=20):
    """An open band round the cradle's axis."""
    m.lathe([(x0, r - thick), (x0, r - 0.2), (x0 + 0.5, r), (x1 - 0.5, r), (x1, r - 0.2), (x1, r - thick)], outer, axis="x", sides=sides, caps=False, flow=1)
    m.lathe([(x1, r - thick), (x0, r - thick)], inner, axis="x", sides=sides, caps=False, flow=1)


def bomb(m, skin, claw, black):
    """The Disruptor Multi-Bomb of alien_bombs.py, nose toward +x."""
    k, r = 0.1224, 0.1175
    y = lambda px: 58.2 - (px - 173) * k
    turned = lambda rows, mat, **more: m.lathe([(y(a), b * r) for a, b in rows], mat, axis="x", **{"sides": 14, "caps": False, "flow": -1, **more})
    turned([(232, 0), (232, 20), (212, 25)], black)
    turned([(212, 25), (208, 31), (220, 34), (250, 31), (288, 33)], skin)
    turned([(287, 34.5), (301, 34.5)], black)
    turned([(300, 33), (400, 34), (470, 32), (540, 34), (634, 34), (640, 26)], skin)
    turned([(636, 24), (650, 24), (650, 18), (640, 16), (640, 0)], black, sides=10)
    for i in range(4):
        a = (i + 0.5) * TAU / 4
        at = lambda px, q: (y(px), q * r * cos(a), q * r * sin(a))
        m.tube([at(222, 28), at(196, 36), at(180, 27), at(173, 12)], lambda t: 0.9 * (1 - t) + 0.08, claw, sides=5, caps=False)


def launcher(p, state):
    """Four tiles long with the muzzle toward +x. Closed, the scaled cover lies
    over the cradle; open, both tip upward."""
    m = ground(p)
    m.xf = m.xf @ Matrix.Translation((-48, -12, 0))
    metal, bright, black = steel(p, "plate", 0x6E6E6C, 0.45, 0.8, 0x8E8E8C), steel(p, "trim", 0xB9BCC0, 0.25, 1.0, 0xD8DADD), f"{p}.dark"
    material(black, 0x17171A, 0.5, 0.4, bevel=0)
    lid, edge = hull(p, red=0.2), edging(p)
    material(f"{p}.bomb.hide", 0x34501A, 0.42, 0.15, custom=netted(0xC07A22, 0.40, 0.10, 0.35), bevel=0)
    # The frame is a ladder with bolts along both sides.
    for s in (-1, 1):
        a, b = sorted((12 + s * 7.8, 12 + s * 9.4))
        m.box((8, a, 1.2), (88, b, 6.2), metal, 0.15)
        for x in range(13, 88, 10):
            m.lathe([(12 + s * 9.35, 0.75), (12 + s * 9.75, 0.6), (12 + s * 9.75, 0.0)], bright, axis="y", at=(x, 0, 3.7), sides=6, caps=False, flow=s)
    for x in (8.2, 27, 46, 65, 86.2):
        m.box((x, 4.4, 1.6), (x + 1.6, 19.6, 5.8), metal, 0.12)
    opened, tilt = state == "open", 0.27
    base = m.xf.copy()
    at = (7, 15.3 * T) if opened else (4.5, 9.4 * T)
    m.xf = base @ Matrix.Translation((at[0], 12, at[1])) @ Matrix.Rotation(-tilt if opened else 0.0, 4, "Y")
    ring(m, 0, 7, 8.0, 1.1, bright, black)
    ring(m, 33, 39, 7.4, 1.0, bright, black)
    for s in (-1, 1):
        rod(m, (4, s * 6.4, -4.2), (36, s * 6.0, -3.8), 0.8, metal, 6)
    bomb(m, f"{p}.bomb.hide", edge, black)
    m.xf = base

    if opened:
        x0, x1, rows = 0.6, 70, 14
        line, sag, half = lambda u: 21.6 + 16.4 * sin((u + 4) / 74 * pi / 2) ** 1.15, lambda u: 4.6, 10.6
    else:
        fall = lambda u: max(0.0, (u - 46) / 45)
        x0, x1, rows = 3, 91, 17
        line, sag, half = lambda u: 19 - 13.2 * fall(u) ** 1.9 - 1.2 * max(0.0, (14 - u) / 14), lambda u: 5.4 - 3.6 * fall(u), 10.2
    # Rows of scales overlap like shingles; the last row of each is the lower.
    arc = [-1, -0.8, -0.55, -0.28, 0, 0.28, 0.55, 0.8, 1]
    skin = lambda u, t, lift: (u, 12 + t * half, (line(u) - sag(u) * t * t) * T + lift)
    lines = []
    for i in range(rows):
        a, b = lerp(x0, x1, i / rows), lerp(x0, x1, (i + 0.97) / rows)
        lines += [[skin(a, t, 0.55) for t in arc], [skin(b, t, -0.05) for t in arc]]
    for i in range(len(lines) - 1):
        sheet(m, lines[i:i + 2], (0, 0, 1) if i % 2 == 0 else (-1, 0, 0.2), lid, smooth=i % 2 == 0)
    sheet(m, [[skin(lerp(x0, x1, i / 9), t, -1.1) for t in arc] for i in range(10)], (0, 0, -1), edge)
    for u, way in ((x0, -1), (x1, 1)):
        patch(m, [skin(u, t, 0.55 if way < 0 else -0.05) for t in arc] + [skin(u, t, -1.1) for t in arc[::-1]], (way, 0, 0), edge)
    for t in (-1, 1):
        rim = [skin(lerp(x0, x1, (i // 2 + (0.97 if i % 2 else 0)) / rows), t, -0.05 if i % 2 else 0.55) for i in range(2 * rows)]
        strip = [skin(q[0], t, -1.1) for q in rim]
        for q, w, W, Q in zip(rim, strip, strip[1:], rim[1:]):
            patch(m, [q, w, W, Q], (0, t, 0), edge)

    if opened:
        for s in (-1, 1):
            # Legs hold the tail; pistons lift the front band.
            q = lambda x, y, z: (x, 12 + s * y, z * T)
            rod(m, q(14, 8.2, 3.4), q(10, 8.6, 14.6), 0.9, metal, 8)
            rod(m, q(26, 8.2, 3.4), q(34, 8.2, 11.4), 1.1, metal, 8)
            rod(m, q(34, 8.2, 11.4), q(43, 7.8, 20.4), 0.65, bright, 8)
            rod(m, q(43, 7.2, 21.6), q(41, 8.0, 29.4), 0.7, metal, 8)
        # The blast plate curls up in front of the muzzle.
        curl = [(80, 3.7), (84.5, 4.1), (88, 5.4), (91, 7.8), (93.2, 11.4), (94.6, 17.4)]
        sheet(m, [[(x, y, z * T) for y in (3.6, 20.4)] for x, z in curl], (-1, 0, 1), bright)
        sheet(m, [[(x + 0.7, y, z * T - 0.9) for y in (3.6, 20.4)] for x, z in curl], (1, 0, -1), bright)
        for k, y in ((0, 3.6), (1, 20.4)):
            for (x, z), (X, Z) in zip(curl, curl[1:]):
                patch(m, [(x, y, z * T), (X, y, Z * T), (X + 0.7, y, Z * T - 0.9), (x + 0.7, y, z * T - 0.9)], (0, 2 * k - 1, 0), bright)
        for (x, z), way in ((curl[0], (-1, 0, 0)), (curl[-1], (0, 0, 1))):
            patch(m, [(x, 3.6, z * T), (x, 20.4, z * T), (x + 0.7, 20.4, z * T - 0.9), (x + 0.7, 3.6, z * T - 0.9)], way, bright)
    finish(m, 1024, tiles=(4, 1))


MODELS = {
    "ufo-roof-missile-box": (missile_box, prop(
        "53F193 53F194 53F195 53F196 53F197 53F198 53F199 53F200 53F201 53F202 53F203 53F204 53F205 53F206 53F207 53F221 57F180 57F181 57F182 57F183 57F185 57F186 57F191",
        inferred=["the back of the rack"])),
    "ufo-bomb-launcher": (lambda: launcher("ufo-bomb-launcher", "closed"), prop("55F208 55F209 55F210 55F211 55F216 55F217 55F218 55F219 58F220 58F221 58F222", inferred=["the bomb's hidden side"])),
    "ufo-bomb-launcher-open": (lambda: launcher("ufo-bomb-launcher-open", "open"), prop(
        "55F231 55F232 55F233 55F234 55F235 55F236 55F237 55F245 55F246 55F247 55F248 55F249 55F250 55F251 58F223 58F224 58F225 58F226 58F227 58F228 58F229",
        inferred=["the legs on the far side"])),
}

"""Home electrics on the shop floor: televisions (12F103, 12F104, 28F159),
record player (12F102, 12F105), griddle (12F101, 12F106) and heater (12F107,
28F147). The sprites do not say what the smaller ones are."""

from shop_parts import *

USES = ["shop_parts.py"]


def prop(build, name, covers, *inferred):
    def make():
        m = begin(name)
        lid = build(m)
        if lid:
            covered(m, lid)
        else:
            finished(m)

    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}


def covered(m, lid):
    """Bake a model of one group with a clear part, which darkens nothing under it."""
    ob, glass = m.object(), lid.object()
    glass.visible_shadow = False
    bake([ob, glass], 512, occlusion=2.0, margin=3)
    me = ob.data
    mat = me.materials[0]
    mat.name = f"{ink.model}.{ink.group}.paint"
    me.materials.clear()
    me.materials.append(mat)
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))


def solid(m, lo, hi, mat, under=False):
    block(m, lo[0], lo[1], hi[0], hi[1], lo[2], hi[2], mat, under)


def television(louvre):
    """A flat glass screen on a long green cabinet."""
    def build(m):
        green, dark, lip, frame, trim = ink(103, "lacquer"), ink(132, "plastic"), ink(128, "lacquer"), ink(126, "lacquer"), ink(239)
        with stood(m, 0, 5.1):
            solid(m, (-10.8, -5.7, 0), (10.8, 5.6, 0.4), dark)
            solid(m, (-11.4, -6.3, 0.4), (11.4, 6.2, 8.4), green, True)
            solid(m, (-11.7, -6.6, 8.4), (11.7, 6.5, 9.2), lip, True)
            for turn, w, d in ((0, 11.4, 6.2), (180, 11.4, 6.3), (90, 6.2, 11.4), (270, 6.3, 11.4)):
                with stood(m, 0, 0, turn=turn):
                    o = -0.05 if turn in (90, 270) else 0
                    m.f([m.v(p) for p in ((w - 0.3 + o, d + 0.04, 6.4), (0.3 - w, d + 0.04, 6.4), (0.3 - w, d + 0.04, 6.85), (w - 0.3 + o, d + 0.04, 6.85))], ink(107, "lacquer"), False)
            for x in (-10.6, 0.15):
                solid(m, (x, 6.1, 1), (x + 10.45, 6.45, 5.9), green, True)
            for x in (-1.2, 0.8):
                solid(m, (x, 6.4, 3.6), (x + 0.4, 6.8, 4.9), trim, True)
            for x in (-6, 6):
                solid(m, (x - 2.2, -1.5, 9.2), (x + 2.2, 2.1, 9.55), frame)
            top = 14.8 if louvre else 17
            with framed(m, wall((-1, 0), (0, 1), (0, 1.1, 0))):
                # A deep frame, with the glass set back in it.
                outer = [(-11, 9.5 * T), (11, 9.5 * T), (11, 17.85 * T), (-11, 17.85 * T)]
                inner = [(-10.1, 10.1 * T), (10.1, 10.1 * T), (10.1, top * T), (-10.1, top * T)]
                skin(m, [[(u, v, d) for u, v in o] for o, d in ((outer, -1.6), (outer, 0), (inner, 0), (inner, -0.35))], lambda i: trim if i == 2 else frame, smooth=False, caps=(True, False))
                m.f([m.v((u, v, -0.35)) for u, v in inner], ink(98), False)
                hill = [(-10, 11.6), (-2, 13), (3.5, 13.7), (7, 13.4), (10, 12.4)] if louvre else [(-10, 12.9), (-4, 12.5), (1, 13.4), (5, 13), (7.5, 13.9), (10, 12.8)]
                m.f([m.v((u, v * T, -0.28)) for u, v in [(-10, 10.2), (10, 10.2), *hill[::-1]]], ink(226 if louvre else 102), False)
                for i in range(3 if louvre else 0):
                    plate(m, [(-10.2, (15.4 + i * 0.75) * T), (10.2, (15.4 + i * 0.75) * T), (10.2, (15.8 + i * 0.75) * T), (-10.2, (15.8 + i * 0.75) * T)], 0, 0.4, trim, back=False)
            for i in range(4):
                solid(m, (-7, -0.75, 12 + i), (7, -0.45, 12.35 + i), dark, True)
    return build


def record_player(m):
    """The player of the shop tables, under a clear lid set in its rim, as in the sprite."""
    with stood(m, 2.2, 5):
        player(m)
    lid = Mesh("lid")
    lid.xf, lid.mirror = m.xf.copy(), m.mirror
    glass = material(f"{ink.model}.lid.glass", INKS[98], 0.08, alpha=0.32, bevel=0).name
    with stood(lid, 2.2, 5):
        block(lid, -6.15, -5.95, 6.15, 5.95, 5.9, 6.2, glass)
    return lid


def griddle(m):
    """A sloped worktop with four bars in a lit tray, and controls on the low side."""
    w, d, z = 6.4, 6.7, lambda y: 8.1 - y * 0.2
    case, shell, rim = ink(241), ink(14, "lacquer"), ink(98)
    flat = lambda e, h: oblong(e - w, e - d, w - e, d - e, h)
    sloped = lambda e, o: [(x, y, z(y) + o) for x, y, _ in flat(e, 0)]
    with stood(m, 1.8, 4.8):
        solid(m, (0.5 - w, 0.5 - d, 0), (w - 0.5, d - 0.5, 0.5), ink(244))
        skin(m, [flat(0.15, 0.5), flat(0.15, 5), flat(0, 5), sloped(0, -0.2), sloped(0.2, 0), sloped(1.3, 0.12), sloped(1.5, -0.8)],
             lambda i: case if i == 0 else rim if i in (3, 4) else shell, smooth=False, caps=(True, False))
        m.f([m.v(p) for p in sloped(1.5, -0.8)], ink(243), False)
        for i in range(4):
            x = -3.6 + i * 2.4
            bar(m, [(x, -5.1, z(-5.1) - 0.35), (x, 5.1, z(5.1) - 0.35)], 0.72, ink(236 if i % 2 else 226), 8)
        for i in range(6):
            solid(m, (-5.4 + i * 1.15, d - 0.2, 1), (-4.8 + i * 1.15, d + 0.1, 4.3), ink(244), True)
        for h in (1.6, 2.8, 4):
            with framed(m, wall((-1, 0), (0, 1), (3.6, d - 0.15, h))):
                turned(m, [(0.62, 0), (0.55, 0.5), (0, 0.55)], ink(234), 8)


def heater(m):
    """An upright cabinet whose raked front is glass over five dark rods."""
    w, back, foot, top, base = 6.1, -3.9, 3.9, 13.6, 4.2
    y = lambda q: foot - 0.2 - (q - base) / (top - base) * 5.6
    shell, rim = ink(14, "lacquer"), ink(98)
    with stood(m, 4.2, 7.4):
        solid(m, (-w, back, 0), (w, foot, base), ink(83, "lacquer"))
        ring = lambda q: oblong(0.3 - w, back + 0.2, w - 0.3, y(q), q)
        skin(m, [ring(base), ring(top)], shell, smooth=False, caps=(False, True))
        # The raked front as a frame of its own: across, up the slope and out.
        up = Vector((0, y(top) - y(base), (top - base) * T))
        high, up = up.length, up.normalized()
        out = Vector((-1, 0, 0)).cross(up)
        rake = Matrix(((-1, up.x, out.x, 0), (0, up.y, out.y, y(base)), (0, up.z, out.z, 0), (0, 0, 0, 1)))
        with framed(m, Matrix.Translation((0, 0, base)) @ TRUE), framed(m, rake):
            quad = lambda e, d: [(e - 5.8, e, d), (5.8 - e, e, d), (5.8 - e, high - e, d), (e - 5.8, high - e, d)]
            skin(m, [quad(0, -0.1), quad(0, 0.55), quad(0.95, 0.55), quad(0.95, 0.08)], rim, smooth=False, caps=(False, False))
            m.f([m.v(p) for p in quad(0.95, 0.08)], ink(243), False)
            for i in range(5):
                x = -3.7 + i * 1.85
                m.tube([(x, 1.1, 0.4), (x, high - 1.1, 0.4)], 0.55, ink(226 if i % 2 else 239), sides=7, caps=False)
        for i in range(4):
            solid(m, (-4, back - 0.12, 1 + i * 0.7), (4, back + 0.1, 1.3 + i * 0.7), ink(244), True)


MODELS = {
    "shop-television": prop(television(False), "shop-television", ["12F103", "28F159"], "back", "stains of the slum set are left out"),
    "shop-television-louvred": prop(television(True), "shop-television-louvred", ["12F104"], "back"),
    "shop-record-player": prop(record_player, "shop-record-player", ["12F102", "12F105"], "what it is", "back"),
    "sloped-shop-griddle": prop(griddle, "sloped-shop-griddle", ["12F101", "12F106"], "what it is", "back"),
    "slanted-shop-heater": prop(heater, "slanted-shop-heater", ["12F107", "28F147"], "what it is", "back"),
}

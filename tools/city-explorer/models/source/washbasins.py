"""Tiled washbasins in the colours of eight tilesets, basins on a column and
the sink unit of the blue kitchen."""

import sanitary_parts
from sanitary_parts import *

USES = sanitary_parts.USES


def bowl_top(m, top, bowl, w, d, h, inner, floor, drain, at=(0, 0), thick=1.7, radius=0.5, steps=2):
    """A counter with a sunken bowl in one skin, so the hole is real."""
    iw, idp, r = inner
    ring = lambda i, z: outline(iw - i, idp - i, max(0.6, r - i * 0.4), z, steps, at)
    edge = lambda i, z: outline(w - i, d - i, radius, z, steps)
    skin(m, [(edge(0.1, h - thick), top), (edge(0, h - 0.4), top), (edge(0.35, h), top),
             (ring(-0.35, h), top), (ring(-0.35, h), bowl), (ring(0.2, h - 0.5), bowl), (ring(1.0, h - floor * 0.78), bowl), (ring(2.3, h - floor), bowl)])
    m.lathe([(h - floor - 0.02, 0.95), (h - floor + 0.14, 0.8)], drain, axis="z", at=(at[0], at[1], 0), sides=7)


def tiled(name, tile, tone, grout, counter, basin, chrome=0xB6B6B6, soap=None, towel=None):
    def build():
        look = Home(name)
        wall = look.new("tile.paint", tile, 0.22, custom=tiles(3.2, 7.8, tone, grout), bevel=0)
        metal = look.new("tap.trim", chrome, 0.24, 0.7, bevel=0.06)
        m = Mesh("basin")
        w, d, h = 11.75, 7.75, 14.6
        # The walls are open above and below, under the counter.
        skin(m, [(outline(w - 0.1, d - 0.1, 0.15, 0, 1), wall), (outline(w - 0.1, d - 0.1, 0.15, h - 1.5, 1), wall)], close=False)
        bowl_top(m, look.new("counter.paint", counter, 0.2), look.new("bowl.paint", basin, 0.12), 12, 8, h, (8.1, 5.0, 1.7), 3.9, metal, (0, -0.9))
        mixer(m, metal, (0, 5.9, h))
        if soap:
            m.lathe([(h, 1.2), (h + 0.5, 0.45), (h + 1.7, 0.45), (h + 2.0, 1.15)], metal, axis="z", at=(-9.2, 5.6, 0), sides=6, caps=False)
            m.ball((-9.2, 5.6, h + 3.3), 1.75, look.new("soap.paint", soap, 0.15, bevel=0), sides=8, rings=5)
        if towel:
            cloth = look.new("towel.suit", towel[0], 0.85, custom=stripe(towel[1]), bevel=0)
            m.tube([(-5.6, -d - 0.6, 10.4), (5.6, -d - 0.6, 10.4)], 0.28, metal, sides=4)
            wave = lambda x, z: -d - 0.75 - 0.18 * sin(x * 1.7) * (10.6 - z) / 9
            rows = [(-4.8 + i * 9.6 / 6) for i in range(7)]
            m.grid([[m.v((x, wave(x, z) + k, z)) for x in rows] for z, k in ((1.9, 0), (6.2, 0), (10.3, 0), (10.8, 0.3), (10.3, 0.7))], cloth)
            for s in (0, 6):
                ids = [m.v((rows[s], wave(rows[s], z), z)) for z in (1.9, 6.2, 10.3)] + [m.v((rows[s], -d, z)) for z in (10.3, 1.9)]
                m.f(ids[::-1] if s else ids, cloth, False)
        finish(m.object())
    return build


def stripe(color):
    def make(n, c, r):
        z = split(n)[2]
        k = n.math("MAXIMUM", between(n, z, 5.0, 7.2), between(n, z, 2.6, 3.1))
        return n.mix(k, c, rgb(color)), r, (n.noise(6, 2), 0.05)
    return make


def pedestal(name, column, white, tap, broken=False):
    def build():
        look = Home(name)
        glaze = look.new("bowl.paint", white, 0.16)
        metal = look.new("tap.trim", tap, 0.25, 0.7 if not broken else 0.4, bevel=0.06)
        m = Mesh("basin")
        m.lathe([(0, 3.45), (0.8, 3.35), (3.0, 2.75), (8.0, 2.7), (11.6, 3.6)], look.new("column.paint", column, 0.2), axis="z", sides=12, caps=False)
        n = 20 if broken else 16
        dent = [0, 0, 1.9, 3.1, 1.6, 0, 0, 0, 0, 0, 1.1, 2.6, 0.8, 0, 0, 0, 0, 0, 0, 0]

        def ring(r, z, fixed=False):
            points = []
            for i in range(n):
                a = i * TAU / n
                s = sin(a)
                cut = dent[(i + 9) % n] * smoothstep(12, 16.4, z) if broken and not fixed else 0
                points.append((1.08 * r * cos(a), (0.88 if s > 0 else 1) * r * s, z - cut))
            return points

        skin(m, [(ring(3.2, 10.9), glaze), (ring(5.4, 12.9), glaze), (ring(6.6, 15.8), glaze), (ring(6.2, 16.5), glaze),
                 (ring(5.6, 16.0), glaze), (ring(4.3, 13.6), glaze), (ring(0.9, 12.5, True), glaze)])
        m.lathe([(12.45, 0.85), (12.65, 0.7)], metal, axis="z", sides=6)
        # A shelf at the back carries the taps.
        m.box((-3.7, 3.9, 14.7), (3.7, 6.6, 16.6), glaze, 0.45)
        if broken:
            m.tube([(0.6, 5.4, 16.4), (0.6, 5.2, 18.6), (1.1, 4.4, 19.9), (1.8, 3.2, 19.6)], 0.45, metal, sides=6)
        else:
            for x in (-2.4, 2.4):
                pillar_tap(m, metal, (x, 5.4, 16.5), -90, 0.72)
        finish(m.object())
    return build


def sink_unit(name, shelf):
    def build():
        look = Home(name)
        blue = look.new("case.paint", 0x8AAEDB, 0.3)
        white = look.new("top.paint", 0xEFEFEF, 0.16)
        inside = look.new("shelf.paint", shelf, 0.45, bevel=0)
        w, d, h = 8, 7.5, 16
        m = Mesh("sink")
        # The sides, the back and the front frame; the two shelves are real openings.
        xs = (-w, 1 - w, w - 1, w)
        m.f([m.v(p) for p in ((-w, d, 0), (-w, -d, 0), (-w, -d, h - 1.4), (-w, d, h - 1.4))], blue, False)
        m.f([m.v(p) for p in ((w, -d, 0), (w, d, 0), (w, d, h - 1.4), (w, -d, h - 1.4))], blue, False)
        pane(m, blue, -w, w, 0, h - 1.4, d, back=True)
        for a, b in ((0, 1), (2, 3)):
            pane(m, blue, xs[a], xs[b], 0, h - 1.4, -d)
        for z0, z1 in ((0, 1.7), (6.4, 7.7), (11.6, h - 1.4)):
            pane(m, blue, xs[1], xs[2], z0, z1, -d)
        x0, x1, back = xs[1], xs[2], d - 1
        for z0, z1 in ((1.7, 6.4), (7.7, 11.6)):
            quad = lambda *p: m.f([m.v(q) for q in p], inside, False)
            pane(m, inside, x0, x1, z0, z1, back)
            quad((x0, -d, z0), (x1, -d, z0), (x1, back, z0), (x0, back, z0))
            quad((x0, back, z1), (x1, back, z1), (x1, -d, z1), (x0, -d, z1))
            quad((x0, -d, z0), (x0, back, z0), (x0, back, z1), (x0, -d, z1))
            quad((x1, back, z0), (x1, -d, z0), (x1, -d, z1), (x1, back, z1))
        tap = look.new("tap.trim", 0xA4B4D6, 0.22, 0.7, bevel=0.06)
        bowl_top(m, white, white, w + 0.25, d + 0.25, h, (5.8, 4.5, 1.5), 3.6, tap, (0, -1.3), steps=1)
        mixer(m, tap, (0, 5.6, h), 1.15)
        finish(m.object())
    return build


MODELS = {
    "white-tiled-basin": prop(tiled("white-tiled-basin", 0xEFEFEF, 0xE0E2E4, 0xA6A6A6, 0xEFEFEF, 0xBCD2C6, soap=0x929A61), "12F60", "back"),
    "sewer-tiled-basin": prop(tiled("sewer-tiled-basin", 0xAEB4B0, 0x9A9C98, 0x6A625C, 0x967159, 0x8E9294), "19F58 19F59", "back", "surface without its dirt"),
    "rose-tiled-basin": prop(tiled("rose-tiled-basin", 0xDBC7B6, 0xCDC0A4, 0xA69A86, 0xDBC7B6, 0xE7EFF7, soap=0xBE8651, towel=(0x9E180C, 0x2C4A24)), "21F22", "back", "red panel, taken for a towel"),
    "sand-tiled-basin": prop(tiled("sand-tiled-basin", 0xDBB68E, 0xE0C294, 0xB89468, 0xE7E3B6, 0xEFEFEF, soap=0xA67961, towel=(0xCB1C0C, 0x924134)), "22F58 22F59", "back", "red panel, taken for a towel"),
    "slate-tiled-basin": prop(tiled("slate-tiled-basin", 0xC7CBC7, 0x8A9AA2, 0x717986, 0x758ECF, 0xEFEFEF, soap=0xDBB68E), "27F29", "back"),
    "slum-tiled-basin": prop(tiled("slum-tiled-basin", 0xC0AC94, 0xAA9A86, 0x7A6A58, 0x5C5C30, 0x7C8284, chrome=0xA2AEAE), "28F92 28F93", "back", "surface without its dirt"),
    "scrap-tiled-basin": prop(tiled("scrap-tiled-basin", 0xCFBAA6, 0xB8A696, 0x8A6A54, 0x967159, 0x929698), "33F110 33F111", "back", "surface without its dirt"),
    "peach-tiled-basin": prop(tiled("peach-tiled-basin", 0xE6BA90, 0xC4C08E, 0xB0966C, 0xDCDC9E, 0xEFEFEF, soap=0xC98A4C, towel=(0x9E180C, 0x3A2014)), "35F15", "back", "red panel, taken for a towel"),
    "pedestal-basin": prop(pedestal("pedestal-basin", 0x8AAEDB, 0xEFEFEF, 0xB8C0C0), "14F60 15F113", "back"),
    "broken-pedestal-basin": prop(pedestal("broken-pedestal-basin", 0xDBB68E, 0xA6A69E, 0xA67961, broken=True), "28F196", "back", "shape of the chips", "surface without its dirt"),
    # The sprites that face the other way show dark shelves.
    "blue-sink-unit": prop(sink_unit("blue-sink-unit", 0xC3DBEB), "14F56 15F123", "back"),
    "blue-sink-unit-dark": prop(sink_unit("blue-sink-unit-dark", 0x2E3236), "14F57 15F124", "back"),
}

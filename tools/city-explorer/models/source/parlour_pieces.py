"""Single small pieces: a cocktail table, a lamp on a bent table, a filing
drawer, a lamp under a glass dome and a stoppered jar."""

from small_room_parts import *


def cocktail():
    look = Look("cocktail-table")
    black = look.new("top.paint", 0x1E1E20, 0.14, bevel=0)
    gilt = look.new("edge.trim", 0xA5803E, 0.25, 0.9, bevel=0)
    chrome = look.new("frame.trim", 0xC2C4C8, 0.18, 1.0, bevel=0)
    dark = look.new("inside.dark", 0x141414, 0.5, bevel=0)
    m = Mesh("table")
    m.lathe([(16.4, 7.2), (16.4, 7.7, gilt), (16.8, 8.0, gilt), (17.6, 8.0, gilt), (18.0, 7.7, gilt), (18.0, 7.3, gilt), (17.95, 7.3), (17.95, 2.0)], black, axis="z", sides=24)
    # One bent bar: both posts stand at the back, the foot loops round in front.
    half = [(3.4, 3.6, 16.6), (3.4, 3.6, 2.6), (3.4, 3.2, 1.2), (3.4, 2.3, .6), (3.4, -1.6, .6), (2.7, -3.1, .6), (1.3, -3.9, .6)]
    m.tube(half + [(-x, y, z) for x, y, z in half[::-1]], 0.5, chrome, sides=8)
    m.lathe([(17.9, 2.7), (18.4, 2.95), (22.2, 2.95), (22.2, 3.3, gilt), (22.9, 3.4, gilt), (23.4, 3.1, gilt), (23.2, 2.7, dark), (19.6, 2.5, dark)], chrome, axis="z", sides=16)
    finish(m)


def reading_lamp():
    look = Look("pink-lamp-table")
    pink = lacquer(look, "sheet.paint", 0xD66FB0, 0.22)
    inner = look.new("inside.paint", 0xA8108E, 0.3, bevel=0)
    chrome = look.new("foot.trim", 0xD6D6DA, 0.2, 0.8, bevel=0)
    black = look.new("stem.dark", 0x1A1A1C, 0.4, bevel=0)
    blue = look.new("shade.paint", 0x789FD6, 0.2, bevel=0)
    liner = look.new("liner.paint", 0xC4884C, 0.4, bevel=0)
    bulb = look.new("bulb.paint", 0xF2EEDC, 0.2, bevel=0)
    m = Mesh("table")
    # A sheet bent into a C that opens towards +X, with a darker inside.
    arc = lambda cx, cz, r, a, b: [(cx + r * cos(t), cz + r * sin(t)) for t in [math.radians(lerp(a, b, i / 3)) for i in range(4)]]
    outer = [(5.75, 13.1)] + arc(-4.75, 12.1, 1.0, 90, 180) + arc(-4.75, 1.0, 1.0, 180, 270) + [(5.75, 0)]
    hollow = [(5.75, 1.6), (-4.05, 1.6), (-4.05, 11.5), (5.75, 11.5)]
    m.prism(outer + hollow, -5.5, 5.5, pink, axis="y", bevel=0.12)
    m.box((-4.0, -5.3, 1.55), (5.6, 5.3, 1.68), inner, 0.02)
    m.box((-4.0, -5.3, 11.42), (5.6, 5.3, 11.54), inner, 0.02)
    m.box((-4.1, -5.3, 1.7), (-3.97, 5.3, 11.4), inner, 0.02)
    m.lathe([(13.0, 2.4), (13.5, 2.5), (14.2, 2.0), (14.7, 0.9)], chrome, axis="z", at=(1.2, 1.8, 0), sides=16)
    m.tube([(1.2, 1.8, 14.3), (1.1, 1.7, 16.2), (.2, .9, 18.6), (-1.2, -.4, 19.8), (-1.6, -.8, 20.8)], 0.62, black, sides=8)
    # The shade lies on its side and opens towards +X.
    with moved(m, (-1.6, -1.0, 24.0), (104, "Z")):
        m.lathe([(5.6, 0.6), (5.4, 2.1), (4.4, 3.8), (2.6, 4.8), (0, 5.2), (-4.2, 5.2), (-4.45, 4.95, liner), (-4.1, 4.7, liner), (0, 4.6, liner), (3.2, 3.0, liner)], blue, sides=16, flow=-1)
        m.ball((0, -0.8, 0), 1.8, bulb, sides=10, rings=6)
        m.tube([(0, 3.4, 0), (0, 0.8, 0)], 0.7, black, sides=8)
    finish(m)


def filing_drawer():
    look = Look("filing-drawer")
    green = lacquer(look, "case.paint", 0x3D8069, 0.35, bevel=0.3)
    pale = lacquer(look, "front.paint", 0xB4B8B8, 0.4)
    shade = look.new("plinth.dark", 0x2A2E2C, 0.6, bevel=0)
    steel = look.new("handle.trim", 0xB4B8BA, 0.25, 0.9, bevel=0)
    card = look.new("label.paint", 0xE4E2D6, 0.6, bevel=0)
    ink = look.new("ink.dark", 0x3A3C3E, 0.7, bevel=0)
    m = Mesh("drawer")
    m.box((-6.8, -6.6, 0), (6.8, 6.7, 1.2), shade, 0.05)
    # The front edge of the lid slopes down to the drawer.
    m.prism([(-7.05, 0.8), (6.9, 0.8), (6.9, 12.6), (6.2, 13.3), (-6.0, 13.3), (-7.05, 12.3)], -7.3, 7.3, green, axis="x", bevel=0.3)
    m.box((-6.6, -7.45, 1.6), (6.6, -6.9, 11.6), pale, 0.2)
    # A card in a steel holder with two typed lines, over a bent handle.
    m.box((-2.25, -7.65, 7.8), (2.25, -7.4, 10.1), steel, 0.08)
    m.box((-1.9, -7.72, 8.15), (1.9, -7.6, 9.75), card, 0)
    for right, z in ((1.35, 9.15), (0.55, 8.55)):
        m.box((-1.5, -7.76, z), (right, -7.7, z + 0.24), ink, 0)
    for x in (-2.35, 2.35):
        m.box((x - 0.5, -7.65, 4.7), (x + 0.5, -7.4, 6.0), steel, 0.08)
    m.tube([(-2.35, -7.5, 5.35), (-2.35, -8.1, 5.35), (-2.0, -8.35, 5.35), (2.0, -8.35, 5.35), (2.35, -8.1, 5.35), (2.35, -7.5, 5.35)], 0.27, steel, sides=8)
    finish(m)


def domed_lamp():
    look = Look("domed-lamp")
    wood = lacquer(look, "post.paint", 0x966E58, 0.45, custom=grain(0x6E4C3A, 2))
    dark = look.new("core.dark", 0x282020, 0.6, bevel=0)
    strip = look.new("strip.paint", 0x2861D3, 0.25, bevel=0)
    rim = look.new("rim.trim", 0x4A62B4, 0.25, 0.2, bevel=0)
    globe = look.new("globe.visor", 0x277678, 0.15, vary=(0x1D5F5C, 0.35, 0.6), bevel=0)
    cap = look.new("cap.paint", 0x456DCF, 0.2, bevel=0)
    glass = look.glass("dome", 0x82CBFF, 0.18)
    m = Mesh("lamp")
    m.box((-5, -5, 0.3), (5, 5, 13.7), dark, 0.05)
    # Each corner is a bundle of three square posts.
    for a in (-1, 1):
        for b in (-1, 1):
            for x, y, w, top in ((5.3, 5.3, 2.0, 14.2), (3.7, 6.0, 1.0, 13.9), (6.0, 3.7, 1.0, 13.9)):
                m.box((a * x - w, b * y - w, 0), (a * x + w, b * y + w, top), wood, 0.2)
    for s in (-1, 1):
        m.box((-0.7, s * 5.15 - 0.3, 0.5), (0.7, s * 5.15 + 0.3, 13.4), strip, 0.08)
        m.box((s * 5.15 - 0.3, -0.7, 0.5), (s * 5.15 + 0.3, 0.7, 13.4), strip, 0.08)
    m.lathe([(13.6, 6.8), (14.6, 6.95), (15.0, 6.7), (15.0, 6.3), (14.4, 6.1), (14.3, 1.0)], rim, axis="z", sides=24)
    m.lathe([(14.2, 5.0), (17.6, 5.2), (19.4, 4.9), (21.0, 4.0), (22.1, 2.5), (22.5, 0.8)], globe, axis="z", sides=20)
    m.lathe([(27.75, 3.55), (28.45, 2.6), (28.9, 1.4), (29.05, 0.5)], cap, axis="z", sides=20)
    # The maps draw this clear. It does not darken the globe inside it.
    dome = Mesh("dome")
    arc = [(22.4 + 6.45 * sin(t), 6.45 * cos(t)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.02)]
    dome.lathe([(14.7, 6.45), *arc], glass, axis="z", sides=32, caps=False)
    cover = dome.object()
    cover.visible_shadow = False
    bpy.context.scene.cycles.samples = 64
    bake([m.object(), cover], 512, occlusion=3.0, margin=14)


def jar():
    look = Look("stoppered-jar")
    brown = look.new("jar.paint", 0x7E6240, 0.16, vary=(0x5E4428, 0.5, 0.5), bevel=0)
    stopper = look.new("stopper.paint", 0x17504F, 0.3, bevel=0)
    m = Mesh("jar")
    m.lathe(tall([(3, 0), (3.9, .3), (4.25, .85), (3.9, 1.45), (2.7, 2), (1.95, 2.5), (1.85, 3.6)]), brown, axis="z", sides=20)
    m.lathe(tall([(1.9, 3.55), (2.4, 3.75), (2.5, 4.2), (2.3, 4.8), (1.5, 5.05)]), stopper, axis="z", sides=16)
    finish(m)


MODELS = {
    "cocktail-table": entry(cocktail, ["06F101"], "metal vessel: read as an ice bucket", "underside"),
    "pink-lamp-table": entry(reading_lamp, ["06F6"], "far sides", "bulb"),
    "filing-drawer": entry(filing_drawer, ["11F69"], "back", "handle and label: the sprite shows only a small round mark"),
    "domed-lamp": entry(domed_lamp, ["15F246", "21F162"], "far sides", "underside"),
    "stoppered-jar": entry(jar, ["04F17"], "underside"),
}

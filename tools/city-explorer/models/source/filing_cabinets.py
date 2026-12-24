"""Filing cabinets: three steel units stacked on a dark core, in green and blue. The
chamfer round each lid is paler than the paint, for the bright line in the sprites.
The leaning copies only just fit their tiles, so nothing may stand farther out in
front than the pulls."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
UNITS = (.7, 6.45, 12.2)


def sheet(x, back, front, z):
    return [(-x, back, z), (x, back, z), (x, front, z), (-x, front, z)]


def panel(m, wide, low, high, steps, mat):
    """A plate on the front. Each step is how far out it stands and how much smaller it is."""
    m.loft([[(-wide + i, y, low + i / T), (wide - i, y, low + i / T), (wide - i, y, high - i / T), (-wide + i, y, high - i / T)] for y, i in steps],
           mat, caps=(False, True))


def cabinet(name, paint, pale, dark):
    def build():
        body, lid, front, core, steel, card, ink = (f"{name}.{part}" for part in (
            "body.paint", "lid.paint", "front.paint", "core.dark", "pull.trim", "card.suit", "ink.dark"))
        material(body, paint, .42, .1, vary=(dark, .12, .25), bevel=.1)
        material(lid, pale, .36, .1, bevel=.06)
        material(front, 0xDEE1E2, .45, 0, vary=(0xCDD1D2, .12, .3), bevel=.12)
        material(core, 0x2C302E, .7, bevel=0)
        material(steel, 0xB4B8BC, .28, .9, bevel=.04)
        material(card, 0xE8E4D4, .8, bevel=0)
        material(ink, 0x3A3C40, .8, bevel=0)
        m = Garden(name)
        m.loft([sheet(5.9, -5.8, 5.7, z) for z in (0, 17)], core, caps=(False, False))
        for z in UNITS:
            coat = lambda k, i: lid if k == 3 else body
            m.loft([sheet(6.3, -6.1, 6.1, z), sheet(6.3, -6.1, 6.1, z + 4.75), sheet(6.45, -6.24, 6.33, z + 4.85),
                    sheet(6.45, -6.24, 6.33, z + 5.3), sheet(6.12, -5.92, 6, z + 5.5)], coat, caps=(True, False))
            m.face(sheet(6.12, -5.92, 6, z + 5.5), (0, 0, z), body)
            panel(m, 5.6, z + .45, z + 4.45, [(6, 0), (6.5, 0), (6.68, .2)], front)
            # A card in a steel holder, above a bent pull on two plates.
            panel(m, 1.85, z + 2.95, z + 3.95, [(6.6, 0), (6.84, 0), (6.88, .06)], steel)
            panel(m, 1.5, z + 3.12, z + 3.78, [(6.8, 0), (6.91, 0)], card)
            for right, up in ((1.1, 3.52), (.4, 3.3)):
                m.face([(-1.2, 6.93, z + up), (right, 6.93, z + up), (right, 6.93, z + up + .09), (-1.2, 6.93, z + up + .09)], (0, 0, z + up), ink)
            m.rod([(-1.9, 6.6, z + 1.95), (-1.9, 7.02, z + 1.92), (-1.65, 7.12, z + 1.9), (1.65, 7.12, z + 1.9), (1.9, 7.02, z + 1.92), (1.9, 6.6, z + 1.95)], .22, steel, caps=False)
            for x in (-1.9, 1.9):
                m.block((x - .45, 6.6, z + 1.65), (x + .45, 6.78, z + 2.25), steel, 0)
        # One lock secures the whole stack.
        m.rod([(4.4, 6.6, 15.75), (4.4, 6.95, 15.75)], .42, steel, sides=10)
        m.face([(4.32, 6.97, 15.6), (4.48, 6.97, 15.6), (4.48, 6.97, 15.9), (4.32, 6.97, 15.9)], (4.4, 0, 15.75), ink)
        finish(m, 512, 3.0)
    return build


GREEN = "01F146 01F147 01F148 01F149 02F51 02F52 02F53 06F80 06F81 06F172 06F173 06F174 06F175 07F100 10F120"
BLUE = "08F158 08F159 08F160 08F161"
MODELS = {
    "filing-cabinet": prop(cabinet("filing-cabinet", 0x3C8E74, 0x52BEA6, 0x317A63), GREEN.split(), inferred=["back", "card", "lock"]),
    "filing-cabinet-blue": prop(cabinet("filing-cabinet-blue", 0x486BAA, 0x7CA6DA, 0x3B5991), BLUE.split(), inferred=["back", "card", "lock"]),
}

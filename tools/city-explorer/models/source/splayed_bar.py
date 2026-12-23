"""Blue-topped bar tables on wooden bases that splay toward the outer side.

The corner tables stand free: the sprites leave a gap on both sides of them."""

from counter_parts import *

USES = ["counter_parts.py"]
UNDER = 8.4
BANDS = [(0.35, UNDER), (0, UNDER + 0.2), (0, UNDER + 0.65), (0, UNDER + 1.05), (0, UNDER + 1.6), (0.25, UNDER + 1.8)]


def table(name, shape, color, plank, shade):
    look = Look(name)
    top = look("top.paint", color, 0.28)
    low, high, strip = look("low.paint", 0x82CBFF, 0.34), look("high.paint", 0x8AAEDB, 0.34), look("strip.paint", 0x4D8ADB, 0.36)
    inlay = look("inlay.paint", plank, 0.45)
    wood = look.wood("wood", plank, shade, pitch=0.9, amount=0.6, sway=0.8)
    m = Prop(name, joins="we" if shape == "run" else "")
    lid = dict(box=(-12, -6, 12, 6), free="ns") if shape == "run" else dict(box=(-6, -6, 6, 6), round="nw", r=9, steps=8)
    m.loft([[(*p, z) for p in outline(inset=d, **lid)] for d, z in BANDS], lambda j, i: (low, low, inlay, high, high)[i], (wood, top))
    if shape == "run":
        slab = lambda x, X, out, mat: m.extrude([(-9 - out, 0), (4 + out, 0), (4 + out, UNDER + 0.1), (-4.8 - out, UNDER + 0.1)], "x", x, X, mat, bevel=0.12)
        slab(-8.5, 8.5, 0, wood)
        for x in (-7.2, 5.9):
            slab(x, x + 1.3, 0.25, strip)
    else:
        # Both ridges on the diagonal carry a blue strip.
        ring = lambda a, b, z: [(x, y, z) for x, y in ((a, a + 0.9), (a + 0.9, a), (3.6, b), (3.6, 2.8), (2.8, 3.6), (b, 3.6))]
        m.loft([ring(-7, -5.2, 0), ring(-3, -3.4, UNDER + 0.1)], lambda j, i: strip if j in (0, 3) else wood, wood)
    m.finish()


MODELS = {}
for kind, colors, tags in (
    ("splayed-bar", (0x456DCF, 0xBE8651, 0x9C6838), ("12F43 12F45 12F47 12F48", "12F42 12F44 12F46 12F49")),
    ("splayed-bar-golden", (0x4C79CB, 0xB77E32, 0x9A6428), ("35F2 35F4 35F6 35F7", "35F1 35F3 35F5 35F8")),
):
    for shape, covers in zip(("run", "corner"), tags):
        name = f"{kind}-{shape}"
        MODELS[name] = entry(lambda name=name, shape=shape, colors=colors: table(name, shape, *colors), covers)

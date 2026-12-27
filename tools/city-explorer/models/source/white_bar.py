"""A half-tile-deep white bar with a dark top.

A chrome foot rail runs in the recess along its front, and quarter-round corners
end or turn a run. The back lies on the tile's edge."""

from counter_parts import *

USES = ["counter_parts.py"]


def bar(name, shape, white, black, rim):
    look = Look(name)
    body, recess = look("body.paint", white, 0.3), look("recess.dark", 0x515555, 0.7)
    top, edge, rail = look("top.paint", black, 0.26), look("edge.paint", rim, 0.3), look.chrome(color=0x969696)
    m = Prop(name, joins="es" if shape == "corner" else "wes")
    # The front faces north, or north-west round a corner.
    path = [((x, 0), (0, -1), (x, 12), (0, 1)) for x in (-12, 12)]
    if shape == "corner":
        path = []
        for a in [pi * (1 + i / 16) for i in range(9)]:
            o = (cos(a), sin(a))
            path.append(((12 + 12 * o[0], 12 + 12 * o[1]), o, (12, 12), (-o[0], -o[1])))
    m.loft(section(path, [(0, 0, 1), (-0.4, 0), (-0.4, 0.95), (-1.5, 0.95), (-1.5, 2.85), (-0.4, 2.85), (-0.4, 9.5), (0, 9.5, 1)]),
           lambda j, i: recess if j in (2, 3, 4) else body, body)
    m.loft(section(path, [(0, 9.4, 1), (0, 9.4), (0, 10.1), (0, 10.1, 1)]), lambda j, i: top if j == 2 else edge, edge, bevel=0.18)
    m.rod([((p[0] - 0.75 * o[0], p[1] - 0.75 * o[1], 1.9), o) for p, o, *_ in path], 0.35, rail)
    if shape == "drinks":
        bottle = look("bottle.glass", 0x4D8ADB, 0.12, alpha=0.8)
        glass = look("tumbler.glass", 0xC3DBEB, 0.08, alpha=0.6)
        for at in ((2.4, 4), (-0.4, 2.2)):
            m.turned(at, [(0.8, 10.12), (0.9, 10.25), (0.9, 12.1), (0.35, 12.8), (0.35, 13.4), (0.45, 13.4), (0.45, 13.6)], bottle, 10)
        m.turned((5.2, 2.4), [(0.5, 10.12), (0.72, 11.3), (0.6, 11.3), (0.42, 10.3)], glass, 10)
    m.finish()


SETS = {"white-bar": (0xD7D7DB, 0x414141, 0x515555), "pale-bar": (0xDFDFDF, 0x4D4D4D, 0x515555)}
TAGS = {
    "white-bar": {"run": "06F185 06F186 06F187 06F188", "corner": "06F189 06F190 06F191 06F192"},
    "pale-bar": {"run": "15F45 15F46 15F47 15F48", "corner": "15F49 15F50 15F51 15F52", "drinks": "15F57"},
}
MODELS = {f"{kind}-{shape}": entry(lambda name=f"{kind}-{shape}", shape=shape, colors=SETS[kind]: bar(name, shape, *colors), covers)
          for kind, shapes in TAGS.items() for shape, covers in shapes.items()}

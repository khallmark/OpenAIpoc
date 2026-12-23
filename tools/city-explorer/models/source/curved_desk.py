"""Half-ring desks on two curved pedestals, joined by chrome rails.

The long desk spans three tiles, but its tip is missing in many rooms, so the
tip is a piece of its own. The open side faces south."""

from counter_parts import *

USES = ["counter_parts.py"]
TOP, UNDER = 10, 8.2


def desk(name, shape, colors):
    look = Look(name)
    top = look.wood("top", colors[0], colors[1], pitch=0.9, amount=0.6)
    edge, leg = look("edge.paint", colors[2], 0.45), look("leg.paint", colors[3], 0.45)
    rail = look.chrome()
    long = shape != "short"
    middle, wide, inner, power = (32 if shape == "tip" else -4, 28, (12, 9), 2.5) if long else (0, 24, (8, 11), 3)
    # The tip lies in the tile left of the other two.
    cut = {"long": (-24, 1, edge), "tip": (12, -1, edge), "short": None}[shape]
    m = Prop(name, joins=[(0, cut[0])] if cut else [])

    def point(t, f):
        """t goes from the left end round the back to the right, f outward."""
        a = pi * (1 - t)
        ends = []
        for rx, ry, p in ((*inner, 2.2), (wide, 24, power)):
            bend = lambda v: math.copysign(abs(v) ** (2 / p), v) if abs(v) > 1e-9 else 0
            ends.append((middle + rx * bend(cos(a)), 12 - ry * bend(max(0, sin(a)))))
        return tuple(lerp(p, q, f) for p, q in zip(*ends))

    steps = lambda a, b, n: [lerp(a, b, i / n) for i in range(n + 1)]
    ring = lambda t, profile: [(*point(t, f), z) for f, z in profile]
    m.loft([ring(t, [(0, UNDER), (1, UNDER), (1, TOP), (0, TOP)]) for t in steps(0, 1, 24)],
           lambda j, i: top if j == 2 else edge, edge, bevel=0.3, cut=cut)
    if shape != "tip":
        # The long desk's left leg stays clear of the tip's tile.
        for a, b, f, F in ((0.03, 0.25, *((0.04, 0.46) if long else (0.14, 0.72))), (0.75, 0.97, 0.14, 0.72)):
            m.loft([ring(t, [(f, 0), (F, 0), (F, UNDER + 0.1), (f, UNDER + 0.1)]) for t in steps(a, b, 6)], leg, bevel=0.25)
        # Low enough to show under the top. The long desk's left leg is thin, so
        # its rails start further in to end inside the wood.
        for z in (4.7, 2.6):
            path = []
            for t in steps(0.2, 0.8, 12):
                a, b = point(t, 0.3), point(t, 0.6)
                f = lerp(0.28, 0.45, smoothstep(0.2, 0.6, t)) if long else 0.45
                path.append(((*point(t, f), z), [(q - p) / math.dist(a, b) for p, q in zip(a, b)]))
            m.rod(path, 0.55, rail)
    m.finish()


SENATE = (0x8A654D, 0x7C5432, 0x794930, 0x512830)
OFFICE = (0x866138, 0x8A5D20, 0x71593C, 0x453420)
MODELS = {}
for maker, colors, tags in (("senate", SENATE, ("01F134 01F135", "01F131 01F132", "01F133")), ("office", OFFICE, ("07F72 07F73", "07F69 07F70", "07F71"))):
    for shape, covers in zip(("short", "long", "tip"), tags):
        name = f"curved-desk-{shape}-{maker}"
        MODELS[name] = entry(lambda name=name, shape=shape, colors=colors: desk(name, shape, colors), covers)

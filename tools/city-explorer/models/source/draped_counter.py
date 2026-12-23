"""A wide wooden counter whose outer sides are hung with pleated gold cloth.

A piece is described by its north, east, south and west sides: f for cloth, p for
a plain panel and c for an end that meets the next piece."""

from counter_parts import *

USES = ["counter_parts.py"]
TOP, UNDER = 10.2, 8.7
CORNERS = ("nw", "ne", "se", "sw")


def pleat(fold):
    """Darkens the valleys between the pleats."""
    def make(n, c, r):
        return n.mix(n.math("MULTIPLY", n.ramp(n.cavity(1.4), 0.12, 0.6), 0.85), c, rgb(fold)), r, None
    return make


def counter(name, reach, sides, round=None):
    look = Look(name)
    top = look.wood("top", 0x8A5D20, 0x7A4E22, bend=round, even=True, amount=0.7)
    edge = look("edge.paint", 0x866138, 0.45)
    cloth = look("cloth.suit", 0xCFAA5D, 0.7, custom=pleat(0x8E7928))
    panel, end = look("panel.paint", 0x929A61, 0.55), look("end.paint", 0x61513C, 0.6)
    m = Prop(name, joins=[s for s, kind in zip("nesw", sides) if kind == "c"])

    points = outline((-12, -12, *reach), round=round, r=7, steps=4)
    kinds = [k for name, side in zip(CORNERS, sides) for k in [*("f" * 4 if name == round else ""), side]]
    n = len(points)
    start = next(i for i in range(n) if kinds[i] != "f" and kinds[(i + 1) % n] == "f")
    wall, inks, run = [], [], []

    def hang():
        """Whole pleats, so each piece starts and stops on a ridge."""
        far = [0]
        for a, b in zip(run, run[1:]):
            far.append(far[-1] + math.dist(a, b))
        count = 4 * int(far[-1] / 4 + 0.5)
        for k in range(count):
            want = far[-1] * k / count
            i = max(1, next(i for i, v in enumerate(far) if v >= want - 1e-9))
            (x, y), (X, Y), size = run[i - 1], run[i], far[i] - far[i - 1]
            u, v, s, deep = (X - x) / size, (Y - y) / size, want - far[i - 1], 0.45 * (1 - cos(k * pi / 2))
            wall.append((x + u * s - v * deep, y + v * s + u * deep))
            inks.append(cloth)
        run.clear()

    for i in range(1, n + 1):
        j = (start + i) % n
        a, b = points[j], points[(j + 1) % n]
        if kinds[j] == "f":
            run.extend([b] if run else [a, b])
            continue
        if run:
            hang()
        wall.append(a)
        inks.append(panel if kinds[j] == "p" else end)
    m.plate(wall, 0, UNDER + 0.1, lambda j, i: inks[j], ends=(end, end))
    free = "".join(s for s, kind in zip("nesw", sides) if kind != "c")
    lid = outline((-12, -12, 12, 12), free, round, r=4, steps=4)
    m.plate(lid, UNDER, TOP, edge, bevel=0.25, ends=(edge, top))
    m.finish()


PLAIN, NORTH = "a plain panel on the side the sprites hide", "gold cloth on the hidden north side"
MODELS = {}
for name, covers, guesses, *shape in (
    ("run", "07F58 07F60", [PLAIN], (12, 8), "pcfc"),
    ("front", "07F61", [NORTH, PLAIN], (12, 12), "fcpc"),
    ("corner-nw", "07F64", [NORTH, PLAIN], (12, 12), "fccp", "nw"),
    ("corner-ne", "07F59", [NORTH], (8, 12), "ffcc", "ne"),
    ("corner-se", "07F65", [], (8, 8), "cffc", "se"),
    ("corner-sw", "07F62", [PLAIN], (12, 8), "ccfp", "sw"),
):
    name = f"draped-counter-{name}"
    MODELS[name] = entry(lambda name=name, shape=shape: counter(name, *shape), covers, *guesses)

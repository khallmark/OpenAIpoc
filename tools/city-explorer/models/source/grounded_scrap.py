"""Burnt scrap whose bodies hung in the air, seen from the sides and the back.

burnt_scrap.py gives a body that something in front hides a foot lower than that
cover reaches, so its underside ended up to 5 units above the floor. Here such a
body runs on down behind its cover until it stands. Seen from the front nothing
changes. build.py runs this file after burnt_scrap.py, whose files it replaces;
the other scrap models stay as they were."""

from functools import partial

from burnt_scrap import LIGHT, LOOKS, SHAPES, body, burnt
from wreck_parts import *

USES = ["burnt_scrap.py", "wreck_parts.py"]
# The bodies of each heap that hung, by their place in SHAPES.
HANGING = {"arch": (0,), "bank": (0,), "cone": (0,), "horn": (0, 1, 2, 3), "knot": (0,), "sail": (0, 1, 5), "teeth": (1, 2)}
STEP = 0.25
INSIDE = 0.5  # how far a foot stays behind the rim of its cover
GAP = 1.5  # traced outlines may stop this far short of each other


def within(outline, u, v):
    hit = False
    for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]):
        if (b > v) != (d > v) and u < a + (c - a) * (v - b) / (d - b):
            hit = not hit
    return hit


def grounded(shape, i):
    """The outline of a body with its lower rim moved down behind its cover."""
    _, foot, outline = SHAPES[shape][i]
    cover = [o for k, (_, _, o) in enumerate(SHAPES[shape]) if k != i]

    def down(u, v):
        low = at = v
        while at + STEP <= min(foot, low + GAP):
            at += STEP
            if any(within(o, u, at) for o in cover):
                low = at
        return max(v, low - INSIDE)

    out = []
    for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]):
        parts = max(1, round(abs(c - a) / 2.5))
        for k in range(parts):
            u, v = lerp(a, c, k / parts), lerp(b, d, k / parts)
            rim = span(outline, u)
            low = down(u, v) if rim and rim[1] - v < 0.05 else v
            # Upper edges keep only their own corners.
            if k == 0 or low > v:
                out.append((u, low))
    return out


def stand(outline):
    """How far down a body reaches: three quarters of its rim come to the floor.
    One depth for all of it keeps corners without cover from trailing far back."""
    left, right = min(u for u, _ in outline), max(u for u, _ in outline)
    rims = sorted(span(outline, lerp(left, right, (k + 0.5) / 24))[1] for k in range(24))
    return rims[6]


def scrap(name, look, shape):
    m = Mesh(name)
    mat = burnt(f"{name}.ash.plate", LOOKS[look], shape, LIGHT.get(look, 1.1))
    for i, (_, hidden, outline) in enumerate(SHAPES[shape]):
        if i in HANGING[shape]:
            outline = grounded(shape, i)
            hidden = stand(outline)
        body(m, outline, mat, hidden, i * 1.7 + len(shape) * 3.7)
    bake([m.object()], 512, occlusion=4)


def entry(look, shape, *covers):
    name = f"{look}-scrap-{shape}"
    return name, (partial(scrap, name, look, shape), prop(*covers))


MODELS = dict([
    entry("slum", "cone", "28F227"), entry("slum", "horn", "28F228"), entry("scorched", "sail", "28F231"),
    entry("scorched", "teeth", "28F232"), entry("base", "teeth", "37F213"), entry("base", "bank", "37F216"),
    entry("base", "arch", "37F218"), entry("base", "knot", "37F220"), entry("base", "cone", "37F223"),
    entry("base", "horn", "37F224"), entry("port", "arch", "08F5"),
])

"""Open railings of the park and the offices, and gray stair railings.

A railing runs along x and stands on the middle of its tile's edge, as in railings.py.
Its line lies one unit inside the tile, so runs meet at the corners of their tiles.

The park's fence, sprites 11L31 and 11R27, has square posts with pointed knobs and two
rails. Posts stand every half tile. Those at the ends are whole, so that a run also closes
at its ends and corners. Two of them share a place where tiles meet, so one is a hair
slimmer and lies inside the other.

The offices' railing, sprites 06L48 and 06R113, is a hoop of black tube on two legs, with
a third rail under the top one. Hoops of a run stand side by side.

The gray railings on stairs, sprites 06L158 to 06L160 and 06R114 to 06R116, have the
outline of the blue ones in railings.py, and are the same shapes in another paint."""

import railings
from tabletop_parts import *

USES = ["tabletop_parts.py", "railings.py"]


def park_fence():
    k, f = Plan("fence"), Finish("park-fence", bevel=0)
    paint = f.paint("iron", 0xBCC0BF, 0.42, vary=(0x8A968E, 0.4, 0.4), grime=(0x4C5557, 0.55))
    for x, size in ((-12, 1), (0, 1), (12, 0.97)):
        side = 0.56 * size
        # The knob hides the top of the post, and the ground its foot.
        ring = lambda z: [(x + a, b, z) for a, b in corners(side, side)]
        k.loft([ring(0), ring(12.7)], paint, caps=False)
        k.lathe([(0.5 * size, 12.2), (1.3 * size, 13.5), (1.15 * size, 14.2), (0.5 * size, 15.1), (0, 15.8)], paint, (x, 0), 8)
    for z in (3.1, 10.5):
        ring = lambda x: [(x, y * 0.42, z + h * 0.27) for y, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        k.loft([ring(-12), ring(12)], paint, caps=False)
    k.done(256, occlusion=2.0, margin=4)


def office_railing():
    k, f = Plan("hoop"), Finish("office-railing", bevel=0)
    paint = f.paint("tube", 0x303231, 0.36, vary=(0x474B48, 0.5, 0.5), grime=(0x101212, 0.4))
    legs = f.paint("leg", 0x1C1E1D, 0.4, vary=(0x2E3130, 0.5, 0.5))
    thick, end, low, high, bend = 0.48, 11.5, 5.2, 11.35, 1.3
    path = [(0, 0, high)]
    for sx, z, sz, turn in ((1, high, -1, 0), (1, low, 1, 1), (-1, low, 1, 0), (-1, high, -1, 1)):
        arc = []
        for a in (0, pi / 4, pi / 2):
            arc.append((sx * (end - bend + bend * sin(a)), 0, z + sz * bend * (1 - cos(a)) / TALL))
        path += arc[::-1] if turn else arc
    k.tube([*path, path[0]], thick, paint, 6, caps=False)
    k.tube([(-end, 0, 9.2), (end, 0, 9.2)], thick * 0.85, paint, 6, caps=False)
    for x in (-6.5, 6.5):
        k.tube([(x, 0, 0), (x, 0, high)], 0.68, legs, 8, caps=False)
    k.done(256, occlusion=2.0, margin=4)


class Gray(Finish):
    INKS = {
        "handrail": (0xA2A2A0, dict(vary=(0x8A8684, 0.35, 0.35), grime=(0x4D4D4D, 0.35))),
        "frame": (0x7B7A79, dict(vary=(0x8E8E8C, 0.45, 0.45), grime=(0x414141, 0.5))),
        "lattice": (0x757473, dict(vary=(0x8A8684, 0.45, 0.45), grime=(0x414141, 0.5))),
    }

    def paint(self, name, color, rough=0.36, **more):
        ink, wear = self.INKS[name]
        return super().paint(name, ink, rough, **wear)


def gray(name, *size):
    blue = railings.railing(name, *size)

    def build():
        railings.Finish = Gray
        try:
            blue()
        finally:
            railings.Finish = Finish
    return build


MODELS = {
    "park-fence": entry(park_fence, "11L31 11R27", "far side"),
    "office-railing": entry(office_railing, "06L48 06R113", "far side"),
    **{f"gray-railing-{part}": entry(gray(f"gray-railing-{part}", foot, 10, 0, railings.UP), tags, "far side", "how the bars cross")
       for part, foot, tags in (
           ("stairs", 5, "06L160 06R116"),
           # A storey further up, below the floor and above it.
           ("stairs-below", 15, "06L159 06R115"),
           ("stairs-above", -5, "06L158 06R114"),
       )},
}

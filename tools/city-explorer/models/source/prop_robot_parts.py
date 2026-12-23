"""Pieces shared by the scenery robots: arms, claws, heads and panels.

Scripts draw in map axes: x and y in ground units with the robot facing +y,
and heights in map units, 20 to a floor. Bot turns that into Blender axes with
natural proportions. A mirrored robot is another file, because turning a robot
does not move its raised arm to the other side.
"""

from kit import *

TALL = 32.66 / 20


class Bot:
    def __init__(self, name, look, squeeze=1.0, scale=1.0, mirrored=False, at=(0, 0)):
        self.name, self.tall = name, TALL * squeeze
        self.m = Mesh(name)
        self.m.xf = Matrix.Diagonal((-scale if mirrored else scale, -scale, scale, 1)) @ Matrix.Translation((-at[0], -at[1], 0))
        self.m.mirror = not mirrored
        self.look = {}
        for key, (slot, color, *finish) in look.items():
            rough, metal = (*finish, 0.0)[:2] if finish else (0.45, 0.0)
            self.look[key] = f"{name}.{key}.{slot}"
            glow = 1.0 if slot == "glow" else 0.0
            material(self.look[key], color, rough, metal, glow=glow, bevel=0.12)

    def p(self, at):
        return Vector((at[0], at[1], at[2] * self.tall))

    def turned(self, profile, ink, at=(0, 0), sides=10, squash=(1, 1), caps=True):
        """Revolve [(radius, height), ...] from the bottom up."""
        self.m.lathe([(z * self.tall, r) for r, z in profile], self.look[ink], axis="z", at=(*at, 0),
                     sides=sides, squash=squash, caps=caps, flow=1)

    def dial(self, at, axis, turn, profile, ink, sides=8, caps=True):
        """Revolve [(radius, distance), ...] around x or y, such as an ear or a lamp."""
        self.m.lathe([(turn * d, r) for r, d in profile], self.look[ink], axis=axis, at=self.p(at), sides=sides, caps=caps, flow=turn)

    def bead(self, at, r, ink, sides=8, rings=5):
        self.m.ball(self.p(at), r, self.look[ink], sides=sides, rings=rings)

    def bar(self, path, r, ink, sides=6, caps=False):
        self.m.tube([self.p(q) for q in path], r, self.look[ink], sides=sides, caps=caps)

    def rod(self, path, radii, ink, sides=6, caps=True):
        """A bar whose radius is given at each point."""
        last = len(path) - 1
        self.m.tube([self.p(q) for q in path], lambda t: radii[round(t * last)], self.look[ink], sides=sides, caps=caps)

    def arm(self, path, r, ink, joint):
        self.bar(path, r, ink)
        for q in path[1:-1]:
            self.bead(q, r * 1.4, joint, sides=6, rings=4)

    def loft(self, rings, ink, smooth=False, caps=(True, True)):
        """Skin over rings of map points. The winding follows from the volume."""
        pts = [[self.p(q) for q in ring] for ring in rings]
        mid = sum((q for ring in pts for q in ring), Vector()) / sum(map(len, pts))
        volume = 0
        for a, b in zip(pts, pts[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                volume += (a[i] - mid).dot((a[j] - mid).cross(b[j] - mid)) + (a[i] - mid).dot((b[j] - mid).cross(b[i] - mid))
        flip = volume < 0
        rows = [[self.m.v(q) for q in ring] for ring in pts]
        self.m.grid(rows, self.look[ink], wrap=True, smooth=smooth, flip=flip)
        if caps[0]:
            self.m.cap(rows[0], self.look[ink], flip=not flip)
        if caps[1]:
            self.m.cap(rows[-1], self.look[ink], flip=flip)

    def block(self, lo, hi, ink):
        ring = lambda z: [(lo[0], lo[1], z), (hi[0], lo[1], z), (hi[0], hi[1], z), (lo[0], hi[1], z)]
        self.loft([ring(lo[2]), ring(hi[2])], ink)

    def pad(self, lo, hi, ink, edge=0.3):
        """A block whose top edge is cut back."""
        ring = lambda z, e: [(lo[0] + e, lo[1] + e, z), (hi[0] - e, lo[1] + e, z), (hi[0] - e, hi[1] - e, z), (lo[0] + e, hi[1] - e, z)]
        self.loft([ring(lo[2], 0), ring(hi[2] - edge / self.tall, 0), ring(hi[2], edge)], ink)

    def visor(self, at, r, lo, hi, ink, reach=62, deep=1.05):
        """A band curved round the front of a head, for the eyes."""
        rings = []
        for i in range(5):
            a = math.radians(90 + reach * (i / 2 - 1))
            q = lambda s, z: (at[0] + s * cos(a), at[1] + s * deep * sin(a), z)
            rings.append([q(r - 0.5, lo), q(r, lo + 0.05), q(r, hi - 0.05), q(r - 0.5, hi)])
        self.loft(rings, ink, smooth=False)

    def claw(self, at, way, size, ink):
        """Three fingers that reach on along way from the wrist."""
        a, b = way
        for side, up in ((-1, 0.35), (1, 0.35), (0, -0.5)):
            self.rod([(at[0] + (a * d - b * side * s) * size, at[1] + (b * d + a * side * s) * size, at[2] + up * u * size / self.tall)
                      for d, s, u in ((0, 0.1, 0.3), (0.5, 0.45, 1), (1, 0.2, 0.6))], [0.2 * size, 0.17 * size, 0.07 * size], ink, sides=4)

    def finish(self, occlusion=2.5, size=512):
        bake([self.m.object()], size, occlusion=occlusion)


def human_head(bot, neck, crown, hair, eyes):
    """An android's head: neck and crown are heights; hair is cut round the face."""
    h = crown - neck
    z = lambda t: neck + h * t
    bot.turned([(0.8, z(-0.05)), (0.75, z(0.27))], "skin", sides=6, caps=False)
    bot.turned([(0, z(0.17)), (1.0, z(0.2)), (1.55, z(0.4)), (1.7, z(0.65)), (1.4, z(0.88)), (0, z(1))], "skin", squash=(1, 1.1))
    rows = []
    for t, r, front in hair:
        ring = [(r * cos(i * TAU / 10), min(r * 1.08 * sin(i * TAU / 10), front), z(t)) for i in range(10)]
        rows.append(ring)
    bot.loft(rows, "hair", smooth=True)
    for s in (-1, 1):
        bot.dial((s * 0.62, 1.55, z(0.57)), "y", 1, [(0.34, 0), (0.26, 0.24), (0, 0.27)], eyes, sides=6, caps=False)
    bot.pad((-0.42, 1.2, z(0.33)), (0.42, 1.62, z(0.39)), "hair", edge=0.08)


def prop(build, covers, *inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers,
                   **({"inferred": list(inferred)} if inferred else {})}

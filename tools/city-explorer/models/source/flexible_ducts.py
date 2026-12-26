"""Flexible air ducts: a pleated sleeve that comes out of the floor and bends into a wall.

Sprites 11F192 and 11F193 (white), 19F5 (gray), 20F5 and 20F6 (blue). The white one is
lower and goes through the floor slab, so its file starts at the storey's zero. The others
stand on the slab. The origin is the middle of the tile; the wall is at +Y, 12 away. Some
ducts stand free of any wall, so the far end is open."""

from kit import *

REACH = 11.8  # the open end, a hair inside the tile's edge
SIDES = 24


def sleeve(groove):
    """Coated cloth over a wire. The mask is 1 in the grooves between the pleats."""
    def make(n, c, r):
        fold = n.ramp(n.attr(), 0.25, 0.95)
        crease = n.noise(1.0, 4, n.scaled((1.1, 1.1, 0.5)), 0.6)
        c = n.mix(n.math("MULTIPLY", n.ramp(crease, 0.45, 0.75), 0.35), c, n.mix(1.0, c, (0.62, 0.68, 0.66), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", fold, 0.9), c, rgb(groove))
        return c, n.math("ADD", r, n.math("MULTIPLY", crease, 0.15)), (crease, 0.05)
    return make


class Elbow:
    """A sweep up from the floor, through a quarter turn and on into the wall.
    Lengths run along its middle."""

    def __init__(self, out, high, bend, radii):
        self.y, self.high, self.bend, self.radii = -out, high, bend, radii
        self.up, self.turn = high - bend, bend * pi / 2
        self.long = self.up + self.turn + REACH + out - bend

    def frame(self, s):
        """The middle, and the direction from it to the outside of the bend."""
        a = min(1, max(0, (s - self.up) / self.turn)) * pi / 2
        y, z = self.y + self.bend * (1 - cos(a)), min(s, self.up) + self.bend * sin(a)
        return Vector((0, y + max(0, s - self.up - self.turn), z)), Vector((0, -cos(a), sin(a)))

    def radius(self, s):
        return lerp(*self.radii, s / self.long)

    def ring(self, m, s, swell, mask=0.0):
        mid, out = self.frame(s)
        r = self.radius(s) + swell
        turns = [i * TAU / SIDES for i in range(SIDES)]
        return [m.v(mid + (out * cos(a) + Vector((sin(a), 0, 0))) * r, mask=mask) for a in turns]

    def screw(self, m, s, swell, ink):
        """The housing of a clamp's screw, on the outside of the bend."""
        mid, out = self.frame(s)
        along = Vector((1, 0, 0)).cross(out)
        m.xf = Matrix.Translation(mid) @ Matrix((Vector((1, 0, 0)), out, along)).transposed().to_4x4()
        r = self.radius(s)
        m.box((-1.5, r + 0.2, -0.55), (1.5, r + swell, 0.55), ink, 0.12)
        m.lathe([(1.5, 0.36), (2.1, 0.36)], ink, axis="x", at=(0, r + swell - 0.42, 0), sides=6)
        m.xf = Matrix()


def pleats(a, b, count):
    step = (b - a) / count
    for i in range(count):
        for t, swell, mask in ((0, -0.6, 1), (0.2, -0.08, 0.2), (0.5, 0.12, 0), (0.8, -0.08, 0.2)):
            yield a + (i + t) * step, swell, mask, "sleeve"
    yield b, -0.6, 1, "sleeve"


def band(s, wide, swell, ink):
    """A clamp around the sleeve, with eased edges."""
    for at, high in ((-0.5, -0.1), (-0.5, swell - 0.2), (-0.36, swell), (0.36, swell), (0.5, swell - 0.2), (0.5, -0.1)):
        yield s + at * wide, high, 0, ink


def duct(name, shape, stations, screws, **inks):
    def build():
        for ink, (slot, color, rough, metal, groove) in inks.items():
            material(f"{name}.{ink}.{slot}", color, rough, metal, bevel=0 if groove else 0.12, custom=groove and sleeve(groove),
                     grime=(0x2A2E2A, 0.35), wear=None if groove else (0xD0D4D0, 0.35))
        full = {ink: f"{name}.{ink}.{slot}" for ink, (slot, *_) in inks.items()}
        m, last = Mesh("duct"), shape.long
        # The open end turns in over a lip and stops at a dark back.
        run = [*stations, (last, 0, 0, "sleeve"), (last, -0.6, 0, "inside"), (last - 2.4, -0.9, 0, "inside")]
        rows = [(shape.ring(m, s, swell, mask), ink) for s, swell, mask, ink in run]
        for (a, _), (b, ink) in zip(rows, rows[1:]):
            m.grid([a, b], full[ink], wrap=True)
        m.cap(rows[0][0], full["sleeve"], flip=True)
        m.cap(rows[-1][0], full["inside"])
        for s, swell in screws:
            shape.screw(m, s, swell, full["clamp"])
        ob = m.object()
        ob.data.set_sharp_from_angle(angle=math.radians(50))
        bake([ob], 512, occlusion=3.0, margin=4)
    return build


def low(name):
    shape = Elbow(2.4, 16.75, 10.2, (7.3, 7.7))
    end = shape.long - 4.3
    return duct(name, shape, [(0.1, 0, 0, "sleeve"), (5.2, 0, 0, "sleeve"), *band(6.1, 1.3, 0.5, "clamp"), *pleats(7.1, end - 0.9, 7), *band(end, 1.3, 0.45, "clamp")],
                [(6.1, 1.0)],
                sleeve=("suit", 0xDEDFD8, 0.6, 0, 0x7E9C88), clamp=("trim", 0x66786A, 0.5, 0.25, None), inside=("dark", 0x23271F, 0.85, 0, None))


def tall(name, color, groove):
    shape = Elbow(2.6, 17.4, 10.4, (7.25, 7.7))
    end = shape.long - 4.3
    return duct(name, shape, [(0.02, 0, 0, "sleeve"), (5.6, 0, 0, "sleeve"), *band(7.1, 2.0, 1.4, "clamp"), *pleats(8.4, end - 1.0, 6), *band(end, 1.5, 0.9, "clamp")],
                [(7.1, 1.9)],
                sleeve=("suit", color, 0.55, 0, groove), clamp=("trim", 0x6A716E, 0.42, 0.45, None), inside=("dark", 0x1A1C18, 0.85, 0, None))


def entry(build, covers):
    return build, dict(kind="prop", space="ground", status="pilot", covers=covers.split(), inferred=["open end", "sides away from the camera"])


MODELS = {
    "flexible-duct-white": entry(low("flexible-duct-white"), "11F192 11F193"),
    "flexible-duct-gray": entry(tall("flexible-duct-gray", 0xCBCFCB, 0x7F93A8), "19F5"),
    "flexible-duct-blue": entry(tall("flexible-duct-blue", 0x9AB7DA, 0x8A9A92), "20F5 20F6"),
}

"""The red building's two bays (334, 335) and the road before each of them (338).
redBays() in buildings.js draws the building, and these parts stand in it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_parts import Part, export  # noqa: E402

# Outer sides stop short of the tile, so that none shares a plane with the building.
E = 15.95
# The voxels put the road before the bays at 4. The bays meet it there.
APRON = 4


def tile(shift=0, height=None):
    """The part's own picture. It repeats every 8 units along a road, so a hidden stretch
    can borrow one `shift` units further on. A height tells where the picture has the surface."""
    def project(x, y, z):
        x, z = x + shift, z if height is None else height
        return min(max(32 + x - y, .5), 63.5), 32 + (x + y) / 2 - z
    return "tile", project


class Fixture(Part):
    def top(self, x, X, y, Y, z, paint, light=1):
        self.quad((x, y, z), (X, y, z), (X, Y, z), (x, Y, z), paint, light)

    def under(self, x, X, y, Y, z, paint, light=.7):
        self.quad((x, Y, z), (X, Y, z), (X, y, z), (x, y, z), paint, light)

    def east(self, x, y, Y, z, Z, paint, light=.85):
        self.quad((x, y, z), (x, Y, z), (x, Y, Z), (x, y, Z), paint, light)

    def west(self, x, y, Y, z, Z, paint, light=.97):
        self.quad((x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z), paint, light)

    def south(self, y, x, X, z, Z, paint, light=1):
        self.quad((X, y, z), (x, y, z), (x, y, Z), (X, y, Z), paint, light)

    def north(self, y, x, X, z, Z, paint, light=.86):
        self.quad((x, y, z), (X, y, z), (X, y, Z), (x, y, Z), paint, light)

    def road(self, z, clear):
        """Lay the painted road. West of `clear` something stands in front of it in the
        picture. The stripe is painted .75 off the middle."""
        def paint(shift):
            _, project = tile(shift, height=2)
            return "tile", lambda x, y, z: project(x, min(max(y + .75, -15), 15.5), z)
        x = -16
        while x < clear:
            X = min(x + 8 - (x + 4) % 8, clear)
            shift = 0
            while x + shift < 4:
                shift += 8
            self.top(x, X, -16, 16, z, paint(shift))
            x = X
        self.top(clear, 16, -16, 16, z, paint(0))


def broken(place):
    """The broken masonry of the south side, for a side which no picture shows."""
    _, project = tile()
    return "tile", lambda x, y, z: project(place(x, y), 16, z)


def bay(name, wall, crest):
    """The wall across a bay, from x = `wall`, with its opening between two buttresses.
    Its ragged top is `crest` high in the picture."""
    p = Fixture(name)
    side, lintel, front = 10, 12.5, 13
    # The floor darkens inwards.
    for x, X, ink in ((wall, 5, 147), (5, 9, 146), (9, 13, 27), (13, E, 26)):
        p.top(x, X, -side, -.75, APRON, ink)
        p.top(x, X, .75, side, APRON, ink)
        p.top(x, X, -.75, .75, APRON, 141 if x > 5 else ink)
    p.east(E, -side, side, 0, APRON, 26)
    # Both cheeks of the opening, in shade at the back.
    for x, X, ink in ((wall, 7, 110), (7, front, 27)):
        p.north(side, x, X, APRON, lintel, ink)
        p.south(-side, x, X, APRON, lintel, ink, .9)
    p.north(side, front, E, APRON, 16, 27)
    p.south(-side, front, E, APRON, 16, 27)
    p.under(wall, front, -side, side, lintel, 147)
    p.east(front, -side, side, lintel, 16, 26)
    for y, Y in ((-E, -side), (side, E)):
        p.east(E, y, Y, 0, 16, 26)
        p.top(front, E, y, Y, 16, 26)
    # The red building stands on the broken masonry up to x = 1.
    p.top(wall, 1, -E, E, 16, tile(height=crest))
    p.top(1, front, -E, E, 16, 26)
    p.south(E, wall, E, 2, 16, tile())
    p.south(E, wall, E, 0, 2, 86)
    p.north(-E, wall, E, 2, 16, broken(lambda x, y: 14 - x))
    p.north(-E, wall, E, 0, 2, 86)
    return p


def south_bay():
    wall, back, ground = -2, -6, 3
    p = bay("scenery-334", wall, 15)
    # A room behind the north half, with a pale wall to the garden.
    p.top(-E, wall, -E, back, 16, tile(height=14.5))
    p.south(back, -E, wall, ground, 16, 190)
    p.west(-E, -E, back, 2, 16, broken(lambda x, y: y + 20))
    p.west(-E, -E, back, 0, 2, 86)
    p.north(-E, -E, wall, 2, 16, broken(lambda x, y: -x))
    p.north(-E, -E, wall, 0, 2, 86)
    p.east(wall, -10, back, APRON, 12.5, 110)
    p.top(-E, wall, back, E, ground, 105)
    p.west(-E, back, E, 0, ground, 82)
    p.south(E, -E, wall, 0, ground, 82)
    p.west(wall, back, 10, ground, APRON, 86)
    p.west(wall, back, 10, 12.5, 16, 86)
    p.west(wall, 10, E, ground, 16, 86)
    return p


def north_bay():
    wall, back, ground = -2.5, 4.5, 2
    p = bay("scenery-335", wall, 14)
    p.top(-E, wall, back, E, 16, tile(height=14.5))
    p.north(back, -E, wall, ground, 16, 86)
    p.west(-E, back, E, 2, 16, broken(lambda x, y: y))
    p.west(-E, back, E, 0, 2, 86)
    p.south(E, -E, wall, 2, 16, tile())
    p.south(E, -E, wall, 0, 2, 86)
    p.east(wall, back, 10, APRON, 12.5, 110)
    p.top(-E, wall, -E, back, ground, 87)
    p.west(-E, -E, back, 0, ground, 86)
    p.north(-E, -E, wall, 0, ground, 86)
    p.west(wall, -10, back, ground, APRON, 86)
    p.west(wall, -10, back, 12.5, 16, 86)
    p.west(wall, -E, -10, ground, 16, 86)
    return p


def apron():
    p = Fixture("scenery-338")
    p.road(APRON, 4)
    p.east(16, -16, 16, 0, APRON, 26)
    p.west(-16, -16, 16, 0, APRON, 26)
    p.south(16, -16, 16, 0, APRON, 26)
    p.north(-16, -16, 16, 0, APRON, 26)
    return p


export("city-fixtures.glb", [south_bay(), north_bay(), apron()])

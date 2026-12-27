"""What stands out from the walls of an X-COM base: the amber tube lamps, the
small uplights, and the brass cap and clasps on the corner posts of its railings.
All are drawn in front of a wall that keeps its own paint, so they cover what the
wall shows of them, which would stay flat beside the real shape."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

WALL = 3  # where the face of a wall lies
E = 23.99


def mottle(name, *spots):
    """Patches of other colors: (hex, noise scale, amount)."""
    n = Existing(bpy.data.materials[name])
    c = PAINT[name]["color"]
    for color, scale, amount in spots:
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(scale, 2), 0.46, 0.62), amount), c, rgb(color))
    PAINT[name].update(color=c)


def tube_lamp(k):
    """A lit tube between two brass caps, on a dark panel as wide as the tile. It
    faces up the y axis. The panel has two brass plates on either side."""
    mottle("base-tube-lamp.cap.paint", (0xA89272, 0.5, 0.8), (0x5F5C46, 0.33, 0.7))
    mottle("base-tube-lamp.plate.paint", (0x8A9245, 0.45, 0.8), (0xC29070, 0.8, 0.6))
    k.slab((24 - E, WALL - 0.5, 0.03), (E, WALL + 0.3, 19.97), "panel")
    k.slab((24 - E, WALL + 0.2, 3), (E, WALL + 0.36, 17), "back")
    for x, X in ((24 - E, 6.8), (17.2, E)):
        for z in (6, 13.3):
            ring = lambda y, e: [(x + e, y, z + e / TALL), (X - e, y, z + e / TALL), (X - e, y, z + 2.8 - e / TALL), (x + e, y, z + 2.8 - e / TALL)]
            k.loft([ring(WALL + 0.3, 0), ring(WALL + 0.8, 0), ring(WALL + 1.1, 0.35)], "plate")
    # The backplate runs out to a blunt point between the plates.
    half = [(3.5, 4), (3.5, 8.6), (6.3, 10.2), (6.3, 11.9), (3.5, 13.4), (3.5, 17.4)]
    for grow, y, ink in ((0.45, WALL + 0.9, "edge"), (0, WALL + 1.2, "back")):
        side = [(12 + x + grow, z) for x, z in half]
        outline = [*side, *[(24 - x, z) for x, z in reversed(side)]]
        with k.joined():
            for v, inside in ((y, y - 1), (WALL + 0.3, y)):
                k.face([(x, v, z) for x, z in outline], (12, inside, 10), ink)
            for (x, z), (X, Z) in zip(outline, outline[1:] + outline[:1]):
                k.face([(x, WALL + 0.3, z), (X, WALL + 0.3, Z), (X, y, Z), (x, y, z)], (12, WALL, lerp(10.8, (z + Z) / 2, 0.9)), ink)

    # The caps are cut off at the front corners, and their tops fall to the front.
    def ring(e, back, front):
        plan = [(7, WALL), (7, 8), (8.8, 10), (15.2, 10), (17, 8), (17, WALL)]
        shrunk = [(12 + (x - 12) * (1 - e / 5), y if y == WALL else y - e) for x, y in plan]
        return [(x, y, lerp(back, front, (y - WALL) / 7)) for x, y in shrunk]
    k.loft([ring(0.3, 2.6, 2.6), ring(0, 2.8, 2.8), ring(0, 5.4, 4.3), ring(0.5, 5.7, 4.6)], "cap")
    k.loft([ring(0.4, 16.4, 16.1), ring(0, 16.7, 16.4), ring(0, 19.6, 18.5), ring(0.6, 19.95, 18.9)], "cap")
    for z, Z in ((4.4, 5.9), (15.9, 17)):
        k.upright((12, 6.5), [(2.75, z), (2.75, Z), (2.2, Z)] if z < 9 else [(2.2, z), (2.75, z), (2.75, Z)], "collar", 12)
    k.upright((12, 6.5), [(2.35, 5.8), (2.35, 16)], "tube", 12)


def uplight(k):
    """A pointed dark cup with a bright, nearly flat top. It faces up the y axis.
    The shield behind it covers the painted lamp."""
    def shield(y, grow):
        return [(12 + (5 + grow) * cos(i * TAU / 12), y, 9.4 + (4.9 + grow) * sin(i * TAU / 12) / TALL) for i in range(12)]
    k.loft([shield(WALL - 0.3, 0), shield(WALL + 0.25, 0), shield(WALL + 0.5, -0.4)], "shield")

    def ring(r, y, z):
        """Round, but flat where it meets the shield."""
        return [(12 + r * cos(i * TAU / 14), max(WALL + 0.3, y + r * sin(i * TAU / 14)), z) for i in range(14)]
    k.loft([ring(0.5, 3.9, 7.1), ring(1.5, 4.4, 8), ring(2.6, 5.2, 9.6), ring(3, 5.4, 10.7), ring(3, 5.4, 11), ring(2.5, 5.4, 11)], "cup")
    k.loft([ring(2.45, 5.4, 10.9), ring(2.3, 5.4, 11.25), ring(1.3, 5.4, 11.6)], "light")


def rail_clasps(k):
    """They sit round the square post in the corner of the tile."""
    for z in (2, 7, 13):
        k.block((0.03, 0.03, z - 0.2), (4.15, 4.15, z + 2.2), "clasp", 0.12)
    k.block((0.03, 0.03, 16.8), (4.25, 4.25, 19.98), "cap", 0.2)


LAMP = ["the brass plates on the side that the lamp hides"]
MODELS = library(
    base_tube_lamp=prop((), tube_lamp, {
        "panel": ("dark", 0x24282A, "paint"), "back": ("dark", 0x261A12, "paint"), "edge": ("trim", 0x74743C, "steel"), "plate": ("paint", 0xB08C44, "satin"),
        "cap": ("paint", 0x7C7A48, "satin"), "collar": ("trim", 0x8A4E1C, "steel"), "tube": ("glow", 0xEBCB14, 0.9)}, size=256, guesses=LAMP),
    base_uplight=prop((), uplight, {
        "shield": ("dark", 0x2A302E, "satin"), "cup": ("dark", 0x1A1C22, "satin"), "light": ("glow", 0xF6F6F2, 1)}, size=128, guesses=["the shield behind the cup"]),
    base_rail_clasps=prop((), rail_clasps, {
        "clasp": ("dark", 0x2A2A2A, "steel"), "cap": ("paint", 0xB08C4C, "satin")}, size=128, guesses=["the two sides at the edge of the tile"]),
)
# These stand on wall sprites, which the shared list of tags does not count.
for name, tags in (("base-tube-lamp", ["37L15", "37R6"]), ("base-uplight", ["37L48", "37R50"]), ("base-rail-clasps", ["37L108", "37L109"])):
    MODELS[name][1]["covers"] = tags

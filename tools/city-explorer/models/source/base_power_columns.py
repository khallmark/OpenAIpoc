"""The banded power columns of an X-COM base, one storey to a piece. A striped
one stands on the floor on a wide foot, and plain ones are stacked on it. A dark
neck on top of each reaches up to the next."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

R = 8.5
NECK = [(7.9, 17.9), (4.9, 17.9), (4.9, 19.7), (4.6, 19.96), (0, 19.96)]


def groove(z, Z):
    """A slot between two bands, with worn edges."""
    return [(R, z - 0.5), (R - 0.3, z - 0.15), (R - 1.4, z), (R - 1.4, Z), (R - 0.3, Z + 0.15), (R, Z + 0.5)]


def column(k, profile):
    """Each band has the ink of its height: the slots and the neck are dark."""
    def ink(band, side):
        (r, z), (R1, Z) = profile[band], profile[band + 1]
        if min(r, R1) <= 4.95:
            return "neck" if z > 1 else "slot"
        return "slot" if max(r, R1) < R - 0.2 and z < 17 else "foot" if max(r, R1) > R + 0.01 else "band"
    k.upright((12, 12), profile, ink, 24)


def plain(k):
    mottle("base-column.band.paint")
    column(k, [(0, 0), (R - 0.4, 0), (R, 0.3), *groove(5.6, 6.6), *groove(12.4, 13.2), (R, 17.3), *NECK])


def striped(k):
    """Six dark stripes wind up to the right, wide enough to leave as much brass."""
    for ink in ("band", "foot"):
        mottle(f"base-column-striped.{ink}.paint")
    name = "base-column-striped.band.paint"
    n = Existing(bpy.data.materials[name])
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    # The map's y runs the other way. A stripe turns 0.1 of a radian for each unit of height.
    angle = n.math("ARCTAN2", n.math("MULTIPLY", y, -1.0), x)
    turned = n.math("ADD", n.math("SUBTRACT", angle, 0.955), n.math("MULTIPLY", n.math("SUBTRACT", n.math("DIVIDE", z, TALL), 7.0), 0.1))
    across = n.math("FRACT", n.math("ADD", n.math("MULTIPLY", turned, 6 / TAU), 6.5))
    dark = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", across, 0.5)), 0.225, 0.265)
    PAINT[name].update(color=n.mix(dark, PAINT[name]["color"], rgb(0x232929)))
    column(k, [(0, 1), (9.6, 1), (9.9, 1.3), (9.9, 3.7), (9.6, 4.1), (8.9, 4.6), (8.2, 5), (8.2, 5.3), (R, 5.6), *groove(12.4, 13.2), (R, 17.3), *NECK])


def mottle(name):
    """Olive patina on the brass, in broad soft patches."""
    n = Existing(bpy.data.materials[name])
    PAINT[name].update(color=n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.14, 3), 0.42, 0.68), 0.65), PAINT[name]["color"], rgb(0x7C7E38)))


LOOK = {"band": ("paint", 0x6E5230, "satin"), "slot": ("dark", 0x14140F, "paint"), "neck": ("dark", 0x16191A, "satin")}
MODELS = library(
    base_column=prop((17,), plain, LOOK, size=256, crease=40),
    base_column_striped=prop((18,), striped, {**LOOK, "foot": ("paint", 0x745A32, "satin")}, size=256, crease=40),
)

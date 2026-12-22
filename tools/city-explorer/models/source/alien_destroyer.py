"""Alien Destroyer: a limpet with an open summit. Follows the 06UFO-F plate and
the city sprites; one hull was fitted to both outlines."""

from saucer_parts import *

R = "alien-destroyer"
USES = ["saucer_parts.py"]
RIM = [19.83, 19.36, 18.58, 18.45, 19.28, 19.97, 19.74, 19.32, 19.5, 19.67, 19.16, 18.58, 18.81, 19.48, 19.84, 19.89]
PROFILE = [(0, 8.9), (0.14, 8.7), (0.26, 7.7), (0.4, 6.0), (0.55, 4.3), (0.7, 3.0), (0.84, 1.8), (0.94, 0.9), (1, 0.0)]


def build():
    c = COLOURS[R]
    skin, rim, dark, pale, crack = f"{R}.hide", f"{R}.rim.hide", f"{R}.gill", f"{R}.claw", f"{R}.vein"

    def folds(n, col, r):
        """Strands run down to the rim; the vent has a pale, wet edge."""
        reach = n.new("VectorMath", {0: n.scaled((1, 1, 0))}, operation="LENGTH").outputs["Value"]
        low = n.math("MULTIPLY", n.ramp(reach, 11.0, 18.5), n.ramp(streaks(n, 46, 0.1), 0.46, 0.62))
        col = n.mix(n.math("MULTIPLY", low, 0.6), col, rgb(c["hide"][0]))
        wet = n.math("MULTIPLY", n.attr(), n.ramp(n.noise(0.9, 5), 0.32, 0.55))
        col = n.mix(wet, col, n.mix(n.noise(1.4), rgb(c["vent"][0]), rgb(c["vent"][1])))
        return col, n.math("SUBTRACT", r, n.math("MULTIPLY", wet, 0.25))

    hide(skin, c["hide"], relief=lambda n: crackle(n, 0.36, 0.045, 0.75), depth=0.3, rough=0.5, size=1.4, after=folds)

    def beads(n, col, r):
        bead = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(n.cells(3.4), 0.16, 0.34)), n.ramp(n.noise(1.3, 3), 0.40, 0.55))
        return n.mix(bead, rgb(c["rim"][0]), rgb(c["rim"][1])), r, (bead, 0.3)

    material(rim, c["rim"][0], 0.4, 0.0, custom=beads, bevel=0)
    hole(dark)
    claw(pale)
    worm(crack, c["crease"])
    hull = limpet(RIM, PROFILE, [
        (0, 0, 4.6, 1.3), (0, 0, 2.7, -3.4),  # summit and its opening, dark on the sprite
        (63, 0.44, 5.2, 2.0), (63, 0.44, 2.6, -1.0),  # shoulder vent
        (-67, 0.36, 5.0, 1.0), (-60, 0.55, 5.0, 0.7),  # spur below the summit
        (12, 0.62, 4.0, -0.6), (-15, 0.45, 5.0, 0.5),
    ])
    m = Mesh(R)
    shell(m, hull, skin, 0.95, [(0.90, -1.15), (0.6, -1.9), (0.3, -2.3), (0, -2.4)], edge=rim, mask=lambda d, v: 1 - smoothstep(0.35, 1, (hull(d, v) - hull(61, 0.47)).length / 3.4))
    m.ball(hull(0, 0) + Vector((0, 0, 1.7)), (2.2, 2.0, 0.4), dark, sides=14, rings=6)
    slits(m, hull, 63, 0.44, 1.9, dark, 2, turn=25)
    for d, v, count, turn in ((-67, 0.38, 3, 10), (89, 0.73, 3, 15), (-52, 0.81, 3, 20)):
        slits(m, hull, d, v, 1.0, dark, count, turn)
    for d, v, size in ((29, 0.35, 0.55), (1, 0.47, 0.5), (-15, 0.71, 0.42), (-19, 0.71, 0.42), (-32, 0.95, 0.42), (-35, 0.95, 0.42), (32, 0.77, 0.45), (36, 0.77, 0.45)):
        eye(m, hull, d, v, size, pale, 70, ring=dark)
    # The plate's long cracks; the skin adds the short ones.
    for path in (
        [(-46, 0.35), (-41, 0.43), (-45, 0.52), (-56, 0.61), (-74, 0.64), (-87, 0.75)],
        [(-40, 0.52), (-20, 0.60), (-5, 0.69)],
        [(5, 0.31), (10, 0.47), (14, 0.51), (27, 0.57), (32, 0.68), (36, 0.83), (28, 0.92)],
        [(14, 0.51), (9, 0.66), (19, 0.80), (25, 0.91)],
        [(56, 0.50), (42, 0.60), (27, 0.57)],
        [(-65, 0.92), (-46, 0.83), (-27, 0.85), (-9, 0.81)],
    ):
        vein(m, hull, path, 0.15, crack, tip=0.5, sides=5, jag=1.0)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_DESTROYER"],
                      "inferred": ["whole underside", "vents, eyes and cracks on the far side of the hull"]})}

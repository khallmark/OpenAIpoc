"""Alien Destroyer: a limpet with an open summit. Follows the 06UFO-F plate and
the city sprites; one hull was fitted to both outlines."""

from saucer_parts import *

R = "alien-destroyer"
USES = ["saucer_parts.py"]
RIM = [19.83, 19.36, 18.58, 18.45, 19.28, 19.97, 19.74, 19.32, 19.5, 19.67, 19.16, 18.58, 18.81, 19.48, 19.84, 19.89]
PROFILE = [(0, 8.9), (0.14, 8.7), (0.26, 7.7), (0.4, 6.0), (0.55, 4.3), (0.7, 3.0), (0.84, 1.8), (0.94, 0.9), (1, 0.0)]


def build():
    hide, rim, dark, pale = f"{R}.clay", f"{R}.rim.clay", f"{R}.slit.clay", f"{R}.eye.clay"
    material(hide, 0xA8927E, 0.8, bevel=0)
    material(rim, 0x6E5A4A, 0.7, bevel=0)
    material(dark, 0x2A2420, 0.8, bevel=0)
    material(pale, 0xE4DED0, 0.6, bevel=0)
    hull = limpet(RIM, PROFILE, [
        (0, 0, 4.6, 1.3), (0, 0, 2.7, -3.4),  # summit and its opening, dark on the sprite
        (63, 0.44, 5.2, 2.0), (63, 0.44, 2.6, -1.0),  # shoulder vent
        (-67, 0.36, 5.0, 1.0), (-60, 0.55, 5.0, 0.7),  # spur below the summit
        (12, 0.62, 4.0, -0.6), (-15, 0.45, 5.0, 0.5),
    ])
    m = Mesh(R)
    shell(m, hull, hide, 0.95, [(0.90, -1.15), (0.6, -1.9), (0.3, -2.3), (0, -2.4)], edge=rim)
    m.ball(hull(0, 0) + Vector((0, 0, 0.3)), (1.7, 1.7, 0.4), dark, sides=14, rings=6)
    slits(m, hull, 63, 0.44, 1.9, dark, 2, turn=25)
    for d, v, count, turn in ((-67, 0.38, 3, 10), (89, 0.73, 3, 15), (-52, 0.81, 3, 20)):
        slits(m, hull, d, v, 1.0, dark, count, turn)
    for d, v, size in ((29, 0.35, 0.55), (1, 0.47, 0.5), (-15, 0.71, 0.42), (-19, 0.71, 0.42), (-32, 0.95, 0.42), (-35, 0.95, 0.42), (32, 0.77, 0.45), (36, 0.77, 0.45)):
        eye(m, hull, d, v, size, pale, 70)
    # The plate's long welts. Finer cracks belong to the finished surface.
    for path in (
        [(-46, 0.35), (-41, 0.43), (-45, 0.52), (-56, 0.61), (-74, 0.64), (-87, 0.75)],
        [(-40, 0.52), (-20, 0.60), (-5, 0.69)],
        [(5, 0.31), (10, 0.47), (14, 0.51), (27, 0.57), (32, 0.68), (36, 0.83), (28, 0.92)],
        [(14, 0.51), (9, 0.66), (19, 0.80), (25, 0.91)],
        [(56, 0.50), (42, 0.60), (27, 0.57)],
        [(-65, 0.92), (-46, 0.83), (-27, 0.85), (-9, 0.81)],
    ):
        vein(m, hull, path, 0.18, hide, tip=0.6, sides=5)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "blockout", "covers": ["VEHICLETYPE_ALIEN_DESTROYER"],
                      "inferred": ["whole underside", "vents, eyes and welts on the far side of the hull"]})}

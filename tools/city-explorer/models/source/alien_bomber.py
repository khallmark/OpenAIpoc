"""Alien Bomber: a thin, bent disc with oily bubbles on top and a bowl below.
Follows the 09UFO-F plate and the city sprites; one disc was fitted to both
outlines, and each bubble was placed where the two views agree."""

from saucer_parts import *
from saucer_ring_parts import RingMesh

R = "alien-bomber"
USES = ["saucer_parts.py", "saucer_ring_parts.py"]
RIM = [19.18, 18.79, 18.92, 19.27, 19.99, 20.94, 21.39, 20.8, 19.58, 18.58, 18.36, 19.06, 20.38, 21.45, 21.39, 20.29]
PROFILE = [(0, 3.0), (0.14, 2.9), (0.26, 2.7), (0.4, 2.4), (0.55, 2.0), (0.7, 1.55), (0.84, 1.0), (0.94, 0.5), (1, 0.0)]
SAG = (-0.84, -1.43, -0.46, 0.06)


def build():
    c = COLOURS[R]
    skin, purple, oil, yolk, keel, dark, pale = f"{R}.hide", f"{R}.vein", f"{R}.visor", f"{R}.yolk.visor", f"{R}.keel.hide", f"{R}.gill", f"{R}.claw"

    def bark(n):
        """Fibres run from the middle to the rim."""
        return None, n.math("ADD", streaks(n, 60, 0.16, 5), n.math("MULTIPLY", n.noise(1.6, 5), 0.4))

    hide(skin, c["hide"], relief=bark, depth=0.42, rough=0.5, size=1.4)
    hide(keel, c["keel"], relief=lambda n: crackle(n, 0.45, 0.04, 0.4), depth=0.25, rough=0.42, size=1.2)
    worm(purple, c["vein"])
    glaze(oil, c["bubble"], 0.22)
    glaze(yolk, c["yolk"], 0.4)
    hole(dark)
    claw(pale)
    hull = limpet(RIM, PROFILE, sag=SAG, ripple=0.4)
    m = RingMesh(R)
    shell(m, hull, skin, 0.8, [(0.94, -1.1), (0.7, -1.5), (0.35, -1.7), (0, -1.8)], sides=100)
    for d, v, size, mat, turn in (
        (-137, 0.32, (4.7, 4.1, 3.9), oil, 20), (-168, 0.44, (4.0, 3.4, 3.4), oil, 0), (153, 0.52, (3.0, 2.6, 2.4), oil, 0), (126, 0.36, (2.3, 1.7, 1.5), oil, 0),
        (104, 0.62, (1.9, 1.5, 1.3), yolk, 0), (120, 0.80, (1.5, 1.3, 1.2), oil, 0), (20, 0.42, (1.7, 1.6, 0.9), yolk, 0), (-66, 0.60, (1.9, 1.6, 1.1), oil, 30),
        (-126, 0.72, (1.7, 1.5, 1.4), oil, 0), (-118, 0.88, (1.1, 1.0, 0.9), oil, 0),
    ):
        bubble(m, hull, d, v, size, mat, skin, turn)
    for size, path in (
        (0.34, [(-60, 0.18), (-33, 0.42), (-25, 0.66), (-24, 0.84), (-30, 0.95)]),
        (0.28, [(-25, 0.66), (-14, 0.77), (-8, 0.96)]),
        (0.26, [(-32, 0.46), (-15, 0.58), (-14, 0.74)]),
        (0.22, [(-8, 0.74), (-2, 0.90), (4, 0.95)]),
        (0.32, [(30, 0.18), (32, 0.30), (30, 0.62), (24, 0.90)]),
        (0.24, [(29, 0.58), (17, 0.76), (19, 0.93)]),
        (0.32, [(95, 0.30), (86, 0.44), (68, 0.58), (54, 0.78), (52, 0.95)]),
        (0.26, [(75, 0.50), (52, 0.60), (42, 0.80), (40, 0.94)]),
        (0.24, [(62, 0.62), (68, 0.80), (76, 0.94)]),
        (0.30, [(-90, 0.30), (-88, 0.50), (-80, 0.72), (-84, 0.94)]),
        (0.26, [(-82, 0.66), (-96, 0.76), (-100, 0.94)]),
        (0.24, [(-52, 0.74), (-58, 0.86), (-46, 0.95)]),
        (0.22, [(-42, 0.56), (-44, 0.74), (-38, 0.92)]),
        # The far side, seen only as a few dark lines on the sprite.
        (0.28, [(-160, 0.68), (-154, 0.80), (-160, 0.94)]),
        (0.28, [(168, 0.68), (176, 0.80), (170, 0.95)]),
        (0.26, [(140, 0.62), (138, 0.78), (142, 0.94)]),
    ):
        vein(m, hull, path, size, purple, tip=0.35, jag=0.8)

    belly = limpet([7.7] * 8, [(0, -8.4), (0.3, -8.2), (0.55, -7.5), (0.75, -6.3), (0.9, -4.6), (0.97, -3.0), (1, -1.2)], ripple=0.3, under=True)
    bowl(m, belly, keel, sides=48)
    # Close the bowl at its last ring, inside the disc.
    m.cap(range(len(m.verts) - 48, len(m.verts)), keel)
    for d, v, size, turn in ((-24, 0.80, 0.85, 0), (4, 0.80, 0.75, 0), (66, 0.93, 0.7, 80), (170, 0.80, 0.8, 0), (-120, 0.86, 0.7, 0)):
        eye(m, belly, d, v, size, pale, turn, ring=dark)
    for path in ([(48, 0.96), (44, 0.88), (36, 0.80), (40, 0.68)], [(44, 0.88), (54, 0.80), (52, 0.70)], [(-70, 0.96), (-66, 0.84), (-74, 0.72)]):
        vein(m, belly, path, 0.26, purple, tip=0.4, jag=0.8)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_BOMBER"],
                      "inferred": ["underside of the disc", "back of the bowl and its eyes there", "veins on the far side of the disc"]})}

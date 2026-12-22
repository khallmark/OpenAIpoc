"""Alien Escort: a broad, soft disc round a tall, dented snout. Follows the
09UFO-F plate and the city sprites; one hull was fitted to both outlines."""

from saucer_parts import *

R = "alien-escort"
USES = ["saucer_parts.py"]
RIM = [21.68, 20.64, 19.5, 19.0, 19.25, 20.18, 21.51, 22.0, 21.5, 20.22, 19.06, 19.09, 19.76, 20.48, 21.24, 21.85]
PROFILE = [(0, 9.9), (0.12, 9.5), (0.19, 7.8), (0.26, 5.4), (0.34, 4.2), (0.5, 3.4), (0.7, 2.3), (0.86, 1.2), (0.95, 0.4), (1, 0.0)]
SAG = (0.74, 0.18, -0.25, 0.35)
SACS = [(-46, 0.55, 1.9, -35), (118, 0.74, 1.6, 40), (-112, 0.50, 1.3, 20)]


def build():
    c = COLOURS[R]
    skin, red, bag, dark, pale = f"{R}.hide", f"{R}.vein", f"{R}.sac.gill", f"{R}.gill", f"{R}.claw"

    def tiles(n):
        return n.cells(0.26, "DISTANCE_TO_EDGE", spread(n, n.pos, 1.0, 0.22), jitter=0.8)

    def pads(n):
        """Large sunken pads between soft, pale ridges, with a fine grain."""
        sunk = n.ramp(tiles(n), 0.0, 0.42)
        return None, n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, sunk), 1.3), n.math("MULTIPLY", n.noise(2.6, 4), 0.22))

    def hearts(n, col, r):
        edge = tiles(n)
        col = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(edge, 0.0, 0.2)), 0.42), col, rgb(c["hide"][3]))
        col = n.mix(n.math("MULTIPLY", n.ramp(edge, 0.08, 0.48), 0.72), col, rgb(c["hide"][0]))
        # Both plate and sprite show a black hollow beside the snout.
        return n.mix(n.math("MULTIPLY", n.ramp(n.attr(), 0.1, 0.8), 0.93), col, rgb(HOLE)), r

    hide(skin, c["hide"], relief=pads, depth=0.42, rough=0.34, size=2.0, after=hearts)
    worm(red, c["vein"])
    sac(bag, c["sac"])
    hole(dark)
    claw(pale)
    # The snout leans over a lump on the viewer's left and is dented on the right.
    hull = limpet(RIM, PROFILE, [(-80, 0.27, 3.2, 1.5), (75, 0.23, 3.4, -2.2), (-20, 0.13, 2.4, -0.5), *((d, v, 2.2, 0.5) for d, v, *_ in SACS)], sag=SAG, ripple=0.5)
    m = Mesh(R)
    shell(m, hull, skin, 0.9, [(0.94, -1.1), (0.7, -1.5), (0.35, -1.8), (0, -1.9)], rings=32, mask=lambda d, v: 1 - smoothstep(0.25, 1, (hull(d, v) - hull(75, 0.24)).length / 4.2))
    for d, v, size, turn in SACS:
        m.xf = frame(hull, d, v, turn)
        m.ball((0, 0, 0), (size, size * 0.5, 0.45), bag, sides=16, rings=8)
        m.xf = Matrix()
    for size, path in (
        (0.34, [(-44, 0.55), (-32, 0.48), (-18, 0.41), (-13, 0.46), (-5, 0.43)]),
        (0.36, [(-48, 0.56), (-55, 0.67), (-67, 0.76), (-66, 0.85), (-70, 0.96)]),
        (0.24, [(-66, 0.85), (-58, 0.89), (-53, 0.97)]),
        (0.34, [(-48, 0.53), (-57, 0.47), (-64, 0.40), (-72, 0.29), (-95, 0.22)]),
        (0.30, [(-112, 0.50), (-124, 0.66), (-132, 0.88)]),
        (0.30, [(-110, 0.48), (-100, 0.46), (-104, 0.60), (-114, 0.76)]),
        (0.24, [(-100, 0.48), (-91, 0.60), (-77, 0.59)]),
        (0.38, [(40, 0.24), (27, 0.42), (30, 0.60), (32, 0.76), (38, 0.86), (40, 0.98)]),
        (0.34, [(31, 0.60), (11, 0.60), (5, 0.77), (-2, 0.81), (-12, 0.81)]),
        (0.30, [(37, 0.85), (31, 0.91), (22, 0.86), (19, 0.90), (13, 0.87)]),
        (0.20, [(19, 0.90), (23, 0.97)]),
        (0.34, [(118, 0.74), (117, 0.56), (109, 0.40), (102, 0.27)]),
        (0.32, [(118, 0.74), (124, 0.86), (129, 0.95)]),
        (0.32, [(116, 0.73), (95, 0.70), (87, 0.63)]),
        (0.24, [(95, 0.70), (101, 0.80), (102, 0.90)]),
        (0.32, [(166, 0.94), (163, 0.80), (172, 0.62), (182, 0.44), (190, 0.32)]),
        (0.26, [(164, 0.80), (154, 0.71), (144, 0.64), (140, 0.72)]),
        # The far side, where no art shows the detail.
        (0.28, [(182, 0.46), (200, 0.58), (206, 0.76), (200, 0.92)]),
    ):
        vein(m, hull, path, size, red, tip=0.45, jag=0.8)
    for d, v, size, turn in ((97, 0.52, 0.62, 0), (81, 0.54, 0.7, 10), (-90, 0.86, 0.7, 50), (-25, 0.90, 0.5, 80), (-20, 0.91, 0.5, 80), (-150, 0.70, 0.45, 0), (-104, 0.31, 0.5, 70)):
        eye(m, hull, d, v, size, pale, turn, ring=dark)
    # Clusters of black openings.
    for d, v, spots in ((6, 0.86, ((-0.5, 0.3), (0.5, 0.3), (0, -0.45))), (-73, 0.95, ((0, 0),)), (160, 0.62, ((-0.5, 0), (0.5, 0)))):
        m.xf = frame(hull, d, v)
        for x, y in spots:
            m.ball((x, y, 0), (0.42, 0.36, 0.12), dark, sides=10, rings=5)
        m.xf = Matrix()
    slits(m, hull, 66, 0.78, 1.1, dark, 3, -60)
    slits(m, hull, 152, 0.88, 0.9, dark, 2, 0)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_ESCORT"],
                      "inferred": ["whole underside", "back of the snout and the veins behind it"]})}

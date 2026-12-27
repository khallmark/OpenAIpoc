"""Alien Fast Attack Ship: a steep, wrinkled hump with a ribbed shell on its
summit and a pale, stony ridge down one side. Follows the 06UFO-F plate and the
city sprites; one hull was fitted to both outlines."""

from saucer_parts import *

R = "alien-fast-attack-ship"
USES = ["saucer_parts.py"]
RIM = [19.23, 19.3, 19.25, 19.46, 19.34, 18.46, 18.07, 19.28, 20.65, 20.11, 18.44, 18.03, 19.05, 19.66, 19.28, 19.01]
PROFILE = [(0, 12.9), (0.14, 12.7), (0.26, 11.8), (0.4, 10.2), (0.55, 8.3), (0.7, 5.7), (0.84, 2.9), (0.94, 0.8), (1, 0.0)]
SAG = (0.26, 0.6, -0.37, 0.09)
RIDGE = [(102, 0.36), (94, 0.48), (86, 0.58), (78, 0.66), (88, 0.76), (100, 0.88)]


def build():
    c = COLOURS[R]
    skin, purple, wound, dark, pale, cone = f"{R}.hide", f"{R}.vein", f"{R}.gill", f"{R}.socket.gill", f"{R}.claw", f"{R}.shell.claw"

    def stone(n, col, r):
        """Broken, pale crust on the ridge."""
        crust = n.math("MULTIPLY", n.ramp(n.attr(), 0.15, 0.6), n.ramp(n.noise(1.0, 6, rough=0.7, distort=0.6), 0.44, 0.54))
        return n.mix(crust, col, n.mix(n.ramp(n.noise(2.2, 5), 0.35, 0.62), rgb(c["rock"][0]), rgb(c["rock"][1]))), n.math("SUBTRACT", r, n.math("MULTIPLY", crust, 0.12))

    def leather(n):
        """Close pebbles with dark gaps."""
        grain = n.cells(1.0, vector=spread(n, n.scaled((1.5, 1.5, 2.2)), 0.3, 0.8), jitter=0.8)
        return n.math("MULTIPLY", n.ramp(grain, 0.42, 0.66), 0.7), n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, grain), 1.1), n.math("MULTIPLY", n.noise(0.8, 6, rough=0.65), 0.8))

    hide(skin, c["hide"], relief=leather, depth=0.5, rough=0.42, size=1.5, after=stone)
    worm(purple, c["vein"])
    gill(wound, c["gill"], dark=(0.18, 0.45))
    hole(dark)
    claw(pale)

    def ribs(n, col, r):
        k = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.8, 5), 0.5), 0.5)), 0.2, 0.8)
        return n.mix(k, rgb(c["shell"][0]), rgb(c["shell"][1])), r, (n.noise(2.6, 5), 0.12)

    material(cone, c["shell"][1], 0.45, 0.0, custom=ribs, bevel=0)

    crest = [(d, v, 2.6, 0.9) for d, v in RIDGE]
    hull = limpet(RIM, PROFILE, [*crest, (-34, 0.58, 3.2, -0.5), (60, 0.42, 4.5, -0.5)], sag=SAG, ripple=0.3)
    spots = [hull(d, v) for d, v in RIDGE]
    m = Mesh(R)
    shell(m, hull, skin, 1.0, [(0.92, -1.3), (0.6, -1.9), (0.3, -2.2), (0, -2.3)],
          mask=lambda d, v: max(1 - smoothstep(0.3, 1, (hull(d, v) - p).length / 3.4) for p in spots))

    # Ribbed shell on the summit, leaning to the ship's right as on the plate.
    m.xf = Matrix.Translation(hull(-120, 0.09) - Vector((0, 0, 0.3))) @ Matrix.Rotation(math.radians(-16), 4, "Y")
    # Extend the tilted base into the hide even on its high side.
    rows = [[m.v((0, 0, -1.7))] * 80]
    for z, r, wave in ((-1.7, 3.0, 0.0), (0.0, 3.3, 0.0), (0.35, 3.45, 0.3), (0.75, 3.1, 0.3), (1.5, 2.2, 0.24), (2.2, 1.3, 0.16), (2.7, 0.55, 0.05)):
        rows.append([m.v(((r + wave * cos(TAU * i / 5)) * cos(i * TAU / 80), (r + wave * cos(TAU * i / 5)) * sin(i * TAU / 80), z), mask=0.5 + 0.5 * cos(TAU * i / 5)) for i in range(80)])
    rows.append([m.v((0, 0, 2.85))] * 80)
    m.grid(rows, cone, wrap=True)
    for k in range(18):
        a = k * TAU / 18
        m.ball((3.58 * cos(a), 3.58 * sin(a), 0.25), (0.36, 0.36, 0.28), pale, sides=8, rings=5)
    m.xf = Matrix()

    # Open wound: a spindle with a raised lip, where the veins meet.
    m.xf = frame(hull, -34, 0.58, -8)
    rows = []
    for k, (reach, z) in enumerate(((0.0, 0.2), (0.35, 0.22), (0.62, 0.3), (0.85, 0.5), (1.05, 0.34), (1.2, -0.3))):
        rows.append([m.v((3.1 * reach * cos(i * TAU / 28), 1.25 * reach * sin(i * TAU / 28) * (1 - 0.35 * cos(i * TAU / 28) ** 2), z), mask=k / 5) for i in range(28 if k else 1)] * (1 if k else 28))
    m.grid(rows, wound, wrap=True, flip=True)
    m.grid([rows[-1], [m.v((0, 0, -1.2))] * 28], wound, wrap=True, flip=True)
    m.xf = Matrix()

    for size, path in (
        (0.46, [(-25, 0.58), (-18, 0.56), (-8, 0.57), (2, 0.63), (13, 0.71), (22, 0.72), (31, 0.85), (40, 0.93)]),
        (0.46, [(-42, 0.60), (-61, 0.66), (-58, 0.54), (-70, 0.38), (-60, 0.26), (-20, 0.21), (3, 0.23)]),
        (0.32, [(-40, 0.21), (-36, 0.30), (-46, 0.36)]),
        (0.36, [(-60, 0.65), (-62, 0.78), (-68, 0.87), (-68, 0.97)]),
        (0.36, [(-20, 0.63), (-18, 0.72), (-18, 0.78), (-23, 0.90)]),
        (0.36, [(-112, 0.45), (-108, 0.60), (-88, 0.70), (-72, 0.84)]),
        (0.42, [(13, 0.71), (9, 0.79), (1, 0.82), (-8, 0.89), (-19, 0.96)]),
        (0.30, [(16, 0.27), (20, 0.40), (15, 0.50)]),
        (0.36, [(34, 0.56), (24, 0.62), (14, 0.70)]),
        (0.24, [(12, 0.80), (16, 0.91)]),
        (0.28, [(-54, 0.42), (-43, 0.45), (-47, 0.52)]),
        (0.26, [(-18, 0.72), (-8, 0.76), (-4, 0.82)]),
        # The far side, where no art shows the detail.
        (0.40, [(150, 0.28), (146, 0.46), (156, 0.62), (150, 0.80), (156, 0.95)]),
        (0.36, [(-150, 0.28), (-154, 0.46), (-144, 0.64), (-150, 0.84), (-146, 0.95)]),
        (0.26, [(156, 0.62), (170, 0.72), (172, 0.88)]),
    ):
        vein(m, hull, path, size, purple, tip=0.4, jag=0.7)
    for d, v, size, turn in ((41, 0.32, 0.75, 10), (41, 0.43, 0.75, -10), (22, 0.92, 0.9, -30), (-34, 0.77, 0.55, 70), (-29, 0.76, 0.55, 70), (-86, 0.52, 0.5, 80), (-81, 0.51, 0.5, 80),
                             (-102, 0.83, 0.6, 60), (-49, 0.91, 0.36, 80), (-47, 0.87, 0.36, 80), (-45, 0.905, 0.36, 80)):
        eye(m, hull, d, v, size, pale, turn, ring=dark)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_FAST_ATTACK_SHIP"],
                      "inferred": ["whole underside", "veins on the far side of the hull", "back of the shell on the summit"]})}

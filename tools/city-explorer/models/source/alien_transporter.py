"""Alien Transporter: a low, dimpled dome with glossy bubbles of several sizes.
Follows the 05UFO-F plate and the city sprites; one hull was fitted to both
outlines."""

from saucer_parts import *

R = "alien-transporter"
USES = ["saucer_parts.py"]
RIM = [20.4, 20.48, 19.81, 19.5, 19.99, 20.43, 20.14, 19.59, 19.44, 19.75, 20.21, 20.54, 20.39, 19.69, 19.18, 19.59]
PROFILE = [(0, 9.6), (0.14, 9.3), (0.26, 8.4), (0.4, 7.0), (0.55, 5.3), (0.7, 3.6), (0.84, 2.2), (0.94, 1.0), (1, 0.0)]
SAG = (-0.02, 0.37, 0.16, 0.54)


def build():
    c = COLOURS[R]
    skin, red, dome, dark = f"{R}.hide", f"{R}.vein", f"{R}.visor", f"{R}.gill"
    hide(skin, c["hide"], relief=lambda n: dimples(n, 0.95), depth=0.45, rough=0.36, size=1.6)
    worm(red, c["vein"])
    glaze(dome, c["bubble"])
    hole(dark)
    hull = limpet(RIM, PROFILE, sag=SAG)
    m = Mesh(R)
    shell(m, hull, skin, 1.0, [(0.93, -1.5), (0.8, -2.1), (0.45, -2.6), (0, -2.8)])
    for d, v, size, turn in (
        (-108, 0.27, (4.7, 3.3, 1.9), 6), (100, 0.33, (5.0, 3.0, 1.7), 0), (-3, 0.25, (2.7, 2.6, 1.6), -10), (46, 0.41, (2.9, 2.0, 1.4), 0),
        (-62, 0.39, (2.3, 2.1, 1.3), 25), (-48, 0.57, (1.7, 1.9, 1.1), 0), (-21, 0.59, (2.0, 1.9, 1.2), 10), (-106, 0.70, (1.4, 1.1, 0.8), 20),
        (92, 0.74, (1.6, 1.4, 0.9), 0), (150, 0.44, (1.3, 1.1, 0.8), 0),
    ):
        m.xf = frame(hull, d, v, turn - d)
        n = 20 if size[0] > 2.5 else 14
        m.ball((0, 0, 0), size, dome, sides=n, rings=n // 2 + 1)
        # A continuous rolled collar. Sink its outer wall into the curved hide.
        width = 0.09 * (size[0] + size[1]) ** 0.7 + 0.08
        rows = []
        for offset, height in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -2), (0.5, -2)):
            x, y = (r * 1.03 + width * offset for r in size[:2])
            rows.append([m.v((x * cos(i * TAU / n), y * sin(i * TAU / n), 0.05 + height * width)) for i in range(n)])
        m.grid([*rows, rows[0]], skin, wrap=True)
        m.xf = Matrix()
    for d, v, turn in ((45, 0.62, -30), (-112, 0.53, 0), (-71, 0.60, 10)):
        slits(m, hull, d, v, 0.95, dark, 3, turn)
    for d, v in ((-3, 0.67), (2, 0.66)):
        eye(m, hull, d, v, 0.42, dark, 60)
    for size, path in (
        (0.24, [(-30, 0.48), (-12, 0.48), (0, 0.50), (15, 0.58), (24, 0.71), (43, 0.76), (61, 0.80), (76, 0.88)]),
        (0.20, [(43, 0.76), (60, 0.65), (68, 0.57)]),
        (0.20, [(58, 0.78), (82, 0.64), (76, 0.52)]),
        (0.18, [(24, 0.71), (10, 0.78), (1, 0.76), (3, 0.70)]),
        (0.26, [(-92, 0.82), (-76, 0.75), (-66, 0.73), (-46, 0.73), (-38, 0.70)]),
        (0.22, [(-84, 0.78), (-84, 0.64), (-76, 0.54)]),
        (0.22, [(-67, 0.73), (-64, 0.86), (-58, 0.95)]),
        (0.20, [(-76, 0.75), (-83, 0.87), (-76, 0.95)]),
        (0.18, [(-61, 0.73), (-53, 0.85), (-41, 0.88)]),
        # The far side, where no art shows the detail.
        (0.24, [(-150, 0.60), (-160, 0.72), (-150, 0.84), (-158, 0.95)]),
        (0.22, [(140, 0.62), (152, 0.74), (146, 0.90)]),
        (0.20, [(152, 0.74), (168, 0.80), (172, 0.92)]),
    ):
        vein(m, hull, path, size, red, tip=0.45, jag=0.6)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_TRANSPORTER"],
                      "inferred": ["whole underside", "veins on the far side of the hull"]})}

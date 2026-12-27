"""Metro Multipower Plus: capped lower cones above a full-width rear axle."""

from engines import MODELS as family, drive, engine, pipe

USES = ["engines.py", "equipment_parts.py"]
NAME = "metro-multipower-plus"
LOWER_Y, STRETCH = -0.79, 0.81


def fittings(m, M):
    drive(m, M, (0, 0.40, 0.0), 0.72, 1.6, 0.40)
    for y in (-0.15, 0.95):
        m.box((-1.0, y, 0.40), (1.0, y + 0.18, 0.62), M.black, 0)
    for x in (-1.28, 1.28):
        m.lathe([(-0.06, 0.49), (0.03, 0.49), (0.13, 0.43), (0.19, 0.31), (0.22, 0)],
                M.graphite, at=(x, LOWER_Y + 2.79 * STRETCH, 0), sides=20, flow=1)

    # Flared axle ends, with a band at either shoulder of the differential.
    centre = (0, 2.04, -0.90)
    half = [(0.42, 0.66), (0.53, 0.62), (0.83, 0.45), (1.17, 0.32),
            (1.50, 0.29), (1.87, 0.37), (1.90, 0.44), (2.16, 0.44), (2.20, 0.41)]
    m.lathe([(-x, r) for x, r in reversed(half)] + half, M.brass, axis="x", at=centre, sides=18)
    for x in (-0.44, 0.44):
        m.lathe([(x - 0.04, 0.68), (x + 0.04, 0.68)], M.copper, axis="x", at=centre, sides=18)
    m.ball((0, 2.61, -0.90), 0.29, M.steel, sides=12, rings=6)
    pipe(m, M.black, [(0, 1.00, 0), centre], 0.17)


cores = [(x, LOWER_Y, 0, 0.82, STRETCH) for x in (1.28, -1.28)] + [(0, -0.12, 1.60, 1.23, 0.91)]
make = engine(NAME, cores, extra=fittings, metro=True, tail="brass", sides=24, slim=20)
MODELS = {NAME: (make, family[NAME][1])}

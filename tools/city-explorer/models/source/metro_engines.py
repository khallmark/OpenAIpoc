"""Metro road engines with the landing gear deployed, as in the UFOpaedia.

The icons omit the outboard pads and pipes. Keep them within the cell layout
by scaling the turbine and drive assembly with them. The Roadhog's two discs
are under a single turbine, in line rather than abreast.
"""

from engines import MODELS as family, drive, engine, pad, pipe

USES = ["engines.py", "equipment_parts.py"]


def roadhog(m, M):
    for y in (-0.87, 0.87):
        pad(m, M, (0, y, -0.85), 0.57, "brass")
        pipe(m, M.steel, [(0, y, -0.65), (0, y, -0.32)], 0.13)


def roadgrav(m, M):
    drive(m, M, (-0.65, 0.04, -0.09), 0.60, 1.04, 0.37, "copper")
    pipe(m, M.steel, [(-0.62, -0.31, -0.10), (-0.28, -0.36, -0.10), (0, -0.36, 0)])
    for s in (-1, 1):
        x = s * 1.17
        pipe(m, M.brass, [(0.16, -0.32, -0.12), (x * 0.67, -0.42, -0.15), (x * 0.67, -0.91, -0.15), (x, -0.91, -0.15), (x, -0.91, -0.37)], 0.06)
        pipe(m, M.brass, [(0.16, 0.19, -0.12), (x * 0.67, 0.23, -0.15), (x * 0.67, 1.14, -0.15), (x, 1.14, -0.15), (x, 1.14, -0.37)], 0.06)
        for y in (-0.91, 1.14):
            pad(m, M, (x, y, -0.57), 0.29, "brass")


def turbograv(m, M):
    drive(m, M, (0, -1.02, -0.04), 0.42, 1.08, 0.34, "copper")
    for s in (-1, 1):
        x = s * 1.18
        pipe(m, M.steel, [(0, -1.42, -0.10), (s * 0.60, -1.42, -0.10), (x, -1.42, -0.10), (x, -1.42, -0.30)], 0.055)
        pipe(m, M.brass, [(s * 0.08, -0.58, -0.08), (s * 0.08, 1.76, -0.08), (s * 0.13, 1.86, -0.08), (x, 1.86, -0.08), (x, 1.86, -0.30)], 0.05)
        for y in (-1.42, 1.86):
            pad(m, M, (x, y, -0.49), 0.28, "brass")


def powergrav(m, M):
    for s in (-1, 1):
        x = s * 1.03
        drive(m, M, (x, -0.51, -0.10), 0.68, 1.54, 0.48)
        pipe(m, M.brass, [(s * 0.40, -1.04, -0.16), (x, -1.04, -0.17), (x, -2.05, -0.17), (x, -2.05, -0.42)], 0.075)
        pipe(m, M.brass, [(x, 0.18, -0.17), (x, 2.47, -0.17), (x, 2.47, -0.42)], 0.075)
        for y in (-2.05, 2.47):
            pad(m, M, (x, y, -0.61), 0.41, "brass")


MODELS = {}
for name, cores, fittings in (
    ("metro-roadhog", [(0, -0.12, 0, 0.54, 0.55)], roadhog),
    ("metro-roadgrav", [(0.16, -0.24, 0, 0.50, 0.44)], roadgrav),
    ("metro-turbograv", [(x, -0.94, 0, 0.41, 0.46) for x in (0.62, -0.62)], turbograv),
    ("metro-powergrav", [(0, -0.48, 0, 0.67, 0.91)], powergrav),
):
    sides = {"metro-roadhog": 48, "metro-turbograv": 24}.get(name, 32)
    make = engine(name, cores, extra=fittings, metro=True, cowl="steel" if name == "metro-powergrav" else "brass",
                  sides=sides, busy=len(cores) == 1)
    MODELS[name] = make, family[name][1]

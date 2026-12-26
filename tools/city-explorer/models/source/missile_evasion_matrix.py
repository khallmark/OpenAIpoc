"""The four jade fins enclose grey webs all the way to the mounting plane."""

from equipment_parts import *
from field_devices import MODELS as family, web

USES = ["equipment_parts.py", "field_devices.py"]
NAME = "missile-evasion-matrix"


def make():
    M = coat(NAME, "jade", "steel", "black", "chrome")
    grey = web(NAME)
    m = Mesh(NAME)
    m.lathe([(0, 0.49), (0.60, 0.49), (0.62, 0.57), (0.99, 0.57)], M.jade, axis="z", sides=36)
    for k in range(3):
        z = 0.62 + 0.13 * k
        m.lathe([(z, 0.54), (z, 0.59), (z + 0.03, 0.60), (z + 0.06, 0.59), (z + 0.06, 0.54)], grey, axis="z", sides=36, caps=False, flow=1)
    dome = [(0.98 + 0.58 * sin(t), 0.59 * cos(t)) for t in (pi / 2 * k / 12 for k in range(13))]
    m.lathe([(0.96, 0.55), *dome], M.steel, axis="z", sides=36, flow=1)
    for i in range(4):
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Z")
        m.prism([(0.37, 0), (1.27, 0), (0.47, 0.68), (0.37, 0.68)], -0.215, 0.215, grey, axis="y", bevel=0.01)
        # Crown the outer face, then close the lip, underside and ends.
        rows = []
        for x, z in ((1.27, 0), (0.86, 0.36), (0.47, 0.68)):
            row = [m.v((x + 0.05 * cos(u * 1.4), 0.22 * u, z)) for u in (-1, -0.5, 0, 0.5, 1)]
            rows.append(row + [m.v((x - 0.04, y, z)) for y in (0.22, -0.22)])
        m.grid(rows, M.jade, wrap=True, smooth=False)
        m.cap(rows[0], M.jade, flip=True)
        m.cap(rows[-1], M.jade)
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Z")
        d = Vector((0.66, 0, 0.75)).normalized()
        a = Vector((0, 0, 0.98)) + d * 0.54
        tip = Vector((1.315, 0, 2.49))
        m.tube([a, a + d * 0.07], 0.058, M.black, sides=12)
        m.tube([a, tip], 0.022, M.chrome, sides=8, caps=False)
        m.ball(tip, 0.065, M.steel, sides=14, rings=8)
    finish([m.object()])


MODELS = {NAME: (make, family[NAME][1])}

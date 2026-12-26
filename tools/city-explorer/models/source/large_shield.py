"""Standalone large shield with recessed belt ribs and twelve ports."""

from equipment_parts import *
from field_devices import MODELS as family

USES = ["field_devices.py", "equipment_parts.py"]


def large_shield():
    """Two jade cones on a belt of glowing ports, with a knurled knob at each end."""
    p = "large-disruption-shield"
    M = coat(p, "jade", "steel", "black", "graphite", "coal")
    m = Mesh(p)
    c = (0, 0, 1.42)
    # The belt.
    m.lathe([(-0.30, 1.22), (0.30, 1.22)], M.black, axis="x", at=c, sides=32, caps=False, flow=1)
    for s in (-1, 1):
        m.lathe([(s * 0.20, 1.20), (s * 0.20, 1.37), (s * 0.27, 1.42), (s * 0.40, 1.42), (s * 0.50, 1.34), (s * 0.50, 1.26)], M.steel, axis="x", at=c, sides=32, caps=False, flow=s)
        m.lathe([(s * 0.48, 1.30), (s * 0.56, 1.26), (s * 1.10, 0.76), (s * 1.50, 0.38)], M.jade, axis="x", at=c, sides=32, caps=False, flow=s)
        m.lathe([(s * 1.50, 0.38), (s * 1.50, 0.42), (s * 1.54, 0.40), (s * 1.56, 0.30), (s * 1.74, 0.30)], M.steel, axis="x", at=c, sides=32, caps=False, flow=s)
        n, rows = 48, []
        for x, r, k in ((1.72, 0.30, 0), (1.73, 0.42, 1), (1.78, 0.46, 1), (2.10, 0.46, 1), (2.15, 0.42, 1), (2.16, 0.34, 0), (2.19, 0.30, 0), (2.19, 0.0, 0)):
            rows.append([m.v((s * x, (r - 0.03 * k * (i % 2)) * cos(i * TAU / n), c[2] + (r - 0.03 * k * (i % 2)) * sin(i * TAU / n))) for i in range(n)])
        m.grid(rows, M.steel, wrap=True, smooth=False, flip=s < 0)
    # Six ports on the visible half of the belt. Sink the ribs into the drum.
    ports = 12
    for i in range(ports):
        m.xf = Matrix.Translation(c) @ Matrix.Rotation((i + 0.5) * TAU / ports, 4, "X")
        m.lathe([(1.17, 0.265), (1.36, 0.265), (1.38, 0.255), (1.38, 0.155), (1.30, 0.15), (1.30, 0.0, M.black)], M.steel, axis="z", sides=16, caps=False, flow=1)
        m.box((-0.115, -0.115, 1.28), (0.115, 0.115, 1.315), M.coal, 0)
        for j in range(4):
            # Notches that cut the ring into four, as on the plate.
            a = (j + 0.5) * TAU / 4
            keep = m.xf
            m.xf = keep @ Matrix.Rotation(a, 4, "Z")
            m.box((0.165, -0.034, 1.36), (0.245, 0.034, 1.386), M.black, 0)
            m.xf = keep
        m.xf = m.xf @ Matrix.Rotation(TAU / (2 * ports), 4, "X")
        for x in (-0.09, 0.0, 0.09):
            m.box((x - 0.025, -0.10, 1.19), (x + 0.025, 0.10, 1.29), M.graphite, 0)
        m.xf = Matrix()
    finish([m.object()])


MODELS = {"large-disruption-shield": (large_shield, family["large-disruption-shield"][1])}

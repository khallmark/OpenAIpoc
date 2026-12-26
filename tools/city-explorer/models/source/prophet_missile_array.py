"""Prophet: a pair of stepped tube banks on an open, perforated carrier.

Show the carrier folded between the banks, as in the equipment icon. The
plate shows the rams extended. The foremost pair supplies the shot origins.
"""

from equipment_parts import *
from missiles import MARKS, MODELS as family

USES = ["equipment_parts.py", "missiles.py"]
NAME = "prophet-missile-array"


def make():
    M = coat(NAME, "black", "graphite", "warhead", "chrome")
    steel = worked(NAME, "body", "steel", *MARKS["prophet"])
    rail = worked(NAME, "rail", "graphite", pierced(0.20, 0.045, -0.42), pierced(0.20, 0.045, -1.71))
    bank = Mesh("tube_l")
    pitch = 0.51
    for k in range(4):
        at, front = (0, 0, -0.42 - 0.44 * k), -1.38 - 0.27 * k
        bank.lathe([(2.12, 0), (2.15, 0.14), (2.05, 0.204), (front + 0.05, 0.204),
                    (front, 0.195), (front, 0.165, M.black), (front + 0.35, 0.16, M.black),
                    (front + 0.35, 0)], steel, at=at, sides=20, caps=False, flow=-1)
        bank.lathe([(front + 0.36, 0.13), (front + 0.20, 0.09), (front + 0.08, 0)], M.warhead, at=at, sides=12, caps=False)
        for y in (0, 1.70):
            bank.lathe([(y, 0.19), (y + 0.01, 0.22), (y + 0.10, 0.22), (y + 0.11, 0.19)], M.graphite, at=at, sides=20, caps=False)
    tubes = bank.object()
    # Both banks share this bake. Keep the carrier's shadow off the opposite outer face.
    tubes.location.x = 50
    m = Mesh("carrier")
    for s in (-1, 1):
        lo, hi = sorted((s * 0.22, s * 0.32))
        for z in (-0.42, -1.71):
            m.box((lo, -1.23, z - 0.085), (hi, 1.89, z + 0.085), rail, 0.012)
        for y in (-1.16, 0.055, 1.755):
            m.box((lo, y - 0.07, -1.64), (hi, y + 0.07, -0.49), M.graphite, 0.01)
        for y, end in ((-1.16, 0.055), (1.755, 0.055)):
            m.tube([(s * 0.26, y, -1.66), (s * 0.26, end, -0.47)], 0.044, M.chrome, sides=8)
    for y in (0.055, 1.755):
        m.box((-0.24, y - 0.09, -0.52), (0.24, y + 0.09, -0.32), M.black, 0.02)
        m.lathe([(-0.24, 0.08), (0.24, 0.08)], M.chrome, axis="x", at=(0, y, -1.69), sides=12)
    m.box((-0.16, -0.95, -0.40), (0.16, 1.80, 0), M.black, 0.05)
    finish([m.object(), tubes], (0, front, at[2]))
    tubes.location.x = pitch
    place(tubes, "tube_r", (-pitch, 0, 0))


MODELS = {NAME: (make, family[NAME][1])}

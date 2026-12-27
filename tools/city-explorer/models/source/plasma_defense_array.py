"""Twin plasma guns on the retracting pedestal of the UFOpaedia cutaway.
The case mounts against the belly of a craft, so the lift extends down.
"""

from equipment_parts import *
from gun_pods import MODELS as family, body, plasma

USES = ["equipment_parts.py", "gun_pods.py"]
NAME = "plasma-defense-array"


def make():
    M = coat(NAME, "steel", "black", "chrome", "graphite", "plasma", "cable")
    r, c = 0.41, (0, 0, -1.43)
    M.shell = worked(NAME, "shell", "steel", panel(-0.02, 1.05, 13, 52, r, c[2], 0.010),
                     seam(1.27, 0.008), rivets(1.31, 18, r * 0.93, r * 0.03, c[2]), custom=None, wear=None)
    M.nameplate = f"{NAME}.nameplate.paint"
    material(M.nameplate, 0xF2F3F6, 0.5, 0.0, bevel=0)
    gun = Mesh("gun_l")
    body(gun, M, 0.10, -1.34, r, c, 28)
    plasma(gun, M, 1.46, 0.10, r, c)
    left = gun.object()
    left.location.z = 50

    m = Mesh("saddle")
    m.box((-0.93, -0.52, -0.40), (0.93, 1.43, 0), M.black, 0.04)
    m.box((-0.83, -0.42, -0.44), (0.83, 1.32, -0.39), M.graphite, 0.02)
    m.lathe([(-0.42, 0.29), (-0.51, 0.29), (-0.54, 0.21), (-0.86, 0.21), (-0.91, 0.27), (-1.02, 0.27)], M.chrome, axis="z", at=(0, 0.53, 0), sides=24)
    m.box((-0.60, 0.24, -1.20), (0.60, 0.82, -0.95), M.graphite, 0.05)
    # Hinged lid clears the stepped tail plugs as the guns extend.
    m.lathe([(-0.91, 0.08), (0.91, 0.08)], M.chrome, axis="x", at=(0, 1.43, -0.40), sides=12)
    m.box((-0.93, 1.41, -2.25), (0.93, 1.50, -0.40), M.graphite, 0.025)
    m.box((-0.87, 1.39, -2.19), (0.87, 1.42, -0.48), M.black, 0.01)
    for s in (-1, 1):
        x = s * 0.62
        m.box((x - 0.11, -0.54, -0.38), (x + 0.11, -0.50, -0.12), M.steel, 0.015)
        m.tube([(x, -0.25, -0.43), (x, -0.05, -0.53), (s * 0.28, 0.22, -0.58),
                (s * 0.19, 0.34, -0.76), (s * 0.18, 0.41, -0.98)], 0.025, M.cable, sides=8)
        m.tube([(x, 1.42, -1.12), (x, 0.99, -0.42)], 0.035, M.steel, sides=8)
    finish([m.object(), left], (0, -1.46, c[2]))
    left.location = (0.48, 0, 0)
    place(left, "gun_r", (-0.48, 0, 0))


MODELS = {NAME: (make, family[NAME][1])}

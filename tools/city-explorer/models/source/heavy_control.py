"""Three control modules under a T bracket."""

from equipment_parts import *
from weapons_control import box, strap, coupling, finish_box, SNUG, TALL, MODELS as family

USES = ["weapons_control.py", "equipment_parts.py"]


def heavy():
    p = "heavy-weapons-control"
    M = coat(p, "steel", "graphite", "black", "chrome", "white", "label")
    # Plain metal, with the joint between the shell's front and top and a hatch on each cheek.
    M.steel = worked(p, "shell", "steel", seam(-0.36, 0.010), custom=None, grime=(0x3A3B40, 0.45))
    M.graphite = worked(p, "cheek", "graphite", hatch((-0.34, 0.42), (0.42, 1.28), (1, 2)), custom=None)
    module = box(M, True)
    top, line = 1.575 * TALL, 1.02 * TALL
    m = Mesh("bracket")
    # The plate turns the front grille towards the right-hand box.
    homes = [Matrix.Translation((s * 1.02, 0.72, 0)) for s in (1, -1)]
    homes.append(Matrix.Translation((-0.14, -0.94, 0)) @ Matrix.Rotation(pi / 2, 4, "Z"))
    strap(m, M, (-1.30, 0.70), (1.30, 0.70), top)
    strap(m, M, (-0.10, -1.22), (-0.10, 0.46), top + 0.002)
    coupling(m, M, (-0.44, 0.62, line), (0.44, 0.62, line))
    coupling(m, M, (-0.04, -0.36, line), (-0.04, 0.62, line))
    parts = [module, m.object()]
    # The icon fits all three into two cells, so they are smaller.
    for ob in parts:
        ob.data.transform(Matrix.Scale(SNUG, 4))
    homes = [Matrix.Translation(h.to_translation() * SNUG) @ h.to_3x3().to_4x4() for h in homes]
    # All boxes share one map, so the bracket may not shade the first.
    module.location.z = 50
    finish_box(parts)
    module.matrix_world = homes[0]
    for k, home in enumerate(homes[1:]):
        place(module, f"module_{k + 2}").matrix_world = home


MODELS = {"heavy-weapons-control": (heavy, family["heavy-weapons-control"][1])}

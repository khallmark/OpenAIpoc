"""Plasma Multi-System: a hinged wedge with four ball turrets (plate V21;
VEHEQUIP icon 4).

Air weapons hang below their mount, so the base frame that stands on the
plate's blueprint is turned over here: the wedge swings down out of the hull."""

from equipment_parts import *

USES = ["equipment_parts.py"]
S = 0.00614  # city units per plate pixel; the icon's length


def turret(m, M, at, r, aim, guns):
    """Silver ball with a dark socket and black prongs. aim turns it from
    straight ahead towards a side, in degrees."""
    keep = m.xf.copy()
    m.xf = keep @ Matrix.Translation(at)
    m.ball((0, 0, 0), r, M.steel, sides=26, rings=16)
    m.xf = m.xf @ Matrix.Rotation(math.radians(aim), 4, "Z")
    m.lathe([(-r * 0.84, r * 0.46), (-r * 1.04, r * 0.40), (-r * 1.04, r * 0.30), (-r * 0.95, r * 0.26), (-r * 0.95, 0.0)], M.black, sides=20, caps=False)
    for x, z in guns:
        long = 0.62
        m.lathe([(-r * 0.90, 0.055), (-r - long * 0.45, 0.055), (-r - long * 0.47, 0.036), (-r - long, 0.036), (-r - long, 0.0)], M.gunmetal, at=(x, 0, z), sides=8, caps=False)
    m.xf = keep


def make():
    p = "plasma-multi-system"
    M = coat(p, "steel", "white", "black", "gunmetal", "chrome", "vine", "warning")
    m = Mesh(p)
    m.xf = Matrix.Rotation(pi, 4, "Y")
    at = lambda px, py: (-(px - 1268) * S, (1370 - py) * S)  # plate to (y, z)
    w = 0.95
    m.prism([at(*q) for q in ((1062, 1340), (1078, 1300), (1115, 1250), (1185, 1195), (1325, 1130), (1375, 1235), (1215, 1285), (1075, 1346))], -w, w, M.white, bevel=0.03)
    # Two turrets in the front face and one on each cheek.
    fy, fz = at(1356, 1172)
    # The viewer uses the two gun origins to split the shared muzzle flash.
    front = Mesh("gun_l")
    turret(front, M, (0, 0, 0), 0.37, 0, ((-0.10, 0.05), (0.10, -0.05)))
    gun = front.object()
    gun.location = (0.47, fy, -fz)
    for s in (-1, 1):
        cy, cz = at(1290, 1190)
        side = s * (w + 0.02)
        m.lathe([(side - s * 0.05, 0.42), (side + s * 0.02, 0.42), (side + s * 0.02, 0.36)], M.white, axis="x", at=(0, cy, cz), sides=32, flow=s)
        turret(m, M, (side, cy, cz), 0.38, 0, ((s * 0.12, 0.0),))
        # Base bar with a hinge at the back, and the ram that lifts the wedge.
        a, b = sorted((s * 0.72, s * 0.86))
        y0, z0 = at(1250, 1378)
        y1, z1 = at(1060, 1364)
        m.box((a, y0, 0.0), (b, y1, 0.09), M.white, 0.02)
        for px, py in ((1072, 1350), (1239, 1352)):
            y, z = at(px, py)
            m.lathe([(a - 0.02, 0.075), (b + 0.02, 0.075)], M.white, axis="x", at=(0, y, z), sides=10)
        lo, hi = Vector((s * 0.79, *at(1239, 1352))), Vector((s * 0.79, *at(1342, 1250)))
        m.tube([lo, lo.lerp(hi, 0.55)], 0.055, M.black, sides=8)
        m.tube([lo.lerp(hi, 0.5), hi], 0.032, M.chrome, sides=8)
        m.ball(hi, 0.06, M.white, sides=8, rings=5)
        # Warning plate on the cheek.
        y, z = at(1147, 1292)
        keep = m.xf.copy()
        m.xf = keep @ Matrix.Translation((s * w, y, z)) @ Matrix.Rotation(math.radians(-20), 4, "X")
        lo_, hi_ = sorted((-s * 0.01, s * 0.012))
        m.box((lo_, -0.17, -0.075), (hi_, 0.17, 0.075), M.warning, 0)
        m.xf = keep
    for px in (1068, 1240):
        y, _ = at(px, 0)
        m.box((-0.80, y - 0.05, 0.0), (0.80, y + 0.05, 0.08), M.white, 0.02)
    # Junction box and the green cable to the wedge.
    y, _ = at(1085, 0)
    m.box((-0.13, y - 0.12, 0.03), (0.13, y + 0.10, 0.22), M.black, 0.02)
    m.tube([(0.0, *at(q, r_)) for q, r_ in ((1100, 1348), (1125, 1338), (1150, 1345), (1165, 1330), (1160, 1300))], 0.03, M.vine, sides=6)
    m.xf = Matrix()
    finish([m.object(), gun], (0, fy - 0.99, -fz))
    place(gun, "gun_r", (-0.47, fy, -fz))


MODELS = {
    "plasma-multi-system": (make, pod([2, 2], "weapon", "PLASMA_MULTI-SYSTEM", inferred=["hangs with its frame uppermost"])),
}

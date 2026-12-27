"""Ball turrets for ground vehicles: one domed shield with one or two 40 mm guns
(the turret plates; VEHEQUIP icons 24 and 25).

A turret stands on its mount. The origin is the middle of its cells, on the
deck, so the shield sits a little behind it and the barrel ends at the front
edge. The icons set the shield's width and how far the barrel reaches."""

from equipment_parts import *

USES = ["equipment_parts.py"]
R = 1.095
BACK = 0.42  # from the middle of the cells to the middle of the shield
DOME = [(0.0, 0.70), (0.38, 0.665), (0.70, 0.56), (0.92, 0.40), (1.04, 0.24), (R, 0.10)]  # radius, height


def surf(x, y):
    """Height of the shield above the deck."""
    d = min(math.hypot(x, y), R)
    return next(lerp(h0, h1, (d - r0) / (r1 - r0)) for (r0, h0), (r1, h1) in zip(DOME, DOME[1:]) if d <= r1)


def shield(m, M, inner):
    """inner: half the width of the strip that the guns take up."""
    m.lathe([(h, r) for r, h in reversed(DOME)], M.steel, axis="z", sides=36, caps=False, flow=1)
    m.lathe([(0.0, 0.0), (0.0, 0.92), (0.0, 0.92), (0.07, 0.94), (0.07, R), (0.10, R)], M.black, axis="z", sides=36, caps=False, flow=1)
    for s in (-1, 1):
        # Bright band across the shield with one round light on each side.
        rows = []
        for k in range(8):
            x = lerp(inner - 0.06, R * 0.985, k / 7)
            lift = 0.028 if k < 7 else -0.02
            rows.append([m.v((s * x, y, surf(x, y) + e)) for y, e in ((-0.15, -0.03), (-0.15, lift), (0.15, lift), (0.15, -0.03))])
        m.grid(rows, M.chrome, wrap=True, smooth=False, flip=s > 0)
        m.cap(rows[0], M.chrome, flip=s < 0)
        m.cap(rows[-1], M.chrome, flip=s > 0)
        x = lerp(inner, R, 0.52)
        m.ball((s * x, 0, surf(x, 0) + 0.03), (0.075, 0.075, 0.045), M.white, sides=10, rings=5)
        for x_ in (inner + 0.05, R * 0.90):
            for y in (-0.10, 0.10):
                m.lathe([(-0.06, 0.030), (0.045, 0.026), (0.045, 0.0)], M.black, axis="z", at=(s * x_, y, surf(x_, y) + 0.015), sides=6, flow=1)
        # Cooling slots over the rear quarter.
        for k in range(6):
            x = lerp(inner + 0.07, R * 0.90, k / 5)
            far = math.sqrt(max(0.02, (R * 0.96) ** 2 - x * x))
            ys = [lerp(0.24, far, i / 4) for i in range(5)]
            m.tube([(s * x, y, surf(x, y) + 0.012) for y in ys], 0.024, M.black, sides=5)


def gun(m, M, x, w, sight):
    """w is the radius of the housing."""
    at = (x, 0, 0.62)
    k = w / 0.40
    m.lathe([(1.00, 0.0), (0.97, 0.05 * k), (0.80, 0.13 * k), (0.45, 0.26 * k), (0.05, 0.35 * k), (-0.38, 0.40 * k), (-0.60, 0.40 * k), (-0.63, 0.37 * k), (-0.63, 0.24 * k)], M.steel, at=at, sides=18)
    m.lathe([(-0.60, 0.27 * k), (-0.98, 0.27 * k), (-1.01, 0.24 * k), (-1.01, 0.10 * k)], M.black, at=at, sides=14)
    for i in range(8):
        # Bright vents in the black sleeve.
        a = (i + 0.5) * TAU / 8
        for y in (-0.71, -0.86):
            m.ball((x + 0.262 * k * cos(a), y, at[2] + 0.262 * k * sin(a)), 0.035 * k + 0.01, M.white, sides=5, rings=3)
    m.lathe([(-0.98, 0.135 * k), (-1.46, 0.135 * k), (-1.47, 0.115 * k)], M.steel, at=at, sides=14)
    for i in range(5):
        # Slanted recoil hooks over the barrel.
        y = -1.08 - 0.085 * i
        arc = [(x + 0.19 * k * cos(a), y - 0.055 * a, at[2] + 0.19 * k * sin(a)) for a in (pi * j / 5 for j in range(6))]
        m.tube([(x + 0.09 * k, y, at[2]), *arc, (x - 0.09 * k, y - 0.055 * pi, at[2])], 0.018, M.chrome, sides=5)
    m.lathe([(-1.46, 0.115 * k), (-1.64, 0.115 * k)], M.black, at=at, sides=12)
    m.lathe([(-1.62, 0.12 * k), (-1.63, 0.155 * k), (-1.77, 0.155 * k), (-1.78, 0.12 * k)], M.chrome, at=at, sides=14)
    m.lathe([(-1.77, 0.135 * k), (-1.92, 0.135 * k), (-1.92, 0.075 * k), (-1.80, 0.07 * k), (-1.80, 0.0)], M.black, at=at, sides=14)
    if sight:
        m.prism([(-1.76, at[2] + 0.12), (-1.76, at[2] + 0.34), (-1.72, at[2] + 0.38), (-1.68, at[2] + 0.34), (-1.64, at[2] + 0.12)], x - 0.035, x + 0.035, M.white, bevel=0.01)


def turret(p, places, w, sight):
    def make():
        M = coat(p, "steel", "black", "chrome", "white")
        M.steel = worked(p, "shell", "steel", custom=None)
        m = Mesh(p)
        m.xf = Matrix.Translation((0, BACK, 0))
        shield(m, M, max(places) + w)
        tip = (0, BACK - 1.92, 0.62)
        if len(places) == 1:
            gun(m, M, 0, w, sight)
            finish([m.object()], tip)
        else:
            # effects.js reads the two flash offsets from the gun nodes.
            barrel = Mesh("gun_l")
            barrel.xf = m.xf.copy()
            gun(barrel, M, 0, w, sight)
            left = barrel.object()
            left.location.x = places[0]
            place(left, "gun_r", (places[1], 0, 0))
            finish([m.object(), left], tip)
    return make


MODELS = {
    "40mm-auto-cannon-turret": (turret("40mm-auto-cannon-turret", (0,), 0.40, True), pod([2, 2], "weapon", "40MM_AUTO_CANNON_TURRET", inferred=["flat underside"])),
    "airguard-anti-air-cannon": (turret("airguard-anti-air-cannon", (0.245, -0.245), 0.225, False), pod([2, 2], "weapon", "AIRGUARD_ANTI-AIR_CANNON", inferred=["flat underside"])),
}

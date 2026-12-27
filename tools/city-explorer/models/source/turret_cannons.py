"""Turret cannons for the Griffon: one cradle, three guns (plates 23TANK2 to
23TANK4; VEHEQUIP icons 27 to 29).

A turret stands on its mount. The origin is the middle of the cradle's foot,
on the deck, and the gun is its own node with its origin on the trunnion, so a
viewer can raise it. Lengths are read off the side blueprints, whose scale
comes from the gun and cradle in the Griffon's city sprites."""

from equipment_parts import *

USES = ["equipment_parts.py"]
U = 0.0163  # city units per blueprint pixel, on a plate enlarged four times
MISSILE_HEIGHT = 13 * U
AXIS = Vector((0, -75 * U, 180 * U))  # trunnion, seen from the mount
along = lambda rows: [(-f * U, r * U, *mat) for f, r, *mat in rows]


def cradle(M, skin, hub):
    """Two slanted cheeks on a flared foot. hub(m, M, side) adds the trunnion cap.
    The foot fits the Griffon's deck, which is 5.2 units wide between the tracks."""
    m = Mesh("cradle")
    m.xf = Matrix.Translation(AXIS)
    at = lambda f, z: (-f * U, z * U)
    for s in (-1, 1):
        lo, hi = sorted((s * 98 * U, s * 140 * U))
        m.prism([at(155, 107), at(-5, 107), at(-270, -124), at(87, -124)], lo, hi, skin, bevel=0.07)
        m.lathe([(s * 60 * U, 42 * U), (s * 105 * U, 42 * U)], M.gunmetal, axis="x", sides=16)
        hub(m, M, s)
        # Four bolts along the lower edge of each cheek.
        for f in (50, -40, -130, -210):
            m.lathe([(s * 136 * U, 9 * U), (s * 146 * U, 8 * U), (s * 146 * U, 0)], M.gunmetal, axis="x", at=(0, -f * U, -106 * U), sides=8, caps=False, flow=s)
    # Foot: a low pyramid over the turret ring, and the block between the cheeks.
    rows = [[m.v((x * w * U, -f * U, z * U)) for x, f in ((-1, a), (1, a), (1, b), (-1, b))] for w, a, b, z in ((143, 92, -275, -122), (158, 155, -305, -168), (158, 155, -305, -180))]
    m.grid(rows, skin, wrap=True, smooth=False, flip=True)
    m.cap(rows[0], skin, flip=False)
    m.cap(rows[-1], M.black, flip=True)
    m.box((-102 * U, -45 * U, -126 * U), (102 * U, 225 * U, -92 * U), M.black, 0.05)
    return m.object()


def cap(m, M, s, r):
    """The bright disc on the end of the trunnion."""
    m.lathe([(s * 150 * U, r * U), (s * 167 * U, r * U), (s * 170 * U, (r - 4) * U), (s * 170 * U, 0)], M.chrome, axis="x", sides=24, caps=False, flow=s)


def gear(m, M, s):
    """The Rumble Cannon's toothed collar."""
    m.lathe([(s * 136 * U, 62 * U), (s * 160 * U, 62 * U), (s * 160 * U, 40 * U)], M.bronze, axis="x", sides=24, caps=False, flow=s)
    for i in range(12):
        m.xf = Matrix.Translation(AXIS) @ Matrix.Rotation(i * TAU / 12, 4, "X")
        lo, hi = sorted((s * 136 * U, s * 158 * U))
        m.box((lo, -11 * U, 54 * U), (hi, 11 * U, 74 * U), M.bronze, 0.03)
    m.xf = Matrix.Translation(AXIS)
    cap(m, M, s, 48)


def collar(skin):
    """An eight-sided collar, as on the other two."""
    def hub(m, M, s):
        m.lathe([(s * 136 * U, 76 * U), (s * 154 * U, 74 * U), (s * 160 * U, 66 * U), (s * 160 * U, 40 * U)], getattr(M, skin), axis="x", sides=8, caps=False, flow=s)
        cap(m, M, s, 48)
    return hub


def lamp(m, M, f, z, reach):
    """A red lamp on a bent pipe above the gun; f is where the pipe starts."""
    m.tube([(0, -(f + a) * U, (z + b) * U) for a, b in ((0, -20), (12, -9), (27, -2), (45, 0), (reach, 0))], 4 * U, M.chrome, sides=8, caps=False)
    m.lathe([(-(f + reach + a) * U, r * U) for a, r in ((-12, 0), (-10, 7), (4, 10), (40, 10), (54, 6), (77, 5), (77, 0))], M.red, at=(0, 0, z * U), sides=12, caps=False)


def rumble_gun(M):
    """Bronze octagonal housing, a black stepped barrel and, above the muzzle,
    a spike and the lamp."""
    m = Mesh("gun")
    # Housing: flat top, chamfers and a V belly. The front face leans forward.
    ring = [(38, 82), (82, 40), (82, -34), (36, -80), (-36, -80), (-82, -34), (-82, 40), (-38, 82)]
    rows = []
    for f, lean, k in ((-105, 0, 0.90), (-92, 0, 1), (32, 0, 1), (32, 0, 0.965), (246, 0.18, 0.965), (256, 0.18, 0.88)):
        rows.append([m.v((x * k * U, -(f + lean * z) * U, z * k * U)) for x, z in ring])
    m.grid(rows, M.bronze, wrap=True, smooth=False, flip=True)
    m.cap(rows[0], M.umber, flip=False)
    m.cap(rows[-1], M.umber, flip=True)
    m.box((-52 * U, 95 * U, -56 * U), (52 * U, 205 * U, 60 * U), M.umber, 0.12)
    # Collar and three barrel steps, with grooves between them, then an open bore.
    m.lathe(along(((235, 62), (262, 74), (300, 74), (306, 60), (338, 59), (340, 54), (346, 54), (348, 58), (366, 57), (368, 52), (374, 52),
                   (376, 56), (430, 53), (486, 47), (489, 41), (516, 39), (521, 36), (521, 20, M.black), (516, 18, M.black), (450, 18, M.black), (450, 0))), M.gunmetal, sides=24, caps=False)
    m.lathe(along(((436, 9), (446, 13), (520, 13), (625, 0))), M.bronze, at=(0, 0, 32 * U), sides=12, caps=False)
    for i in range(6):
        # Long vents in the first step of the barrel.
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 6, 4, "Y")
        m.box((-6 * U, -336 * U, 55 * U), (6 * U, -310 * U, 62 * U), M.chrome, 0)
    m.xf = Matrix()
    lamp(m, M, 425, 63, 95)
    return m.object()


def plasma_gun(M):
    """Bronze barrel body, ringed neck and a finned drum for a muzzle."""
    m = Mesh("gun")
    m.lathe(along(((-220, 0), (-220, 14), (-214, 21), (-184, 21), (-182, 44), (-174, 62), (-145, 64), (-143, 84), (-138, 88), (-110, 88), (-105, 82, M.bronze), (-60, 87, M.bronze), (40, 89, M.bronze), (120, 85, M.bronze), (168, 76, M.bronze), (180, 66, M.bronze), (186, 66))), M.umber, sides=24, caps=False)
    # Polished collar, then three bright rings on the black neck.
    m.lathe(along(((180, 60), (186, 68), (198, 73), (214, 70), (228, 58), (230, 46))), M.bronze, sides=24, caps=False)
    m.lathe(along(((228, 47), (400, 43), (440, 34), (474, 33), (478, 40))), M.black, sides=20, caps=False)
    for f, r in ((246, 59), (296, 56), (346, 53)):
        m.lathe(along(((f - 9, 44), (f - 9, r - 4), (f - 6, r), (f + 6, r), (f + 9, r - 4), (f + 9, 44))), M.chrome, sides=24, caps=False)
        m.lathe(along(((f + 16, 43), (f + 16, r - 5), (f + 27, r - 5), (f + 27, 43))), M.red if f == 246 else M.graphite, sides=16, caps=False)
    m.lathe(along(((474, 34), (496, 48), (512, 52), (560, 50), (640, 42))), M.umber, sides=16, caps=False)
    m.lathe(along(((636, 43), (650, 42), (654, 38), (654, 18), (646, 16, M.black), (590, 16, M.black), (590, 0))), M.bronze, sides=20, caps=False)
    m.lathe(along(((596, 15), (597, 0))), M.plasma, sides=12, caps=False, flow=-1)
    for i in range(8):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 8, 4, "Y")
        if i % 2:
            m.box((-6 * U, -632 * U, 40 * U), (6 * U, -520 * U, 53 * U), M.chrome, 0.03, taper=lambda c: (c.x, c.y, c.z - 7 * U * smoothstep(-520 * U, -632 * U, c.y)))
        else:
            m.prism([(-f * U, z * U) for f, z in ((490, 38), (512, 62), (600, 60), (640, 48), (640, 38))], -13 * U, 13 * U, M.bronze, bevel=0.03)
    m.xf = Matrix()
    lamp(m, M, 70, 88, 100)
    return m.object()


def glm_gun(M):
    """Black housing with a bronze cover, and a missile lying in a trough."""
    m = Mesh("gun")
    rows = [[m.v((x * w * U, -f * U, z * h * U)) for x, z in ((-0.7, 1), (0.7, 1), (1, 0.6), (1, -0.6), (0.7, -1), (-0.7, -1), (-1, -0.6), (-1, 0.6))]
            for f, w, h in ((-166, 78, 84), (-166, 84, 90), (-137, 84, 90), (-135, 78, 86), (0, 66, 80), (128, 50, 66), (130, 56, 72), (160, 54, 70), (166, 48, 64))]
    m.grid(rows, M.gunmetal, wrap=True, smooth=False, flip=True)
    m.cap(rows[0], M.black, flip=False)
    m.cap(rows[-1], M.gunmetal, flip=True)
    m.prism([(-f * U, z * U) for f, z in ((-128, 80), (-128, 95), (116, 76), (124, 62))], -40 * U, 40 * U, M.bronze, bevel=0.05)
    # Trough: closed behind, cut to a long ramp under the missile's nose.
    m.prism([(-f * U, z * U) for f, z in ((160, 34), (478, 30), (571, -36), (571, -40), (160, -54))], -34 * U, 34 * U, M.umber, bevel=0.05)
    for f in (204, 270, 336, 402):
        m.box((-37 * U, -(f + 12) * U, -46 * U), (37 * U, -(f - 6) * U, 37 * U), M.bronze, 0.03)
    for s in (-1, 1):
        # Prongs that hold the missile.
        m.prism([(-f * U, z * U) for f, z in ((455, 30), (545, 24), (560, 14), (520, -2), (455, 2))], *sorted((s * 27 * U, s * 35 * U)), M.bronze, bevel=0.02)
    m.lathe(along(((658, 0), (650, 7), (630, 15), (600, 23), (566, 27), (400, 27))), M.blue, at=(0, 0, MISSILE_HEIGHT), sides=20, caps=False)
    m.lathe(along(((560, 27), (560, 29), (548, 29), (548, 27))), M.chrome, at=(0, 0, MISSILE_HEIGHT), sides=20, caps=False)
    return m.object()


def turret(p, skin, hub, gun, muzzle, *names, height=0):
    def make():
        M = coat(p, "gunmetal", "black", "chrome", "bronze", "umber", *(n for n in names if n not in ("bronze", "umber")))
        base, barrel = cradle(M, getattr(M, skin), hub), gun(M)
        barrel.matrix_world = Matrix.Translation(AXIS)
        bake([base, barrel], 512, occlusion=1.0)
        socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
        socket("muzzle", (0, -muzzle * U, height), None, aim=(0, -1, 0)).parent = barrel
    return make


HIDDEN = ["rear and foot of the cradle, known from line drawings only"]
MODELS = {
    "rumble-cannon": (turret("rumble-cannon", "bronze", gear, rumble_gun, 521, "red"), pod([4, 4], "weapon", "RUMBLE_CANNON", inferred=["breech", *HIDDEN])),
    "plasma-turret-cannon": (turret("plasma-turret-cannon", "red", collar("red"), plasma_gun, 654, "red", "graphite", "plasma"), pod([4, 4], "weapon", "PLASMA_TURRET_CANNON", inferred=HIDDEN)),
    "glm-air-defense": (turret("glm-air-defense", "gunmetal", collar("bronze"), glm_gun, 658, "blue", height=MISSILE_HEIGHT), pod([4, 4], "weapon", "GLM_AIR_DEFENSE", inferred=["back of the housing", *HIDDEN])),
}

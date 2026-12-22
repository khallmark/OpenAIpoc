"""Power Sword. Proportions follow the UFOpaedia W44 blueprint; the length
follows the held sprites. The hilt is a hollow sleeve that swallows the hand.
The fist holds it upright: the blade stands 76 degrees above the way the
knuckles point, as in the held sprites."""

from handheld_parts import *

ID = "power-sword"
P = Plan(14.6, (393, 119))
RAISED = math.radians(76)


def build():
    STEEL, JADE, BLACK = paint(ID, "steel", "jade", "black")
    m = Mesh(ID)
    # The blueprint points right, so distances are turned round.
    y = lambda px: (393 - px) / P.scale
    r = P.r

    # Round blade that tapers to a needle, with rings of thorns.
    turned(m, [(y(428), 0), (y(428), r(7.6)), (y(456), r(7.2)), (y(500), r(5.6)), (y(545), r(3.8)), (y(585), r(1.7)), (y(608), r(0.4)), (y(609.5), 0)], STEEL, sides=16)
    for n, px in enumerate((478, 496, 514, 531, 547, 562, 576)):
        q = curve([(456, 7.2), (500, 5.6), (545, 3.8), (585, 1.7)], px)[0]
        for k in range(3):
            a = k * TAU / 3 + n * TAU / 6
            m.xf = Matrix.Rotation(a, 4, "Y")
            size = 1 - 0.08 * n
            # A thorn lies on the blade and its broad end stands off.
            m.prism([(y(px + 20 * size), r(q * 0.6)), (y(px), r(q * 0.8)), (y(px), r(q + 4.0 * size)), (y(px + 3), r(q + 3.9 * size))], -r(2.4 * size), r(2.4 * size), STEEL, bevel=0)
            m.xf = Matrix()

    # Four thin hooks around the root of the blade.
    keys = [(0, 420, 13), (0.2, 430, 21), (0.4, 440, 26.5), (0.55, 447, 26.8), (0.8, 462, 24.6), (1, 477, 22)]
    for k in range(4):
        a = k * TAU / 4
        path = [(r(q) * sin(a), y(px), r(q) * cos(a)) for px, q in (curve(keys, i / 14) for i in range(15))]
        m.tube(path, lambda t: r(2.4 - 2.1 * smoothstep(0.3, 1, t)), STEEL, sides=8)

    # Scaled sleeve: it swells, breaks into leaves and forks at the open rear.
    sides, rows = 36, []
    for px, q, leaf, fork in [(432, 7.4, 0, 0), (433, 9.6, 0, 0), (430, 11, 0, 0), (420, 15.2, 0, 0), (408, 20, 0, 0), (396, 24.6, 0, 0), (388, 27.4, 1.2, 0), (383, 27.8, 1.6, 0), (381, 24.4, 0.4, 0), (374, 24.6, 0, 0.35), (367, 25, 0, 0.8), (361, 24.4, 0, 1.0),
                              (361.5, 21.4, 0, 1.0), (367, 20.6, 0, 0.8), (376, 20, 0, 0.35), (388, 19, 0, 0), (404, 15, 0, 0), (412, 8, 0, 0)]:
        row = []
        for i in range(sides):
            a = i * TAU / sides
            horn = abs(sin(a)) ** 3  # the two prongs are at the top and bottom
            back = fork * (13 * horn - 15 * (1 - horn))
            e = q + leaf * cos(4 * a)
            row.append((r(e * 0.94) * cos(a), y(px - back + leaf * 1.8 * cos(4 * a)), r(e) * sin(a)))
        rows.append(row)
    loft(m, rows, lambda k, i: BLACK if k > 12 else JADE)
    # Inner bar for the fist.
    m.tube([(0, 0, -r(18.4)), (0, 0, r(18.4))], r(4.4), BLACK, sides=12)

    ob = m.object()
    bake([ob], 1024, occlusion=1.2)
    # Unlike a gun's, this grip does not point along the muzzle direction.
    socket("grip", (0, 0, 0), ob, aim=(0, -cos(RAISED), -sin(RAISED)))
    socket("support", (0, y(420), -r(17)), ob, aim=CRADLE[0], up=CRADLE[1])
    socket("muzzle", (0, y(609.5), 0), ob, aim=(0, -1, 0))


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_POWER_SWORD"],
                       "inferred": ["inside of the sleeve and the bar in it", "number of thorns at each station"]})}

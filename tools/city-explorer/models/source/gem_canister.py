"""Copper canisters on three thin legs, with blue studs and a turned finial.
Three heights share one lid."""

from appliance_parts import *

USES = SHARED


# What the sprites paint down the drum's right side, in degrees from the middle
# of the view. The hidden side repeats it. A metal finish would shine them pale.
BANDS = [(7, 16, "ochre", 0xC47C1C), (16, 35, "brown", 0x82502F), (35, 48, "dusk", 0x8C6A60), (48, 90, "dark", 0x46220F)]


def drum_sides(m, look, copper, low, high, r):
    """The drum's wall, split where its bands begin and end."""
    cuts = [(0, 7, copper)] + [(a, b, look.paint(name, color, 0.6)) for a, b, name, color in BANDS] + [(90, 180, copper)]
    ring = []
    for half in (0, 180):
        for a, b, mat in cuts:
            n = math.ceil((b - a) / 23)
            ring += [(half + a + (b - a) * i / n, mat) for i in range(n)]
    cols = [[m.v(Vector((r * cos(math.radians(45 - a)), r * sin(math.radians(45 - a)), z))) for z in (low, high)] for a, _ in ring]
    for k, (_, mat) in enumerate(ring):
        m.grid([cols[k], cols[(k + 1) % len(cols)]], mat, wrap=False, flip=False)


def canister(name, drum, spire):
    def build():
        look = Goods(name)
        copper = look.new("shell.trim", 0xE09A6A, 0.36, 0.35)
        # The sky lights the lid more than the drum. The sprite has them alike.
        lid = look.new("lid.trim", 0xCA8460, 0.36, 0.35)
        leg = look.paint("wood", 0x8A6448, 0.55)
        stud = look.lens("stud", 0x2468F0, 0.12)
        m = start("canister")
        z, top = h(2.2), h(2.2 + drum)
        for k in range(3):
            a = k * TAU / 3 + 0.79
            m.lathe([(BELT, 0.45), (z + 0.4, 0.45)], leg, axis="z", at=(3.9 * cos(a), 3.9 * sin(a), 0), sides=5)
        m.lathe([(z, 0), (z, 4.7)], copper, axis="z", sides=16, caps=False, flow=1)
        drum_sides(m, look, copper, z, top - 0.5, 4.7)
        m.lathe([(top - 0.5, 4.7), (top, 5.5), (top + 1, 5.5), (top + 1.6, 4.6), (top + 2.9, 1.7), (top + 3.3, 1.35),
                 (top + 3.9, 1.75), (top + 3.9 + h(spire * 0.7), 1.1), (top + 3.9 + h(spire), 0)], lid, axis="z", sides=16, caps=False, flow=1)
        for k in range(4):
            a = 1.75 + k * pi / 2
            m.ball((4.65 * cos(a), 4.65 * sin(a), z + h(drum) * 0.62), 0.95, stud, sides=6, rings=4)
        for k in range(6):
            a = k * pi / 3
            m.ball((3.9 * cos(a), 3.9 * sin(a), top + 1.95), 0.6, stud, sides=5, rings=3)
        finish(m)
    return build


MODELS = {
    "gem-canister": prop(canister("gem-canister", 8, 3.6), "21F181", "rear studs"),
    "gem-canister-medium": prop(canister("gem-canister-medium", 4.6, 1.6), "21F182", "rear studs"),
    "gem-canister-low": prop(canister("gem-canister-low", 2.2, 0.6), "21F183", "rear studs"),
}

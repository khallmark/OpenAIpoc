"""Grenades with the pull-ring fuze head: Alien Gas now, Incendiary and PSI later.

Plates W27, W59 and W31 share the head. The origin is the middle of the body."""

from kit import *

U = 2.9 / 534  # the cage is 534 pixels wide in the W27 top view


def fuze(m, mat):
    """Bell-shaped head, cross pin and doubled pull ring, in W27 pixels."""
    m.lathe([(150, 88), (168, 88), (176, 97), (190, 97), (196, 88), (197, 75), (215, 72), (242, 60), (300, 53), (326, 49), (334, 41)], mat, axis="z", sides=14)
    # The pin runs 24 degrees off the cage, towards the front.
    base = m.xf.copy()
    m.xf = base @ Matrix.Translation((0, 0, 289)) @ Matrix.Rotation(math.radians(-24), 4, "Z")
    m.lathe([(-124, 15), (-114, 17), (-114, 22), (92, 22), (92, 11), (118, 11)], mat, axis="x", sides=8)
    m.xf = base @ Matrix.Translation((108, -112, 268)) @ Matrix.Rotation(math.radians(16), 4, "X")
    # Two touching coils of one wire.
    n = 24
    m.tube([(58 * cos(a), 58 * sin(a), lerp(-13, 13, i / n)) for i in range(n + 1) for a in [i * 2 * TAU / n]], 13, mat, sides=5)
    m.xf = base


def alien_gas():
    p = "alien-gas-grenade"
    c = f"{p}.clay"
    material(c, 0xB8B4AA, 0.75, bevel=0.02)
    size = Matrix.Scale(U, 4)

    body = Mesh("body")
    body.xf = size
    body.ball((0, 0, 0), 195, c, sides=18, rings=10)
    body.lathe([(-250, 11), (-207, 11), (-207, 24), (-185, 30)], c, axis="z", sides=8)
    fuze(body, c)
    body = body.object()

    # One hoop and one hub, placed again around the axis.
    hoop = Mesh("hoop_0")
    hoop.xf = size
    n, gap = 24, math.radians(12)
    hoop.tube([(250 * sin(a), 0, 250 * cos(a)) for a in [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]], 17, c, sides=5)
    hoop = hoop.object()
    hub = Mesh("hub_0")
    hub.xf = size
    hub.lathe([(165, 70), (188, 70), (207, 46), (207, 12), (240, 12)], c, axis="x", sides=10, flow=1)
    hub = hub.object()
    parts = [body, hoop, hub, place(hoop, "hoop_1", turn=90)] + [place(hub, f"hub_{i}", turn=90 * i) for i in (1, 2, 3)]
    bake(parts, 512, occlusion=0.5)
    socket("grip", (0, 0, 0), body, aim=(0, -1, 0))


MODELS = {
    "alien-gas-grenade": (alien_gas, {
        "kind": "item", "space": "ground", "status": "blockout", "covers": ["AEQUIPMENTTYPE_ALIEN_GAS_GRENADE"],
        "inferred": ["back of the fuze head", "foot under the sphere"],
    }),
}

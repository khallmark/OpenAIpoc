"""Megapol stick grenades: AP, Stun and Smoke on one kind of wire-mesh handle.

Drawn upright in pixels of the side views of plates W01, W02 and W03, from the
foot of the handle. The origin is the middle of the handle."""

from item_parts import *

USES = ["item_parts.py"]


def handle(m, look, top, grow=()):
    """Steel foot and mesh sleeve; grow adds the flare under the AP head."""
    m.lathe([(0, 17), (2, 20), (13, 20), (15, 17)], look.chrome, axis="z", sides=14)
    m.lathe([(13, 16.5), (top, 16.5), *grow], look.knurl, axis="z", sides=14)


def frag():
    look = Look("megapol-ap-grenade")
    m = begin("body", 0.0158, (0, 0, 60))
    handle(m, look, 74, [(96, 19), (117, 26), (140, 32), (148, 32), (153, 28), (153, 22)])
    m.lathe([(148, 18), (158, 27), (179, 40), (205, 47), (232, 49), (259, 47), (285, 41), (303, 22), (315, 0)], look.green, axis="z", sides=22, caps=False)
    for z, r in ((179, 41), (232, 52), (285, 42)):
        hoop(m, look.red, r, 8.6, z, sides=24, seg=7)
    done(m.object())


def stun():
    look = Look("megapol-stun-grenade")
    m = begin("body", 0.0142, (0, 0, 50))
    handle(m, look, 106)
    yellow = look.yellow
    m.lathe([(96, 17), (99, 22), (112, 57), (117, 58), (123, 55), (150, 42), (173, 33), (173, 33), (176, 36), (180, 36), (186, 33), (205, 25), (238, 16),
             (280, 11.5), (315, 11.5), (340, 13.5), (350, 11), (354, 5), (355, 0)], yellow, axis="z", sides=22, caps=False)
    # Release lever: a flared paddle that curves down from the bell.
    path = [(24, 138), (38, 128), (52, 116), (68, 102), (88, 87), (114, 76)]
    with moved(m, (20, "Z")):
        strap(m, yellow, [(0, -y, z) for y, z in path], (1, 0, 0), lambda t: 30 + 28 * t * t, 10)
    done(m.object())


def smoke():
    look = Look("megapol-smoke-grenade")
    m = begin("body", 0.0128, (0, 0, 66))
    m.lathe([(0, 7), (4, 13), (20, 15), (24, 14)], look.chrome, axis="z", sides=12)
    m.lathe([(22, 13), (112, 15)], look.knurl, axis="z", sides=12)
    bronze = look.bronze
    core = look.new("core.trim", 0xDDE0EA, 0.36, 0.55, vary=(0x9AA0B6, 1.6, 0.6), grime=(0x3A3A44, 0.5))
    m.lathe([(110, 18), (126, 50), (126, 50), (131, 57), (147, 57), (147, 57), (150, 50), (150, 0)], bronze, axis="z", sides=18, caps=False, flow=1)
    # Three slant-cut shells lean in over a pointed core.
    n = 14
    for k in range(3):
        with moved(m, (120 * k - 30, "Z")):
            def ring(t, inset):
                row = []
                for i in range(n):
                    a = i * TAU / n
                    z = 146 + t * lerp(192, 74, (1 - cos(a)) / 2)
                    s = (z - 146) / 192
                    c, r = curve([(0, 38, 20), (0.35, 42, 25), (0.7, 38, 25), (1, 32, 21)], s)
                    row.append(m.v(((r - inset) * sin(a), -c + (r - inset) * cos(a), z - (2 if inset else 0) * (t > 0.9))))
                return row
            outer = [ring(t, 0) for t in (0, 0.33, 0.66, 1)]
            m.grid(outer, bronze, wrap=True, flip=True)
            m.grid([ring(1, 0), ring(1, 4)], bronze, wrap=True, flip=True)
            inner = [ring(t, 4) for t in (1, 0.5, 0.12)]
            m.grid(inner, look.void, wrap=True, flip=True)
            m.cap(inner[-1], look.void, flip=True)
        with moved(m, (120 * k + 30, "Z"), (0, -36, 148), (-10, "X")):
            m.prism([(-27, 0), (27, 0), (3, 168), (-3, 168)], -3, 12, look.ivory, axis="y", bevel=0)
            m.prism([(-19, 7), (19, 7), (1.5, 140), (-1.5, 140)], -6, 6, core, axis="y", bevel=0)
    done(m.object())


MODELS = {
    "megapol-ap-grenade": entry(frag, "MEGAPOL_AP_GRENADE"),
    "megapol-stun-grenade": entry(stun, "MEGAPOL_STUN_GRENADE", "inside of the bell"),
    "megapol-smoke-grenade": entry(smoke, "MEGAPOL_SMOKE_GRENADE", "floor of the three shells"),
}

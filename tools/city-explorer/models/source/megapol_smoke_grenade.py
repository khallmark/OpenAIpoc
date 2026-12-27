"""Megapol Smoke Grenade (W03), measured from the foot of the handle."""

from item_parts import *

USES = ["item_parts.py"]


def smoke():
    look = Look("megapol-smoke-grenade")
    m = begin("body", 0.0128, (0, 0, 66))
    m.lathe([(0, 7), (4, 13), (20, 15), (24, 14)], look.chrome, axis="z", sides=12)
    m.lathe([(22, 13), (112, 15)], look.knurl, axis="z", sides=12)
    bronze = look.bronze
    core = look.new("core.trim", 0xDDE0EA, 0.36, 0.55, vary=(0x9AA0B6, 1.6, 0.6), grime=(0x3A3A44, 0.5))
    m.lathe([(110, 18), (126, 50), (126, 50), (131, 57), (147, 57), (147, 57), (150, 50), (150, 0)], bronze, axis="z", sides=18, flow=1)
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
            # Seat the foot inside the collar, including its outermost edge.
            outer = [ring(0, 4), ring(0.08, 0), ring(0.33, 0), ring(0.66, 0), ring(1, 0)]
            m.cap(outer[0], bronze)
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
    "megapol-smoke-grenade": entry(smoke, "MEGAPOL_SMOKE_GRENADE", "floor of the three shells"),
}

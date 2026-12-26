"""Fire extinguishers on the walls of the police station and the school. The
wall is drawn bare behind them. The bracket's back is at x=0 and the room lies
toward +x; z=0 is the foot of the bottle. The hose hangs on the left as seen
from the room, and the maps mirror the bottle for the other walls."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
RED, STEEL = 0x92211B, 0x9DB4CC
OUT, WIDE = 3.75, 3.2  # the bottle's middle, and its radius


def bottle(name, band=False, hose_at=(OUT, -4.95)):
    hx, hy = hose_at

    def build():
        red = material(f"{name}.bottle.paint", RED, 0.32, 0.1, wear=(0xC8563C, 0.35), grime=(0x4A0F0C, 0.45), bevel=0.12).name
        steel = material(f"{name}.head.trim", STEEL, 0.24, 0.75, wear=(0xEFF4F8, 0.5), grime=(0x49617E, 0.5), grime_size=0.9, bevel=0.1).name
        hose = material(f"{name}.hose.grip", 0xE6E6E2, 0.55, grime=(0x8A8A86, 0.4), bevel=0).name
        dark = material(f"{name}.fittings.dark", 0x25262A, 0.6, 0.2, bevel=0.05).name
        label = material(f"{name}.band.plate", 0x8C8C92, 0.45, 0.3, grime=(0x595D5D, 0.4), bevel=0).name if band else red

        m = Mesh("bottle")
        # A dark foot ring, the red shell, and a bare steel shoulder and neck.
        shell = [(0, 2.5, dark), (0.5, 2.75, dark), (0.5, 2.75, red), (0.9, WIDE, red)]
        if band:
            shell += [(3.6, WIDE, red), (3.6, WIDE + 0.06, label), (7.2, WIDE + 0.06, label), (7.2, WIDE, red)]
        shell += [(11.4, WIDE, red), (11.4, WIDE + 0.1, steel), (13.6, WIDE + 0.1, steel), (15.2, 2.75, steel), (16.2, 1.75, steel),
                  (16.6, 1.2, steel), (17.4, 1.2, steel)]
        # Each row's part is the one above it.
        m.lathe([(h, r, p) for h, r, p in shell], red, axis="z", at=(OUT, 0, 0), sides=20)
        # The valve, with the squeeze lever over the carrying handle.
        m.box((OUT - 1.1, -1.2, 17.0), (OUT + 1.1, 1.5, 18.4), steel, 0.2)
        m.box((OUT - 0.55, -3.0, 17.3), (OUT + 0.55, -1.0, 17.8), steel, 0.12)
        m.prism([(-3.3, 18.9), (1.3, 18.3), (1.5, 18.8), (-3.2, 19.45)], OUT - 0.6, OUT + 0.6, steel, bevel=0.08)
        # The hose leaves the valve, turns down beside the bottle and ends in a horn.
        path = [(lerp(OUT, hx, t), lerp(0, hy, t), h) for t, h in ((0.2, 17.7), (0.53, 17.75), (0.79, 17.3), (0.95, 16.2), (1, 14.6), (1, 11.6), (1, 8.6), (1, 6.4))]
        m.tube(path, 0.62, hose, sides=8)
        m.lathe([(6.6, 0.78), (4.4, 0.8), (2.6, 0.95)], dark, axis="z", at=(hx, hy, 0), sides=10)
        # A strap holds the bottle to a rail on the wall, and a clip holds the hose.
        m.box((0, -1.3, 1.6), (0.6, 1.3, 14.4), dark, 0.1)
        for h in (2.1, 12.2):
            m.lathe([(h, WIDE + 0.1), (h, WIDE + 0.24), (h + 0.8, WIDE + 0.24), (h + 0.8, WIDE + 0.1)], dark, axis="z", at=(OUT, 0, 0), sides=20, caps=False, flow=1)
        m.box((hx - 0.3, hy - 0.2, 9.6), (hx + 0.3, -2.6, 10.1), dark, 0.05)
        bake([m.object()], 256, margin=4)
    return build


GUESSES = ["back of the bottle, its bracket and straps", "end of the hose"]
MODELS = {
    "fire-extinguisher": prop(bottle("fire-extinguisher"), ["04R9", "02R25", "02L24"], GUESSES),
    "fire-extinguisher-banded": prop(bottle("fire-extinguisher-banded", band=True, hose_at=(1.1, -3.75)), ["04L10"], GUESSES),
}

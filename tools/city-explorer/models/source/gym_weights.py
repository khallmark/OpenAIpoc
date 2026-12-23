"""Barbells, dumbbells and loose plates on the gym floors. Each sprite shows one
arrangement from one side, so the far faces repeat the near ones."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


class Set:
    def __init__(self, name):
        mat = surface(name)
        self.name, self.m = name, Mesh(name)
        self.make = {
            "blue": lambda: mat("blue", "paint", 0x3F67C4, 0.42, 0.15, vary=(0x5078D2, 0.5, 0.5), bevel=0.12),
            "brown": lambda: mat("brown", "paint", 0x86624A, 0.48, 0.1, vary=(0x946E54, 0.5, 0.5), bevel=0.1),
            "bar": lambda: mat("bar", "trim", 0xB6B9BA, 0.25, 0.85),
            "iron": lambda: mat("iron", "plate", 0x8E8E8E, 0.42, 0.55, vary=(0x9C9C9C, 0.5, 0.5), bevel=0.15),
            "web": lambda: mat("web", "dark", 0x55585A, 0.55, 0.4),
        }
        self.got = {}

    def __getitem__(self, key):
        if key not in self.got:
            self.got[key] = self.make[key]()
        return self.got[key]

    def plate(self, r, t, ink, hub, axis="y", s=1, at=(0, 0, 0), sides=14):
        """Round weight whose outer side, towards s, has a raised rim and hub."""
        h = t / 2
        if r < 5:
            line = [(-h, r - 0.25), (-h + 0.25, r), (h - 0.3, r), (h, r * 0.86), (h, r * 0.86), (h - 0.18, r * 0.4)]
            sides = min(sides, 12)
        else:
            line = [(-h, r - 0.3), (0.3 - h, r), (h - 0.3, r), (h, r - 0.35), (h, r * 0.82), (h - 0.3, r * 0.74), (h - 0.3, r * 0.4)]
        self.m.lathe([(s * a, q) for a, q in line], self[ink], axis=axis, at=at, sides=sides, flow=s)
        c = list(at)
        c["xyz".index(axis)] += s * (h - 0.35)
        self.m.lathe([(0, r * 0.3), (s * 0.45, r * 0.28)], self[hub], axis=axis, at=c, sides=8, flow=s)

    def barbell(self, at, deg, length, r, t, ink, bar="bar"):
        """Bar along y with a weight at each end, turned about its middle."""
        half = length / 2
        with moved(self.m, turn(deg, at=(at[0], at[1], r))):
            self.m.lathe([(-half, max(0.45, r * 0.1)), (half, max(0.45, r * 0.1))], self[bar], axis="y", sides=6)
            for s in (-1, 1):
                self.plate(r, t, ink, bar, s=s, at=(0, s * (half - t / 2 - 0.5), 0))
                self.m.lathe([(s * (half - t - 1.5), r * 0.22), (s * (half - t - 0.4), r * 0.22)], self[bar], axis="y", sides=8, flow=s)


def spoked():
    k = Set("spoked-dumbbell")
    m, r = k.m, 8
    m.lathe([(-6.2, 1.55), (6.2, 1.55)], k["web"], axis="y", at=(0, 0, r), sides=10, caps=False)
    for s in (-1, 1):
        with moved(m, Matrix.Translation((0, s * 7, r))):
            m.lathe([(-1.7, 6.0), (-1.7, 7.6), (-1.35, r), (1.35, r), (1.7, 7.6), (1.7, 6.0), (1.7, 6.0), (0.4, 6.0), (0.4, 6.0), (-0.4, 6.0), (-0.4, 6.0), (-1.7, 6.0)],
                    k["iron"], axis="y", sides=18, caps=False, flow=1)
            m.lathe([(-0.45, 6.1), (0.45, 6.1)], k["web"], axis="y", sides=12)
            m.lathe([(-1.8, 1.7), (-1.5, 2.1), (1.5, 2.1), (1.8, 1.7)], k["iron"], axis="y", sides=10)
            for i in range(5):
                with moved(m, turn(i * 72 + 18, "Y")):
                    slab(m, (-1.0, -1.15, 1.6), (1.0, 1.15, 6.2), k["iron"])
    finish(m)


def rack():
    k = Set("barbell-set")
    k.barbell((-3.4, -0.3), 0, 19.2, 6.2, 2.6, "blue")
    k.barbell((4.8, -1.2), 0, 11.4, 3.5, 2.2, "brown")
    # Only the edge of this weight shows behind the bar.
    k.plate(3.3, 1.8, "brown", "bar", s=-1, at=(-7.9, 2.4, 3.3))
    finish(k.m)


def stack():
    k = Set("weight-stack")
    k.plate(7, 3.7, "blue", "bar", "z", at=(0, 0, 1.85), sides=18)
    k.plate(4.8, 3.1, "brown", "bar", "z", at=(-0.4, 0.2, 5.25), sides=16)
    finish(k.m)


def leaning():
    k = Set("leaning-weights")
    k.plate(5.7, 3.9, "blue", "web", "z", at=(1.6, 3.2, 1.95), sides=16)
    # The small weight stands on its edge and tips back against the large one.
    with moved(k.m, turn(-14, "X", at=(-2, -4.2, 4.1))):
        k.plate(4, 1.7, "brown", "bar", s=-1)
    finish(k.m)


def pair():
    k = Set("barbell-pair")
    # The sprite reaches over the edge of its tile, so both bars are a little shorter.
    k.barbell((-2.9, 2.9), -45, 16, 4.6, 1.7, "blue")
    k.barbell((3.6, -3.6), -82, 15, 4.6, 1.7, "blue")
    finish(k.m)


def trio():
    k = Set("barbell-trio")
    k.barbell((0.1, -0.8), -75, 21, 4.7, 1.9, "blue")
    k.barbell((-1.65, -7.3), -30, 9.1, 3.4, 1.5, "blue")
    k.barbell((7.3, -7.7), -79, 8.9, 3.4, 1.5, "blue")
    finish(k.m)


MODELS = {
    "spoked-dumbbell": entry(spoked, ["02F70", "04F45", "10F166"], "far faces"),
    "barbell-set": entry(rack, ["03F173", "04F42", "05F88"], "far faces", "loose weight behind the bar"),
    "weight-stack": entry(stack, ["03F174", "04F43", "05F89"], "underside"),
    "leaning-weights": entry(leaning, ["03F175", "04F44", "05F90"], "far faces"),
    "barbell-pair": entry(pair, ["15F249"], "far faces"),
    "barbell-trio": entry(trio, ["15F247"], "far faces"),
}

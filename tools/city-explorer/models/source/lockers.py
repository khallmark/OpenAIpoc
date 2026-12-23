"""Steel lockers of the police stations and slums (02F98 to 02F101, 28F70 to
28F73), the smashed gray copy of the recycling plant (33F182), and the booths
that stand beside them (02F96, 02F97)."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]
D, H = 9.4, 17.4
TIERS = [(12.8, 17), (8.5, 12.6), (4.2, 8.3)]
GREEN = dict(body=0x8A968E, door=0x9ABEA6, end=0xD7D9D8, far=0x7F9686, dark=0x6D8271, inside=0x283030, card=0xDBC7B6, grip=0x495149)
GRAY = dict(body=0x8A968E, door=0xA6A69E, end=0x8A8C86, far=0x8A8C86, dark=0x717169, inside=0x343432, card=0xCFBAA6, grip=0x595D5D)


def lockers(state, look=GREEN):
    """Three small doors beside one tall door with a sunk panel."""
    def draw(p, M, name):
        smashed = state == "smashed"
        enamel = lambda color, **more: dict(custom=chipped(0x6A4A34, 0.45)) if smashed else dict(wear=(0xD8DED8, 0.2), **more)
        for key, slot in (("body", "paint"), ("door", "paint"), ("end", "paint"), ("far", "paint"), ("dark", "paint")):
            M.own(key, slot, look[key], 0.42, 0.25, **enamel(look[key]))
        M.hollow("inside", look["inside"])
        M.own("card", "suit", look["card"], 0.8, 0.0, bevel=0)
        M.own("grip", "dark", look["grip"], 0.4, 0.5, bevel=0.06)
        a, b, w = -10.8, 0.55, 10.25
        holes = {"closed": [], "open": [(a, 12.8, a + w, 17), (b, 4.2, b + w, 17)],
                 "smashed": [(a, 12.8, a + w, 17), (a, 4.2, a + w, 8.3), (b, 4.2, b + w, 17)]}[state]
        p.casing((-11.2, 0, 0), (11.2, D, H), M.body, M.inside, [(*h, 7) for h in holes], "b")
        # A dark joint splits the pair; each has its own lid and kick plate.
        p.patch(-0.15, 0, 0.15, H, D + 0.02, M.inside)
        for x, X in ((-11.2, -0.15), (0.15, 11.2)):
            p.board((x + 0.9, 0.8, H), (X - 0.9, D - 0.8, H + 0.45), M.door, "b")
            p.front(x + 0.4, 0.5, X - 0.4, 3.8, D, M.dark, 0.35)
        # Pressed panels on the two ends: white on the left, green on the right.
        for s in (-1, 1):
            x, X = sorted((s * 11.2, s * 11.4))
            p.board((x, 0.8, 1.2), (X, D - 0.8, 16.4), M.end if s < 0 else M.far, "r" if s < 0 else "l")

        def fittings(z, Z, y, window):
            p.patch(1.6, Z - 2.6, 5.4, Z - 1, y + 0.06, M.card)
            low, high = (9, 11.4) if window else (z + 1, z + 2.8)
            p.board((w - 1.5, y, low), (w - 0.8, y + 0.4, high), M.grip, "k")
            if window:
                p.patch(1.4, 6.4, w - 2.2, 12.6, y + 0.05, M.dark)

        def shut(x, z, Z, window=False):
            p.front(x, z, x + w, Z, D, M.door, 0.4)
            p.at(x, 0, 0, lambda: fittings(z, Z, D + 0.4, window))

        def ajar(x, z, Z, window=False):
            def leaf():
                p.board((0, -0.4, z), (w, 0, Z), M.door)
                fittings(z, Z, 0, window)
            p.at(x, D + 0.3, 45, leaf)

        if state == "closed":
            for t in TIERS:
                shut(a, *t)
            shut(b, 4.2, 17, True)
        elif state == "open":
            ajar(a, *TIERS[0])
            shut(a, *TIERS[1])
            shut(a, *TIERS[2])
            ajar(b, 4.2, 17, True)
        else:
            shut(a, *TIERS[1])
            # Torn doors leave ragged openings.
            torn = lambda points, y=D, h=0.4: p.slice(points, y, y + h, M.door)
            torn([(a, 17), (a + w, 17), (a + w, 15.9), (a + 4.8, 14.9), (a, 16)])
            torn([(a + w, 15.9), (a + w, 12.8), (a + 6.8, 12.8), (a + 5.6, 14)], D + 0.02, 0.36)
            torn([(a, 8.3), (a + 4.6, 8.3), (a + 3.2, 4.2), (a, 4.2)])
            torn([(b, 17), (b + w, 17), (b + w, 8.6), (b + 4.6, 6.4), (b, 7.4)])
            p.at(b + 4.6, D + 0.2, 28, lambda: torn([(0, 6.4), (4.2, 8), (3.6, 4.2), (1.6, 3.4)], 0, 0.35))
    return draw


def booths(p, M, name):
    """Two writing booths: tall screens over a shared shelf, joined by a header
    board. The screens narrow below the shelf."""
    M.paintwork("screen", 0xBA9669, 0xA07C50, 0.6)
    M.paintwork("edge", 0x59829A, 0x40657A, 0.4, bevel=0.08)
    M.timber("shelf", 0xBAA28A, 0x907860)
    M.timber("panel", 0xCFAA5D, 0xA98444)
    for x in (-11.9, -0.4):
        p.board((x, 0, 9), (x + 0.8, 10.4, 17.9), M.screen, "f")
        p.board((x, 10.4, 9), (x + 0.8, 10.8, 17.9), M.edge, "k")
        p.board((x, 0, 0), (x + 0.8, 6.2, 9), M.screen, "fbt")
        p.board((x, 6.2, 0), (x + 0.8, 6.6, 9), M.edge, "kbt")
    for x, X, end in ((-11.1, -0.4, "lr"), (0.4, 11.9, "l")):
        p.board((x, 0, 7.4), (X, 6.4, 8.1), M.shelf, end)
        p.board((x, 0, 0), (X, 0.5, 7.4), M.panel, end + "bt")
        p.board((x, 0, 14.9), (X, 0.6, 17.9), M.panel, end)


MODELS = models({
    "green-lockers": prop(lockers("closed"), ["02F98", "02F99", "28F70", "28F71"], ["back"]),
    "green-lockers-open": prop(lockers("open"), ["02F101", "28F73"], ["back", "inside"]),
    "green-lockers-smashed": prop(lockers("smashed", {**GREEN, "end": GREEN["far"]}), ["28F72"], ["back", "inside"]),
    "gray-lockers-smashed": prop(lockers("smashed", GRAY), ["33F182"], ["back", "inside"]),
    "partitioned-booths": prop(booths, ["02F96"], ["back"]),
    "partitioned-booths-mirrored": prop(booths, ["02F97"], ["back"], True),
})

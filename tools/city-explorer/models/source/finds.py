"""Finds with no held sprite: Elerium (plate ELER) and the Psiclone (PSCLN).

Their sizes are estimates; no sprite shows them beside a person."""

from item_parts import *

USES = ["item_parts.py"]


def elerium():
    look = Look("elerium")

    def ember(n, c, r):
        """Molten orange faces that fall to dark red at the root."""
        z = split(n)[2]
        s = n.noise(2.6, 5, n.scaled((1.0, 1.0, 0.45)), 0.62, 0.7)
        t = n.math("ADD", n.math("MULTIPLY", s, 0.9), n.math("MULTIPLY", z, 0.30))
        c = n.mix(n.ramp(t, 0.26, 0.5), rgb(0x3A0612), c)
        return n.mix(n.ramp(t, 0.52, 0.78), c, rgb(0xFFA030)), r, (s, 0.03)

    crystal = look.new("crystal.paint", 0xF0600C, 0.24, 0.0, custom=ember)
    m = begin("cluster", 0.0040, (0, 0, 190))
    # Root (x, y), tip (x, y, z) and girth, read off the plate; the back half is filled in.
    for bx, by, x, y, z, r in (
        (-12, 0, -60, 0, 430, 34), (10, -12, -36, -10, 432, 24), (22, 4, -4, 6, 372, 26), (-30, 6, -112, 4, 360, 18), (30, 0, 128, -6, 334, 24),
        (-40, -10, -146, -14, 268, 26), (-52, -14, -214, -26, 214, 28), (-60, -20, -256, -44, 112, 26), (-50, -30, -170, -80, 130, 34), (50, -8, 146, -30, 244, 26),
        (54, 6, 138, 20, 190, 28), (56, -24, 106, -62, 122, 30), (6, -30, 22, -62, 268, 34), (30, -30, 62, -66, 226, 28), (-22, -34, -58, -100, 206, 34),
        (0, -44, -10, -122, 128, 34), (34, -40, 60, -124, 96, 30), (-40, -40, -110, -130, 84, 30), (10, 26, 12, 62, 290, 34), (-26, 26, -70, 76, 262, 32),
        (40, 24, 92, 74, 208, 30), (-44, 30, -150, 98, 168, 30), (0, 44, -8, 132, 158, 34), (34, 40, 74, 128, 110, 30), (-34, 44, -84, 136, 92, 30), (60, 10, 170, 40, 100, 26),
    ):
        a, b = Vector((bx, by, 0)), Vector((x, y, z))
        long = (b - a).length
        turn = Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4()
        base = m.xf.copy()
        m.xf = m.xf @ Matrix.Translation(a) @ turn
        ring = lambda h, s, lean=0: [(r * s * cos(i * TAU / 6 + x), r * s * sin(i * TAU / 6 + x), h + lean * r * cos(i * TAU / 6)) for i in range(6)]
        loft(m, crystal, [ring(-6, 0.62), ring(long * 0.45, 1.05), ring(long - r * 1.1, 0.95, 0.45), ring(long, 0.30, 0.2)], smooth=False)
        m.xf = base
    # Rubble holds the roots together.
    m.ball((-10, 0, 14), (92, 74, 40), crystal, sides=9, rings=5)
    done(m.object())


def psiclone():
    look = Look("psiclone")
    m = begin("psiclone", 0.0075, (0, -60, 0))
    m.ball((0, 0, 0), 84, look.new("core.dark", 0x4A4846, 0.42, 0.3, custom=waffled), sides=18, rings=12)
    band, dark = look.gunmetal, look.new("stud.dark", 0x23272C, 0.14, 0.4)
    lamp = look.glow("stud", 0xC4061C, 0.3)
    count = 0
    # Three bands of studs; red and dark ones follow each other unevenly.
    for turn, axis in ((0, "X"), (90, "X"), (90, "Y")):
        with moved(m, (turn, axis)):
            m.lathe([(-15, 84), (-13, 90), (13, 90), (15, 84)], band, axis="z", sides=16, caps=False)
            for k in range(16):
                if turn and (k % 8 == 4 if axis == "X" else k % 4 == 0):
                    continue  # the crossing already has its stud
                if axis == "X" and turn and k % 4 == 2:
                    continue  # the four spikes start here
                with moved(m, (22.5 * k, "Z"), (0, -89, 0)):
                    m.lathe([(1, 11), (-7, 9), (-12, 0)], lamp if (k * 5 + count) % 8 in (0, 1, 2, 5) else dark, sides=7, caps=False)
            count += 3
    # Four parallel spikes bend forward from the upright band.
    for k in range(4):
        t = math.radians(45 + 90 * k)
        x, z = cos(t), sin(t)
        path = [(80 * x, 0, 80 * z), (98 * x, -1, 98 * z), (106 * x, -8, 106 * z), (109 * x, -24, 109 * z), (109 * x, -236, 109 * z), (109 * x, -304, 109 * z)]
        m.tube(path, lambda t: 9.5 if t < 0.9 else 0.4, look.chrome, sides=8, caps=False)
    done(m.object())


MODELS = {
    "elerium": entry(elerium, "ELERIUM", "size", "back of the cluster", "root, which the plate buries in rock"),
    "psiclone": entry(psiclone, "PSICLONE", "size", "rear of the ball"),
}

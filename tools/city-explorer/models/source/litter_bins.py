"""Litter bins: a drum under a spun dome with a push flap, in four looks.

Sprites 01F138, 02F114, 03F99, 04F37, 06F72 and 25F27 in steel, 03F104, 05F39 and
08F22 in brass, 10F106 and 15F59 in blue, and 07F80 in blue under a steel dome.
The flap faces +y. The sprites show the opening only as a dark notch in the dome."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The dome is cut into ROWS from its foot to the crown and COLUMNS round. The
# opening takes the columns FROM to TO, up to the row MOUTH.
ROWS, COLUMNS, FROM, TO, MOUTH = 6, 24, 4, 8, 3
DEEP = 0.9


def point(row, column, sink=0.0):
    """A place on the dome, or `sink` behind it."""
    a, turn = row / ROWS * pi / 2, column * TAU / COLUMNS
    r = 5 * cos(a) - sink
    return (r * cos(turn), r * sin(turn), 7.5 + 2.4 * sin(a))


def drum(k, body, collar):
    """A rolled foot ring and a rolled lip clamp the drum, which widens upward."""
    k.lathe([(3.8, 0), (4.05, 0.08), (4.15, 0.32), (4.07, 0.58), (3.85, 0.72), (3.75, 0.75)], collar, sides=20)
    k.lathe([(3.75, 0.7), (3.8, 2.0), (3.9, 4.0), (4.05, 6.1)], body, sides=20)
    k.lathe([(4.0, 5.9), (4.7, 5.98), (5.45, 6.28), (5.82, 6.62), (5.9, 6.95), (5.75, 7.36), (5.4, 7.6), (4.9, 7.6)], collar, sides=COLUMNS, phase=0)


def dome(k, ink, collar):
    inside = (0, 0, 5)
    with k.part():
        for row in range(ROWS):
            for c in range(COLUMNS):
                if row < MOUTH and FROM <= c < TO:
                    continue
                k.face([point(row, c), point(row, c + 1), point(row + 1, c + 1), point(row + 1, c)], inside, ink)
    k.lathe([(0.62, 9.86), (0.6, 9.96), (0.38, 10.05), (0, 10.05)], collar, sides=10)


def opening(k, dark, flap, collar):
    """A dark reveal and back, a flap that swings in at the foot, and a rolled frame."""
    rim = [*((0, c) for c in range(FROM, TO + 1)), *((row, TO) for row in range(1, MOUTH + 1)),
           *((MOUTH, c) for c in range(TO - 1, FROM - 1, -1)), *((row, FROM) for row in range(MOUTH - 1, 0, -1))]
    middle = point(MOUTH / 2, (FROM + TO) / 2)
    for a, b in zip(rim, rim[1:] + rim[:1]):
        p, q = point(*a), point(*b)
        # The reveal faces the middle of the opening.
        k.face([p, q, point(*b, DEEP), point(*a, DEEP)], [p[n] + q[n] - middle[n] for n in range(3)], dark)
    with k.part():
        for row in range(MOUTH):
            for c in range(FROM, TO):
                k.face([point(row, c, DEEP), point(row, c + 1, DEEP), point(row + 1, c + 1, DEEP), point(row + 1, c, DEEP)], (0, 0, 5), dark)
    k.tube([point(row, c, -0.04) for row, c in [*rim, rim[0]]], 0.2, collar, 4, caps=False)

    # The flap hangs from a pin under the top of the frame.
    lean = lambda row: 0.3 + 0.45 * (2.8 - row) / 2.55
    rows, columns = (0.25, 1.0, 1.9, 2.8), [FROM + 0.25 + n * (TO - FROM - 0.5) / 3 for n in range(4)]
    with k.part():
        for u, U in zip(rows, rows[1:]):
            for c, C in zip(columns, columns[1:]):
                k.face([point(u, c, lean(u)), point(u, C, lean(u)), point(U, C, lean(U)), point(U, c, lean(U))], (0, 0, 5), flap)
    # Its edges run back to the dark.
    edge = lambda a, b: k.face([point(*a, lean(a[0])), point(*b, lean(b[0])), point(*b, DEEP), point(*a, DEEP)], middle, flap)
    for c, C in zip(columns, columns[1:]):
        for u in (rows[0], rows[-1]):
            edge((u, c), (u, C))
    for u, U in zip(rows, rows[1:]):
        for c in (columns[0], columns[-1]):
            edge((u, c), (U, c))
    first, last = columns[0], columns[-1]
    k.tube([point(2.85, first - 0.07, 0.28), point(2.85, (first + last) / 2, 0.28), point(2.85, last + 0.07, 0.28)], 0.13, collar, 5)
    # A rolled lip to push it with.
    k.tube([point(0.35, first + 0.4, 0.62), point(0.35, (first + last) / 2, 0.62), point(0.35, last - 0.4, 0.62)], 0.11, collar, 4)


def bin(name, look):
    def build():
        k, f = Plan("bin"), Finish(name, bevel=0.08)
        body, collar, lid = look(f)
        drum(k, body, collar)
        dome(k, lid, collar)
        opening(k, f.dark("reveal", 0x141518, 0.7), f.dark("flap", 0x34363B, 0.45), collar)
        k.done(256, occlusion=2.5, sharp=42, margin=4)
    return build


def brushed(axis="z"):
    """Fine lines along the height, as a turned and polished drum has."""
    def make(n, c, r):
        v = [14.0, 14.0, 14.0]
        v["xyz".index(axis)] = 0.25
        s = n.noise(1.0, 3, n.scaled(tuple(v)), 0.6)
        t = n.ramp(s, 0.3, 0.7)
        return n.mix(n.math("MULTIPLY", t, 0.16), c, n.mix(1.0, c, (0.7, 0.7, 0.72), "MULTIPLY")), n.math("ADD", r, n.math("MULTIPLY", t, 0.1)), None
    return make


def steel(f):
    return (f.steel("drum", 0xF0F1F3, 0.36, 0.2, custom=brushed()), f.chrome("collar", 0xDFDFDF, 0.22),
            f.chrome("dome", 0xAEB8C2, 0.18))


def brass(f):
    return (f.new("drum.trim", 0xE9CB4E, 0.32, 0.4, custom=brushed()), f.brass("collar", 0xCBAA2C),
            f.new("dome.trim", 0xCFAA5D, 0.24, 0.9))


def blue(dome=None):
    def look(f):
        return (f.paint("drum", 0x4C9BFF, 0.3), f.paint("collar", 0x309EFF, 0.26),
                f.chrome("dome", dome, 0.2) if dome else f.paint("dome", 0x2479FF, 0.24))
    return look


MODELS = {name: entry(bin(name, look), tags, "bottom", "inside behind the flap") for name, look, tags in (
    ("litter-bin", steel, "01F138 02F114 03F99 04F37 06F72 25F27"),
    ("litter-bin-brass", brass, "03F104 05F39 08F22"),
    ("litter-bin-blue", blue(), "10F106 15F59"),
    ("litter-bin-blue-steel", blue(0xA6A6A6), "07F80"),
)}

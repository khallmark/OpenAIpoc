"""The warehouse crate on a scorched pallet over a heap of rubble (27F51).

The sprite is a little taller than a storey, so the heap is lower than drawn."""

from shop_parts import *

USES = ["shop_parts.py"]
BASE = 7.2


def heap(m):
    rnd, n, step = random.Random(2751), 8, 23.4 / 7
    at = []
    for j in range(n):
        for i in range(n):
            edge = min(i, j, n - 1 - i, n - 1 - j)
            shift = [(rnd.random() - 0.5) * 1.8 if edge else 0 for _ in "xy"]
            z = 1 + rnd.random() * 1.6 if edge == 0 else 3.4 + rnd.random() * 1.5 if edge == 1 else 5.4
            at.append(m.v((i * step - 11.7 + shift[0], j * step - 11.7 + shift[1], z)))
    soil = [ink(66, "stone"), ink(134, "stone"), ink(240, "stone")]
    for j in range(n - 1):
        for i in range(n - 1):
            if 2 <= i <= n - 4 and 2 <= j <= n - 4:
                continue  # under the pallet
            a, b, c, d = (at[k] for k in (j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i))
            m.f([a, b, c], rnd.choice(soil), False)
            m.f([a, c, d], rnd.choice(soil), False)
    # Its outer face drops to the floor.
    border = [*range(n), *(k * n + n - 1 for k in range(1, n)), *(n * n - 1 - k for k in range(1, n)), *((n - 1 - k) * n for k in range(1, n - 1))]
    inverse = m.xf.inverted()
    for a, b in zip(border, border[1:] + border[:1]):
        p, q = (inverse @ m.verts[at[k]] for k in (a, b))
        m.f([m.v((p.x, p.y, 0)), m.v((q.x, q.y, 0)), m.v(q), m.v(p)], soil[1], False)
    # Broken blocks and bent scraps stick out round the foot.
    for i in range(16):
        a = i * 2.399
        x, y = cos(a), sin(a)
        far, s = (8.9 + rnd.random()) / max(abs(x), abs(y)), 0.8 + rnd.random()
        mat = ink(24, "steel") if i % 4 == 0 else ink(42, "stone") if i % 3 else ink(168, "stone")
        with stood(m, x * far, y * far, 1.6 + rnd.random() * 2.6, i * 47):
            lean = rnd.random() * 0.8 - 0.4
            skin(m, [[(u * e, v * e, h * s * 0.55 + u * e * lean) for u, v in ((-s, -s * 0.7), (s, -s * 0.6), (s * 0.8, s * 0.7), (-s * 0.9, s * 0.6))] for h, e in ((-1, 1), (0.6, 0.92), (1, 0.6))], mat, smooth=False, caps=(False, True))


def pallet(m):
    for i in range(5):
        block(m, -11.6, -10.9 + i * 4.5, 11.6, -7.1 + i * 4.5, BASE - 0.75, BASE, ink(162, "wood"), True)
    for x in (-10.6, 0, 10.6):
        block(m, x - 0.8, -11.2, x + 0.8, 11.2, BASE - 1.5, BASE - 0.75, ink(161, "wood"), True)


def boards(count):
    """Upright planks with a dark joint between them, painted across the mask."""
    def make(n, c, r):
        f = n.math("FRACT", n.math("MULTIPLY", n.attr(), count))
        joint = n.math("SUBTRACT", 1.0, n.ramp(n.math("MINIMUM", f, n.math("SUBTRACT", 1.0, f)), 0.03, 0.07))
        return n.mix(joint, c, rgb(0x1C1810)), r, (n.math("MULTIPLY", joint, -1.0), 0.15)
    return make


def crate(m):
    """Planked sides set deep in a timber frame, with one brace across each face."""
    half, high, deep = 9.0, 10.6, 1.3
    pale, frame, brace = f"{ink.model}.goods.planks.paint", ink(170), ink(173)
    material(pale, 0x9C7950, 0.7, custom=boards(5), bevel=0.05)
    faces = [(turn, wall((-1, 0), (0, 1), (0, half - deep, 0)), high * T) for turn in (0, 90, 180, 270)]
    with stood(m, 0, 0, BASE):
        for k, (turn, matrix, up) in enumerate([*faces, (0, Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1 / T, high - deep / T), (0, 0, 0, 1))), half * 2)]):
            lid = k == 4
            with stood(m, 0, 0, turn=turn), framed(m, matrix):
                # Just short of the corner, so no edge lies in the next face.
                edge = half - deep - 0.03
                low = -edge if lid else 0
                top = edge if lid else up - deep - 0.03
                corners = [(-edge, low), (edge, low), (edge, top), (-edge, top)]
                m.f([m.v((u, v, 0), mask=(u + half) / (2 * half)) for u, v in corners], pale, False)
                e = 0.78
                foot, head = (e - half, half - e) if lid else (0.75, up - 0.78)
                stroke(m, [(half - e, foot), (half - e, head), (e - half, head), (e - half, foot), (half - e, foot)], 1.5, -0.05, deep, frame)
                stroke(m, [(2.1 - half, foot + 1.4), (half - 2.1, head - 1.4)], 1.6, -0.05, 0.8, brace)


def build():
    m = begin("rubble-crate")
    heap(m)
    pallet(m)
    crate(m)
    finished(m)


MODELS = {"rubble-crate": (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": ["27F51"], "inferred": ["far sides", "height of the heap"]})}

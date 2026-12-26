"""Pebble walls and the folded ramps in the alien rooms, sets 39 to 47.

F113 and F114 are turns of alien_blocks.rounded. F115 is the fourth turn of
alien_block_40.corner, including a red version for the incubator.
"""

from tabletop_parts import *
import alien_blocks as rock
import alien_block_40 as hollow
import alien_flesh as flesh

USES = ["tabletop_parts.py", "alien_blocks.py", "alien_block_40.py", "alien_flesh.py"]

SETS = {"olive": (44, 45), "dark": (41,), "red": (39,), "pink": (43,), "gold": (40,)}
MODELS = {}


def wall(name, color, depth):
    """Small wet cobbles on both faces. Sample the very same relief as the paint
    of the adjacent rock. Both coordinates repeat at the tile boundaries."""
    def build():
        k = rock.Rock(name, color)
        if depth > 4:
            # The L sprites show the dark backs of the same wet stones.
            tones = rock.COLORS[color]
            dim = tuple(tuple(sum(round(((ink >> shift) & 255) * scale) << shift for shift in (0, 8, 16))
                              for ink, scale in zip(row, (0.5, 0.5, 0.56, 0.62, 0.72, 0.94))) for row in tones)
            for kind in ("small", "top"):
                material(f"{name}.{kind}.hide", 0x45271C, 0.6, bevel=0, custom=rock.cobbled(kind, dim))
        nx, nz = 15, 21
        lift = rock.KINDS["small"][0].height

        def point(i, j, side):
            u, v = i / nx, j / nz
            h = lift[round(256 * v) % 256, round(256 * u) % 256]
            # R13 has a thin return at each end and a rounded belly between.
            belly = min(1, i / 2, (nx - i) / 2) * 2.65 if depth < 4 and side > 0 else 0
            return (2 * E * (u - 0.5), round(side * (depth / 2 - 0.8 * (1 - h)) + belly, 2), v * rock.UP)

        def skin(p):
            return p[0] / 24 + 0.5, p[2] / 20

        with k.part():
            for s in (-1, 1):
                for i in range(nx):
                    for j in range(nz):
                        face = [point(a, b, s) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                        k.lay(face, ((face[0][0] + face[1][0]) / 2, 0, (face[0][2] + face[2][2]) / 2), "small", skin)
            for j in (0, nz):
                for i in range(nx):
                    k.lay([point(a, j, s) for a, s in ((i, -1), (i + 1, -1), (i + 1, 1), (i, 1))],
                          (0, 0, 10), "top", lambda p: (p[0] / 24 + 0.5, p[1] / 24 + 0.5))
            for i in (0, nx):
                for j in range(nz):
                    k.lay([point(i, b, s) for b, s in ((j, -1), (j + 1, -1), (j + 1, 1), (j, 1))],
                          (0, 0, 10), "small", lambda p: (p[1] / 24 + 0.5, p[2] / 20))
        k.done()
    return build


for color, sets in SETS.items():
    for side, depth in (("L", 7), ("R", 3.4)):
        name = f"alien-pebble-{side.lower()}-{color}"
        MODELS[name] = entry(wall(name, color, depth), " ".join(f"{s}{side}13" for s in sets), "the back of the wall")

name = "alien-hollow-corner-red"
MODELS[name] = entry(hollow.corner(name, (0x100504, 0x541512, 0x8E543B, 0xDCC5AC)), "39F115", *hollow.GUESS)


# ----------------------------------------------------------- folded ramps
# Crease, skin, lit fold, wet crown. A common ramp in both directions, with
# the cut across y plum and the cut across x dark even on the mirrored turns.
TONES = {
    "olive": (0x384018, 0x737D39, 0xB5AD72, 0xF8DFAA),
    "dark": (0x501410, 0x8C482D, 0xB89460, 0xE4C797),
    "red": (0x761914, 0xB55942, 0xD29D79, 0xFFE5AD),
    "gold": (0x682B17, 0xAA7633, 0xDCC25B, 0xFFF3AB),
    "pink": (0x633454, 0xA46191, 0xC090B4, 0xFFE0AD),
}


def folds(color, ribbed, piece):
    """Keep the grain and sheen of the sleeping chambers in each palette."""
    original = flesh.folds(ribbed)
    dark, body, pale, shine = map(rgb, TONES[color])

    def make(n, c, r):
        paint, rough, bump = original(n, c, r)
        light = n.new("SeparateColor", {0: paint}).outputs[0]
        c = n.mix(n.ramp(light, 0.13, 0.21), dark, body)
        c = n.mix(n.ramp(light, 0.21, 0.33), c, pale)
        # Break up the glare across the broad, nearly horizontal steps.
        if ribbed and piece != "ramp":
            light = n.math("ADD", light, n.math("MULTIPLY", n.math("SUBTRACT", flesh.around(n, 0.5, 2), 0.6), 0.28))
        c = n.mix(n.ramp(light, 0.33, 0.55), c, shine)
        if not ribbed and piece in ("end", "landing"):
            # The flanks darken below the lip, especially in the hollow
            # between a landing and the flight in front of it.
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            shade = n.math("MULTIPLY", n.ramp(z, 19 * TALL, 3 * TALL), 0.76 if piece == "end" else 0.63)
            c = n.mix(shade, c, dark)
        return c, rough, bump
    return make


def bank(k, piece, across):
    """A cross section along y, swept across the tile. The near stair has a
    full-height landing. On the far stair the two slopes meet at height 12."""
    landing = piece == "landing"
    low = piece == "foot"
    end = piece == "shoulder"
    profile = ((0, 12), (3, 15.4), (8, 17.8), (14, 19.6), (19, 20), (24, 20))
    count = 4 if landing else 3

    def line(x):
        points = []
        for i in range(6 * count + 1):
            t = i / (6 * count)
            y = 24 * t + 1.35 * sin(pi * t) * sin(pi * x / 24)
            rise = sin(pi * (i % 6) / 6) ** 0.7
            if landing:
                z = 20
            elif low:
                z = min(12, 2 + y / 2)
            else:
                # Catmull-Rom can overshoot between the two level knots.
                z = min(20, curve(profile, y)[0])
            if end:
                z -= 1.6 * (x / 24) ** 2 * sin(pi * t)
            # Keep both rims level, even across the different turns of a stair.
            trough = (1 - rise) * min(1, i / 2, (6 * count - i) / 2)
            if landing or low:
                # The landing meets the lobe's flat edge. Keep a straight edge
                # on both sides of the low ramp too.
                trough *= sin(pi * x / 24)
            points.append((x, y, z - (0.46 if low else 0.85) * trough))
        return points

    rows = [line(x) for x in (0, 4, 8, 12, 16, 20, 24)]
    # Use the same crease attribute as alien_flesh.ramp.
    with k.part():
        for row in rows:
            for i, p in enumerate(row):
                at = k.real(p)
                mark = 1 - sin(pi * (i % 6) / 6) ** 0.7
                k.weld[tuple(round(v, 4) for v in at)] = k.mesh.v(at, mask=mark)
        k.skin(rows, lambda p: (0, 0, -1), k.flesh(True))
    side = k.flesh() if low or (landing and not across) else k.dark
    for row in (rows[0], rows[-1]):
        x = row[0][0]
        k.side([(x, 0, 0), *row, (x, 24, 0)], side)
    for y, z, ink in ((0, rows[0][0][2], k.flesh()), (24, rows[0][-1][2], k.flesh() if landing else k.cut)):
        k.side([(0, y, 0), (24, y, 0), (24, y, z), (0, y, z)], ink)
    k.box("z-")


class Stair(flesh.Block):
    def done(self, size, occlusion, sharp, margin):
        # A single tile seen from above needs only a small atlas.
        super().done(256, occlusion, sharp, margin // 2)


def stair(name, color, piece, across):
    def build():
        k, f = Stair(name), Finish(name, bevel=0)
        bpy.context.scene.cycles.samples = 6
        k.flesh = lambda ribbed=False: f.new("ribs.gill" if ribbed else "folds.gill", 0x7C547E, 0.42, custom=folds(color, ribbed, piece))
        if across:
            k.cut, k.dark = k.dark, k.cut
        if piece == "ramp":
            flesh.ramp(k)
        elif piece == "end":
            flesh.crest_end(k)
        else:
            bank(k, piece, across)
        k.finish()
    return build


# F194 and F195 share the same ramp. All the cuts on it are folded skin.
# The other pairs expose one of the two different cuts on the sides.
PIECES = {
    "ramp": (194, 195), "landing-x": (193,), "landing-y": (196,),
    "end-x": (192,), "end-y": (197,), "rise-y": (198,), "shoulder-y": (199,),
    "foot-y": (200,), "foot-x": (201,), "rise-x": (203,), "shoulder-x": (202,),
}
# 43F195-197 are in alien_flesh. Set 47 borrows the ramps of 46, and 46
# borrows F203 from 45. The other F201s are already in alien_block_40.
ALL = (39, 40, 41, 43, 44, 45, 46, 47)
PRESENT = {
    194: ALL[:-1],
    195: (39, 40, 41, 44, 45, 46),
    196: (39, 40, 41, 44, 45, 46),
    197: (39, 40, 41, 44, 45, 46, 47),
    201: (39, 42, 43, 47),
    203: (39, 40, 41, 43, 44, 45, 47),
}
for color in TONES:
    sets = {"olive": (44, 45, 46, 47), "dark": (41, 42)}.get(color, SETS[color])
    for part, numbers in PIECES.items():
        tags = [f"{s}F{n}" for n in numbers for s in sets if s in PRESENT.get(n, ALL)]
        if tags:
            name = f"alien-vault-{part}-{color}"
            build = stair(name, color, part.split("-")[0], part.endswith("-x"))
            MODELS[name] = entry(build, " ".join(tags), *flesh.HIDDEN)

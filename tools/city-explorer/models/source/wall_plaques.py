"""The headstones of the Slums graveyard, 28R76-83. All eight are one stone, and
only the name cut into it differs. The maps go on drawing the painted slab, a box
24 wide, 3 deep and a storey high, so the stone encloses it by a hair and its worn
edges never cut in as far as that box.

The sprites draw a letter 3 pixels wide, so M, N and H look alike there. The names
are those of the game's makers and are spelled as in the manual's credits."""

import numpy as np

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

LEFT, RIGHT, BACK, FRONT, TOP = -0.3, 24.3, -0.3, 3.6, z(20) + 0.25
FINE = 20  # texels of the lettering to a map unit
CUT = 0.42  # half the width of a stroke



def arc(x, y, rx, ry, a, b, n=9):
    return [(x + rx * cos(math.radians(lerp(a, b, i / n))), y + ry * sin(math.radians(lerp(a, b, i / n)))) for i in range(n + 1)]


def bowl(y, r, x=0.45):
    return [(0, y + r), (x, y + r), *arc(x, y, 1 - x, r, 90, -90), (0, y - r)]


# Strokes in a box 1 wide and 1 high.
GLYPHS = {
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.36), (0.8, 0.36)]],
    "B": [[(0, 0), (0, 1)], bowl(0.76, 0.24), bowl(0.26, 0.26)],
    "C": [arc(0.55, 0.5, 0.55, 0.5, 48, 312, 14)],
    "D": [[(0, 0), (0, 1)], bowl(0.5, 0.5, 0.35)],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.52), (0.8, 0.52)]],
    "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.52), (0.8, 0.52)]],
    "G": [[*arc(0.52, 0.5, 0.52, 0.5, 48, 325, 14), (0.98, 0.45), (0.6, 0.45)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "I": [[(0, 0), (0, 1)]],
    "J": [[(0.9, 1), (0.9, 0.3), *arc(0.45, 0.3, 0.45, 0.3, 0, -165)]],
    "K": [[(0, 0), (0, 1)], [(0.95, 1), (0, 0.42)], [(0.33, 0.62), (1, 0)]],
    "L": [[(0, 1), (0, 0), (0.95, 0)]],
    "M": [[(0, 0), (0.08, 1), (0.5, 0.25), (0.92, 1), (1, 0)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "O": [arc(0.5, 0.5, 0.5, 0.5, 0, 360, 20)],
    "P": [[(0, 0), (0, 1)], bowl(0.73, 0.27)],
    "R": [[(0, 0), (0, 1)], bowl(0.74, 0.26), [(0.45, 0.48), (1, 0)]],
    "S": [[*arc(0.5, 0.75, 0.46, 0.25, 30, 270), *arc(0.5, 0.25, 0.5, 0.25, 90, -150)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "U": [[(0, 1), (0, 0.36), *arc(0.5, 0.36, 0.5, 0.36, 180, 360), (1, 1)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "Y": [[(0, 1), (0.5, 0.48), (1, 1)], [(0.5, 0.48), (0.5, 0)]],
    "-": [[(0.1, 0.48), (0.9, 0.48)]],
}
WIDE = {"I": 0.0, "M": 1.12, "-": 0.7}

# Each line: its text, where it starts and ends along the stone, and its foot and
# head in the 20 steps of a storey. The last number is the height of the ornament.
NAMES = {
    "joe-bloggs": ([("JOE", 6, 15, 16.7, 18.7), ("BLOGGS", 1.2, 23, 14.0, 16.0)], 12.6),
    "mark-simmons": ([("MARK", 5, 20, 16.5, 18.5), ("SIMMONS", 1, 23.1, 13.5, 15.5)], 12.3),
    "andy-greene": ([("ANDY", 5, 20, 16.5, 18.5), ("GREENE", 2, 22, 13.8, 15.8)], 12.3),
    "david-bostock": ([("DAVID", 4, 21, 16.2, 18.2), ("BOSTOCK", 0.9, 23.1, 13.3, 15.4)], 11.9),
    "thad-frogley": ([("THAD", 5, 20, 16.5, 18.5), ("FROGLEY", 0.9, 23.1, 13.5, 15.5)], 12.3),
    "steve-moorhouse": ([("STEVE", 3.5, 22, 16.4, 18.4), ("MOOR-", 2, 21, 13.0, 15.0), ("HOUSE", 5, 23, 10.5, 12.5)], 9.3),
    "nick-gollop": ([("NICK", 6, 18, 16.5, 18.5), ("GOLLOP", 2, 22.5, 13.4, 15.4)], 11.9),
    "julian-gollop": ([("JULIAN", 2.5, 22, 16.1, 18.0), ("GOLLOP", 2, 22.5, 13.4, 15.4)], 11.9),
}


def strokes(lines, ornament):
    """Every stroke of an inscription, in units along and up the stone."""
    for text, start, end, foot, head in lines:
        widths = [WIDE.get(c, 0.92) for c in text]
        # A stroke is as wide as CUT on both sides, also at the ends of the line.
        gap = 0.42
        size = (end - start - 2 * CUT) / (sum(widths) + gap * (len(text) - 1))
        x = start + CUT
        for c, w in zip(text, widths):
            for path in GLYPHS[c]:
                yield [(x + u * (w or 1) * size, lerp(z(foot) + CUT, z(head) - CUT, v)) for u, v in path]
            x += (w + gap) * size
    # A small cross between two dashes closes every inscription.
    h = z(ornament)
    yield [(6.4, h), (8.6, h)]
    yield [(15.4, h), (17.6, h)]
    yield [(10.4, h), (13.6, h)]
    yield [(12, h - 1.3), (12, h + 1.3)]


def lettering(name):
    """A picture of the face: red is how deep it is cut, green where it is cut."""
    w, h = 24 * FINE, round(z(20) * FINE)
    x, y = np.meshgrid((np.arange(w) + 0.5) / FINE, (np.arange(h) + 0.5) / FINE)
    far = np.full((h, w), 9.0)
    for path in strokes(*NAMES[name]):
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((x - ax) * dx + (y - ay) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
            far = np.minimum(far, np.hypot(x - ax - t * dx, y - ay - t * dy))
    data = np.zeros((h, w, 4), np.float32)
    data[..., 0] = np.clip(1.25 * (1 - far / CUT), 0, 1)  # sloped sides and a flat floor
    data[..., 1] = np.clip((CUT - far) * FINE / 2.5 + 0.5, 0, 1)
    data[..., 3] = 1
    img = bpy.data.images.new("lettering", w, h, float_buffer=True, is_data=True)
    img.pixels.foreach_set(data.ravel())
    img.pack()
    return img


def weathered(img=None):
    """Pale speckled stone with grey clouds, tan lichen and small pits. The face has
    an inscription, and its letters keep the dark filling of the sprites."""
    def make(n, c, r):
        n3 = n.noise(0.32, 5)
        c = n.mix(n.ramp(n3, 0.4, 0.66), c, rgb(0xA2A29E))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 4), 0.55, 0.72), 0.6), c, rgb(0xCFCFCC))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.55, 5, n.scaled((1, 1, 0.45))), 0.58, 0.7), 0.5), c, rgb(0x9EADAD))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.25, 5), 0.6, 0.68), 0.75), c, rgb(0xC2A888))
        # The grains of the stone, dark and light.
        grain = n.noise(4.2, 2)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.54, 0.64), 0.42), c, rgb(0x7F7C75))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("SUBTRACT", 1, grain), 0.55, 0.64), 0.4), c, rgb(0xE0E0DC))
        # Paler where rain runs over the top, darker toward the soil.
        up = n.new("SeparateXYZ", {"Vector": n.pos}).outputs["Z"]
        c = n.mix(n.math("MULTIPLY", n.ramp(up, z(19), z(20)), 0.45), c, rgb(0xD2D2CE))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("SUBTRACT", z(5.5), up), 0, z(4)), 0.45), c, rgb(0x7E7B70))
        pit = n.ramp(n.noise(3.4, 3), 0.62, 0.74)
        c = n.mix(n.math("MULTIPLY", pit, 0.4), c, rgb(0x6F6D68))
        height = n.math("ADD", n.math("MULTIPLY", n.noise(2.2, 5), 0.12), n.math("MULTIPLY", pit, -0.1))
        if img:
            at = n.new("VectorMath", {0: n.pos, 1: (12, 0, 0)}, operation="ADD").outputs[0]
            at = n.new("SeparateXYZ", {"Vector": at}).outputs
            uv = n.new("CombineXYZ", {"X": n.math("DIVIDE", at["X"], 24), "Y": n.math("DIVIDE", at["Z"], z(20))}).outputs[0]
            cut = n.new("SeparateColor", {"Color": n.new("TexImage", {"Vector": uv}, image=img, extension="CLIP").outputs[0]}).outputs
            dark = n.mix(n.ramp(n.noise(1.6, 3), 0.45, 0.8), rgb(0x2E2E32), rgb(0x46464A))
            c = n.mix(cut["Green"], c, dark)
            height = n.math("SUBTRACT", height, n.math("MULTIPLY", cut["Red"], 0.4))
        return c, r, (height, 1.0)
    return make


def worn(i, k, most):
    """How far an edge is worn away at one spot, up to `most`."""
    v = sin(i * 12.9898 + k * 78.233) * 43758.5453
    return most * (0.3 + 0.7 * (v - math.floor(v)) ** 2)


def stone(m, rock, face):
    """Rings from the ground up, each running along the front, round the right end
    and back. Only the edges are worn: the four sides are flat."""
    along = [LEFT, 2.1, 5.2, 8.8, 11.4, 15.3, 18.9, 21.6, RIGHT]
    n = len(along) - 1

    def ring(level, front, back, inset=None):
        # The corners are cut at each level by an amount of their own.
        a, b, c, d = (worn(level, k, 0.5) for k in range(4))
        ahead, behind = inset or ([0] * (n + 1), [0] * (n + 1))
        x0, x1 = (LEFT + 0.32, RIGHT - 0.32) if inset else (LEFT, RIGHT)
        near = [[x, FRONT - s, h] for x, s, h in zip(along, ahead, front)]
        rear = [[x, BACK + s, h] for x, s, h in zip(along, behind, back)]
        near[0][0], near[n][0], rear[n][0], rear[0][0] = x0 + a, x1 - b, x1 - c, x0 + d
        right = [(x1, FRONT - b - ahead[n], front[n]), (x1, BACK + c + behind[n], back[n])]
        left = [(x0, BACK + d + behind[0], back[0]), (x0, FRONT - a - ahead[0], front[0])]
        return near + right + rear[::-1] + left

    levels = [0, z(3.1), z(7.4), z(10.2), z(14.6), z(17.3)]
    rows = [ring(k, [h] * (n + 1), [h] * (n + 1)) for k, h in enumerate(levels)]
    drop = [[worn(i, 20 + s, 0.62 if s == 0 else 0.45) for i in range(n + 1)] for s in (0, 1)]
    rows.append(ring(6, *([TOP - v for v in side] for side in drop)))
    rows.append(ring(6, [TOP] * (n + 1), [TOP] * (n + 1), ([worn(i, 30, 0.7) for i in range(n + 1)], [worn(i, 31, 0.45) for i in range(n + 1)])))
    size = len(rows[0])
    for k, (low, high) in enumerate(zip(rows, rows[1:])):
        for i in range(size):
            j = (i + 1) % size
            quad = [low[j], low[i], high[i], high[j]]
            m.f([m.v(p) for p in quad], face if i < n and k < len(rows) - 2 else rock, False)
    m.f([m.v(p) for p in rows[-1][::-1]], rock, False)
    m.f([m.v(p) for p in rows[0]], rock, False)


def headstone(name):
    def build():
        rock = material(f"{name}.stone.plate", 0xBBBBB7, 0.85, bevel=0.12, custom=weathered()).name
        face = material(f"{name}.face.plate", 0xBBBBB7, 0.85, bevel=0.12, custom=weathered(lettering(name.removeprefix("wall-plaque-")))).name
        m = tiled("headstone")
        stone(m, rock, face)
        bake([m.object()], 512, margin=4)
    return build


TAGS = ["28R76", "28R77", "28R78", "28R79", "28R80", "28R81", "28R82", "28R83"]
GUESSES = ["back and left end", "M and N, which the sprites draw like H"]
MODELS = {f"wall-plaque-{name}": prop(headstone(f"wall-plaque-{name}"), [tag], GUESSES) for name, tag in zip(NAMES, TAGS)}

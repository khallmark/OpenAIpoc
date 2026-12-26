"""Notice boards and blackboards on walls. The wall keeps its own paint, with the
flat board on it, and these cover it. The wall's face is at x=0 and the room lies
toward +x. Seen from the room, +y is to the right. z() counts from the storey's
floor. The pictures are drawn here, stroke by stroke; none come from the game.

A blackboard hangs over two tiles, with a model for each half. The halves end on
the tile's edge, and both are there while either is baked, so the shade runs on."""

import numpy as np

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
DOTS = 24  # pixels to a map unit, for the pictures below


class Picture:
    """Flat art over y0..y1 and steps h0..h1, laid on by position."""

    def __init__(self, y0, y1, h0, h1, ground, seed):
        self.y0, self.z0 = y0, z(h0)
        self.shape = int((z(h1) - z(h0)) * DOTS), int((y1 - y0) * DOTS)
        self.rng = np.random.default_rng(seed)
        self.dots = np.empty((*self.shape, 3))
        self.dots[:] = rgb(ground)
        self.up, self.across = np.mgrid[0:self.shape[0], 0:self.shape[1]] / DOTS

    def lay(self, cover, color):
        cover = np.clip(cover, 0, 1)[..., None]
        self.dots += (np.array(rgb(color)) - self.dots) * cover

    def strokes(self, lines, width, color, chalk=0.0):
        """Lines of points, in units from the lower left corner."""
        cover = np.zeros(self.shape)
        for line in lines:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                dx, dy = bx - ax, by - ay
                t = np.clip(((self.across - ax) * dx + (self.up - ay) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
                far = np.hypot(self.across - ax - t * dx, self.up - ay - t * dy)
                cover = np.maximum(cover, np.clip((width / 2 - far) * DOTS + 0.5, 0, 1))
        self.lay(cover * (1 - chalk * self.rng.random(self.shape)), color)

    def smudge(self, x, y, wide, tall, color, much):
        far = ((self.across - x) / wide) ** 2 + ((self.up - y) / tall) ** 2
        self.lay(much * np.exp(-far * 2) * (0.6 + 0.4 * self.rng.random(self.shape)), color)

    def material(self, name, rough):
        # A square, because the unwrapping stretches faces by the shape of their picture.
        side = max(self.shape)
        dots = np.pad(self.dots, [(0, side - n) for n in self.shape] + [(0, 0)], "edge")
        image = bpy.data.images.new(name, side, side, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"  # the numbers are linear already
        image.pixels.foreach_set(np.dstack([dots, np.ones((side, side))]).astype(np.float32).ravel())

        def paint(n, color, r):
            at = n.new("SeparateXYZ", {0: n.pos})
            u = n.math("DIVIDE", n.math("SUBTRACT", at.outputs["Y"], self.y0), side / DOTS)
            v = n.math("DIVIDE", n.math("SUBTRACT", at.outputs["Z"], self.z0), side / DOTS)
            tex = n.new("TexImage", {"Vector": n.new("CombineXYZ", {0: u, 1: v}).outputs[0]}, image=image, extension="EXTEND")
            return tex.outputs["Color"], r, None

        return material(name, 0x808080, rough, bevel=0, custom=paint).name


# Letters as strokes on a grid two wide and four tall.
LETTERS = {
    "A": "00 14 20/0.51.8 1.51.8", "B": "00 04 1.54 1.52.2 02.2 22 20 00", "C": "24 04 00 20", "D": "00 04 14 23 21 10 00",
    "E": "24 04 00 20/02 1.52", "I": "10 14", "M": "00 04 12 24 20", "N": "00 04 20 24", "O": "00 04 24 20 00",
    "R": "00 04 24 22 02 20", "S": "24 04 02 22 20 00", "T": "04 24/14 10", "V": "04 10 24", "F": "00 04 24/02 1.52",
    "X": "00 24/04 20", "Y": "04 12 24/12 10", "2": "04 24 22 02 00 20", "+": "02 22/11 13", "=": "01.4 21.4/02.6 22.6",
    "a": "03 23 20 00 01.6 21.6", "b": "04 00 20 22 02", "c": "22 02 00 20",
}


def points(text):
    """'0.51.8' is (0.5, 1.8): each number has one digit before its point."""
    out, i = [], 0
    while i < len(text):
        j = i + (3 if text[i + 1:i + 2] == "." else 1)
        out.append(float(text[i:j]))
        i = j
    return tuple(out)


def write(text, x, y, size):
    lines = []
    for letter in text:
        for part in LETTERS[letter].split("/") if letter != " " else []:
            lines.append([(x + p[0] * size / 4, y + p[1] * size / 4) for p in map(points, part.split())])
        x += size * 0.78
    return lines


def scrawl(rng, x, y, long, size):
    """A line of writing too small to read."""
    lines, end = [], x + long
    while x < end - size:
        word = min(end, x + size * rng.uniform(1.5, 4))
        steps = np.arange(x, word, size * 0.32)
        lines.append([(a, y + size * rng.uniform(0, 1) * (0.9 if i % 2 else 0.3)) for i, a in enumerate(steps)])
        x = word + size * 0.7
    return [line for line in lines if len(line) > 1]


def bar(m, y0, y1, h0, h1, x0, x1, mat, runs_on=""):
    """A block on the wall, without its back. It has no end on the sides in runs_on,
    `l` or `r`, where more of it follows. A long one is made of short pieces, which
    fill the texture better."""
    if (count := math.ceil((y1 - y0) / 8.1)) > 1:
        cuts = [lerp(y0, y1, i / count) for i in range(count + 1)]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            on = ("l" if i or "l" in runs_on else "") + ("r" if i < count - 1 or "r" in runs_on else "")
            bar(m, a, b, h0, h1, x0, x1, mat, on)
        return
    z0, z1 = z(h0), z(h1)
    back, front = ([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)] for x in (x0, x1))
    face(m, front, mat)
    for i, side in enumerate("brtl"):
        if side not in runs_on:
            j = (i + 1) % 4
            face(m, [back[i], back[j], front[j], front[i]], mat)


def notice(name, look, wide, low, high, sheets, over=0):
    """A framed board with a name rail on top. sheets: left, bottom, width and
    height in units from the panel's lower left corner, the paper's color, what is on it.
    The top rail runs back over the wall by `over`, where the wall's top has board paint."""

    def build():
        frame, edge, strip, letters, ground, ink = look
        wood = material(f"{name}.frame.paint", frame, 0.55, vary=(edge, 0.9, 0.55), wear=(edge, 0.5), grime=(strip, 0.5), bevel=0.12).name
        y0, y1, rail, sill = -wide / 2, wide / 2, high - 3, low + 0.85
        # Everything printed shares one picture, the name rail's too.
        art = Picture(y0, y1, low, high, ground, 7)
        up = z(sill) - z(low)
        for x, y, w, h, paper, kind in sheets:
            x, y = x + 1.3, y + up
            art.lay((abs(art.across - x - w / 2) < w / 2 + 0.1) & (abs(art.up - y - h / 2) < h / 2 + 0.1), paper)
            line, top = 0.3, y + h - 0.75
            if kind == "photo":
                art.lay((abs(art.across - x - w / 2) < w * 0.36) & (abs(art.up - y - h * 0.6) < h * 0.27), ink)
                art.smudge(x + w / 2, y + h * 0.62, w * 0.24, h * 0.2, paper, 0.9)
                top = y + h * 0.22
            elif kind == "title":
                art.lay((abs(art.across - x - w / 2) < w * 0.36) & (abs(art.up - top - 0.05) < 0.27), ink)
                top -= 0.85
            while top > y + 0.25:
                art.strokes(scrawl(art.rng, x + 0.35, top, w - 0.7, line), 0.1, ink)
                top -= 0.62
        foot = z(rail + 0.85) - z(low)
        art.lay((abs(art.across - wide / 2) < wide * 0.39) & (art.up > foot) & (art.up < foot + z(1.35)), strip)
        title = "NOTICE BOARD"
        art.strokes(write(title, wide / 2 - len(title) * 0.78 * 1.35 / 2, foot + 0.42, 1.35), 0.25, letters)
        print_ = art.material(f"{name}.print.paint", 0.8)

        m = Mesh("board")
        bar(m, y0, y1, low, sill, 0, 1.3, wood)
        bar(m, y0, y1, rail, high, 0, 1.3, wood)
        if over:
            bar(m, y0, y1, 19.9, high, -over, 0, wood)
            face(m, [(-over, y1, z(19.9)), (-over, y0, z(19.9)), (-over, y0, z(high)), (-over, y1, z(high))], wood)
        for a, b in ((y0, y0 + 1.3), (y1 - 1.3, y1)):
            bar(m, a, b, sill, rail, 0, 1.15, wood)
        face(m, [(0.4, y0 + 1.3, z(sill)), (0.4, y1 - 1.3, z(sill)), (0.4, y1 - 1.3, z(rail)), (0.4, y0 + 1.3, z(rail))], print_)
        bar(m, -wide * 0.39, wide * 0.39, rail + 0.85, rail + 2.2, 1.3, 1.42, print_)
        pin = material(f"{name}.pin.paint", 0xA8402C, 0.35, bevel=0).name
        for x, y, w, h, *_ in sheets:
            a, b = y0 + 1.3 + x, z(sill) + y
            bar(m, a, a + w, b / RISE, (b + h) / RISE, 0.4, 0.56, print_)
            m.lathe([(0.56, 0.2), (0.72, 0.13)], pin, axis="x", at=(0, a + w / 2, b + h - 0.3), sides=6, caps=True, flow=1)
        bake([m.object()], 512, margin=3)

    return build


def door_board(name):
    def build():
        wood = material(f"{name}.frame.paint", 0x9C775D, 0.6, vary=(0x7E5B45, 1.2, 0.5), grime=(0x514941, 0.6), bevel=0.08).name
        cork = material(f"{name}.cork.paint", 0x8A654D, 0.95, vary=(0x6D5551, 3.2, 0.7), bevel=0).name
        m = Mesh("board")
        for a, b, low, high in ((-5, 5, 13.3, 13.9), (-5, 5, 17.5, 18.1), (-5, -4.2, 13.9, 17.5), (4.2, 5, 13.9, 17.5)):
            bar(m, a, b, low, high, 0, 0.7, wood)
        face(m, [(0.35, -4.2, z(13.9)), (0.35, 4.2, z(13.9)), (0.35, 4.2, z(17.5)), (0.35, -4.2, z(17.5))], cork)
        bake([m.object()], 128, margin=3)

    return build


def lesson():
    """What is chalked on both halves, 48 wide."""
    art = Picture(-24, 24, 6.6, 17.8, 0x0B0C0B, 3)
    chalk, pale, dim = 0xC9C9C4, 0x9A9C98, 0x4A4C49
    for spot in ((9, 6, 8, 4), (17, 13, 7, 3), (31, 9, 9, 5), (41, 5, 6, 4)):
        art.smudge(*spot, dim, 0.4)
    art.strokes(write("F = Ma", 3.4, 13.4, 2.3), 0.3, chalk, 0.5)
    art.strokes(write("a2 + b2 = c2", 3.4, 10, 1.5), 0.24, chalk, 0.5)
    for row in range(5):
        art.strokes(scrawl(art.rng, 3.4, 7.6 - row * 1.4, 13 - row % 2 * 3, 0.8), 0.17, pale, 0.6)
    # A right triangle with its squares, across the seam.
    art.strokes([[(20, 4), (28, 4), (20, 10), (20, 4)], [(20, 5), (21, 5), (21, 4)]], 0.26, chalk, 0.5)
    art.strokes([[(20, 4), (20, 1), (28, 1), (28, 4)]], 0.17, pale, 0.6)
    art.strokes(write("a", 18.3, 6.4, 1.6) + write("b", 23.4, 1.8, 1.6) + write("c", 25, 7.4, 1.6), 0.22, chalk, 0.5)
    # A curve on its axes.
    art.strokes([[(33, 3), (33, 14)], [(31.5, 4.5), (44, 4.5)], [(32.6, 13.3), (33, 14), (33.4, 13.3)], [(43.3, 4.9), (44, 4.5), (43.3, 4.1)]], 0.22, chalk, 0.5)
    art.strokes([[(33 + t, 5 + t * t * 0.085) for t in np.arange(0, 10, 0.5)]], 0.28, chalk, 0.4)
    art.strokes(write("Y", 31, 13, 1.5) + write("X", 43.6, 2.4, 1.5), 0.2, chalk, 0.5)
    for row in range(3):
        art.strokes(scrawl(art.rng, 36, 15.8 - row * 1.4, 8, 0.8), 0.17, pale, 0.6)
    return art


def blackboard(name, side):
    def build():
        # The wall has a flat block behind the board, 2 deep from step 4 to 19,
        # that carries its paint. The frame wraps it, and sticks out past the block's
        # outer ends, which are on the tile's edge.
        wood = material(f"{name}.frame.paint", 0xC8944F, 0.5, vary=(0xB06F38, 0.7, 0.55), wear=(0xE0B878, 0.6), grime=(0x4A2C18, 0.55), bevel=0.14).name
        slate = lesson().material(f"{name}.slate.paint", 0.85)

        def half(end):
            m = Mesh(f"half-{end}")
            y0, y1, on = (-24.15, 0, "r") if end == "left" else (0, 24.15, "l")
            face(m, [(2.25, y0, z(6.6)), (2.25, y1, z(6.6)), (2.25, y1, z(17.8)), (2.25, y0, z(17.8))], slate)
            bar(m, y0, y1, 17.4, 19.6, 0, 3.3, wood, on)
            bar(m, y0, y1, 3.8, 5.4, 0, 3.2, wood, on)
            bar(m, y0, y1, 5.4, 6.9, 0, 4.4, wood, on)
            a, b = (y0, y0 + 2) if end == "left" else (y1 - 2, y1)
            bar(m, a, b, 6.9, 17.4, 0, 2.95, wood)
            return m.object()

        halves = {end: half(end) for end in ("left", "right")}
        bake([halves[side]], 512, margin=3)
        bpy.data.objects.remove(halves["right" if side == "left" else "left"])
        # Each tile's model stands in the middle of its tile.
        shift = 12 if side == "left" else -12
        halves[side].data.transform(Matrix.Translation((0, shift, 0)))

    return build


# frame, its edges, name strip, letters, panel, ink
POLICE = (0xBA9669, 0xDBB68E, 0x51453A, 0xCDB08A, 0xF8F2C6, 0x77776E)
POLICE_SHADE = (0x9C7C59, 0xBA9669, 0x2A2522, 0x8C7454, 0x64635A, 0x34332F)
SCHOOL = (0xB5A088, 0xDBC7B6, 0x665048, 0xC9B49A, 0xF6EFC4, 0x807A7C)
SCHOOL_SHADE = (0x7C6D57, 0xA68A71, 0x2A2420, 0x857660, 0x586052, 0x2C2D29)
WHITE, GREY, CREAM = 0xEFEFEF, 0xD3D5D2, 0xDBC7B6
DIM, ASH, TAN = 0x8F9188, 0xCFCCC2, 0x967B5D


def police(a, b, c):
    return [(0.8, 3.6, 4, 5.2, b, "photo"), (5.6, 5, 3, 3.7, c, ""), (5.4, 0.7, 5.2, 3.9, a, "title"), (11.4, 2.4, 3.2, 5.8, b, ""),
            (15.4, 4.4, 4.4, 4.2, a, "title"), (15.8, 0.8, 3, 3, c, "")]


def school(a, b, c):
    return [(1.2, 2.6, 4.2, 5, b, "photo"), (6.2, 3.8, 3.6, 3.6, c, "title"), (6.8, 0.5, 2.8, 2.7, b, ""), (10.4, 1, 5, 4.4, a, "title"),
            (10.9, 5.8, 4, 2.3, c, ""), (16.3, 3.2, 3.8, 4.8, c, "")]


GUESSES = ["what is written: the sprites only hint at it", "sides away from the camera"]
MODELS = {
    "wall-board-notice-police": prop(notice("wall-board-notice-police", POLICE, 23.4, 8.6, 19.3, police(WHITE, GREY, CREAM)), ["02R24"], GUESSES),
    "wall-board-notice-police-shade": prop(notice("wall-board-notice-police-shade", POLICE_SHADE, 23.4, 8.6, 19.3, police(ASH, DIM, TAN)), ["02L22"], GUESSES),
    "wall-board-notice-school": prop(notice("wall-board-notice-school", SCHOOL, 23.9, 10.7, 20.15, school(WHITE, GREY, CREAM), 3), ["04R10"], GUESSES),
    "wall-board-notice-school-shade": prop(notice("wall-board-notice-school-shade", SCHOOL_SHADE, 23.9, 10.7, 20.15, school(ASH, DIM, TAN), 3), ["04L8"], GUESSES),
    "wall-board-door": prop(door_board("wall-board-door"), ["02L4"], ["cork: the sprite shows a plain brown panel"]),
    "wall-board-chalk-left": prop(blackboard("wall-board-chalk-left", "left"), ["04L26", "04R28"], GUESSES),
    "wall-board-chalk-right": prop(blackboard("wall-board-chalk-right", "right"), ["04L27", "04R29"], GUESSES),
}

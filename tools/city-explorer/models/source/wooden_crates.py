"""Planked wooden crates, alone or stacked in twos, for the warehouses and factories.

The maps place seven thousand, so one crate has 132 triangles. The frame, the sunk
panels and the braces are modelled; the boards and their joints are painted."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
R, H, SUNK, POST, RAIL = 9.9, 9.95, 0.75, 1.9, 1.1
# Boards, their darker tone, posts and rails, braces, joints.
PINE = (0xD4B064, 0xB8925C, 0xB28A56, 0x80583A, 0x654934)
OLIVE = (0x949A50, 0x86844A, 0x927040, 0x5E482E, 0x2C2018)


def boards(count, dark, joint, upright):
    """Boards across the mask, each with its own tone, the grain along them."""
    def make(n, c, r):
        at = n.math("MULTIPLY", n.attr(), count)
        f = n.math("FRACT", at)
        gap = n.math("SUBTRACT", 1.0, n.ramp(n.math("MINIMUM", f, n.math("SUBTRACT", 1.0, f)), 0.015, 0.05))
        tone = n.new("TexWhiteNoise", {"W": n.math("FLOOR", n.math("ADD", at, 0.001))}, noise_dimensions="1D").outputs[0]
        grain = n.noise(1.0, 4, n.scaled((0.18, 0.18, 2.4) if upright else (0.18, 2.4, 1)))
        c = n.mix(n.math("ADD", n.math("MULTIPLY", tone, 0.45), n.math("MULTIPLY", n.ramp(grain, 0.42, 0.7), 0.3)), c, rgb(dark))
        return n.mix(gap, c, rgb(joint)), r, (n.math("MULTIPLY", gap, -1.0), 0.14)
    return make


def crate(m, name, at):
    x, y, z, yaw = at
    side, lid, frame, bar = (f"{name}.{part}.paint" for part in ("side", "lid", "frame", "brace"))
    P, I, L, middle = R - POST, R - SUNK, H - 0.4, (0, 0, H / 2)
    # Maps are mirrored, so a turn runs the other way here.
    stand = Matrix.Translation(point(x, y, z)) @ Matrix.Rotation(math.radians(-yaw), 4, "Z")

    def panel(corners, masks, inside, mat):
        q = [point(*p) for p in corners]
        ids = [m.g(p, k) for p, k in zip(corners, masks)]
        out = (q[1] - q[0]).cross(q[2] - q[0]).dot(q[0] - point(*inside)) > 0
        m.f(ids if out else ids[::-1], mat, False)

    def sunken(to, u, low, high, wide):
        """The sides of the hollow, and a brace from its upper left to its lower right."""
        ring = [(-u, low), (u, low), (u, high), (-u, high)]
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            m.face([to(a, b, 0), to(c, d, 0), to(c, d, 1), to(a, b, 1)], to(1.5 * (a + c), 1.5 * (b + d) - low - high, .5), frame)
        across = wide if low == -u else wide * 1.2 * 2 * u / (high - low) / T
        line = [(-u, high), (across - u, high), (u, low + wide), (u, low), (u - across, low), (-u, high - wide)]
        inside = to(0, (low + high) / 2, -1)
        m.face([to(a, b, .85) for a, b in line], inside, bar)
        for i, j in ((1, 2), (4, 5)):
            m.face([to(*line[i], 0), to(*line[j], 0), to(*line[j], .85), to(*line[i], .85)], to(0, (low + high) / 2, .4), bar)

    for turn in range(0, 360, 90):
        m.xf = stand @ Matrix.Rotation(math.radians(-turn), 4, "Z")
        panel([(-P, I, RAIL), (P, I, RAIL), (P, I, H - RAIL), (-P, I, H - RAIL)], (0, 0, 1, 1), middle, side)
        for a, b, c, d in ((-R, -P, 0, H), (P, R, 0, H), (-P, P, 0, RAIL), (-P, P, H - RAIL, H)):
            m.face([(a, R, c), (b, R, c), (b, R, d), (a, R, d)], middle, frame)
        sunken(lambda u, v, o: (u, I + o * SUNK, v), P, RAIL, H - RAIL, 1.25)
        m.face([(-R, R, H), (R, R, H), (P, P, H), (-P, P, H)], middle, frame)
    m.xf = stand
    panel([(-P, -P, L), (P, -P, L), (P, P, L), (-P, P, L)], (0, 0, 1, 1), middle, lid)
    sunken(lambda u, v, o: (u, v, L + o * (H - L)), P, -P, P, 1.9)
    m.face([(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], middle, frame)
    m.xf = Matrix()


def stack(name, boxes, colors):
    def build():
        board, dark, post, brace, joint = colors
        material(f"{name}.side.paint", board, 0.78, bevel=0, custom=boards(4, dark, joint, True))
        material(f"{name}.lid.paint", board, 0.78, bevel=0, custom=boards(5, dark, joint, False))
        material(f"{name}.frame.paint", post, 0.74, bevel=0.15)
        material(f"{name}.brace.paint", brace, 0.74, bevel=0.12)
        m = Garden(name)
        for box in boxes:
            crate(m, name, box)
        finish(m, 512, 3.0)
    return build


# Each box is x, y, height and turn, in Ground cells from the middle of the tile.
SHAPES = {
    "single": [(0, 0, 0, 6)],
    "askew": [(0, 0, 0, 6), (0, 0, H, -13)],
    "stepped": [(-1.25, 1.25, 0, 0), (.75, -.75, H, 0)],
    "left": [(-.2, .2, 0, 0), (-1.4, .6, H, 0)],
    "right": [(.75, -.75, 0, 0), (-.25, .25, H, 0)],
    "square": [(0, 0, 0, 6), (0, 0, H, 0)],
}
CRATES = {
    "wooden-crate-single": ("single", PINE, "21F18 22F165"),
    "wooden-crates-askew": ("askew", PINE, "21F11 22F158"),
    "wooden-crates-stepped": ("stepped", PINE, "21F12 22F159"),
    "wooden-crates-left": ("left", PINE, "21F13"),
    "wooden-crates-right": ("right", PINE, "21F14"),
    "wooden-crates-square": ("square", PINE, "21F15 22F162 27F141"),
    "olive-crates-right": ("right", OLIVE, "37F95"),
    "olive-crates-square": ("square", OLIVE, "37F96"),
}
MODELS = {name: prop(stack(name, SHAPES[shape], colors), sprites.split(), inferred=["far sides"])
          for name, (shape, colors, sprites) in CRATES.items()}

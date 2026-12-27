"""Basketball hoops on plank walls, sprites 03R35, 05R20, 10R36 and 15R40.

The sprites paint the hoop flat on the wall, which would show from the side. A
thin panel with the same planks covers the whole face of the wall, and the
backboard, ring and net stand in front of it. The wall's face is at y=0, the
room lies toward +y, and z=0 is the foot of the storey."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

PANEL = 0.2
# The backboard on the wall, and the middle of the ring.
BOARD, LOW, HIGH = (-4, 7), 8.6, 16
RING, WIRE = (1.5, 6.5, 10.9), 0.36
REACH = 3.55


def planks(joints, streak, flecks):
    """Upright planks. Each joint is its place, half its width, color and strength.
    The flecks are a color and how much of the wood they cover."""
    def make(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
        broad = n.noise(1.0, 3, n.scaled((1.1, 1.1, 0.07)), 0.6, 0.3)
        fine = n.noise(1.0, 3, n.scaled((3.4, 3.4, 0.35)), 0.6)
        c = n.mix(n.math("MULTIPLY", n.ramp(broad, 0.4, 0.6), 0.8), c, rgb(streak))
        for i, (color, share) in enumerate(flecks):
            spots = n.noise(1.0, 2, n.scaled((0.75 + i * 0.2, 1, 0.45 + i * 0.1)), 0.5, 0.6)
            edge = 0.66 - share * 0.4
            c = n.mix(n.math("MULTIPLY", n.ramp(spots, edge, edge + 0.04), 0.6), c, rgb(color))
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.42, 0.66), 0.72), c, n.mix(1.0, c, (0.55, 0.45, 0.36), "MULTIPLY"))
        for at, half, color, strength in joints:
            near = n.math("ABSOLUTE", n.math("SUBTRACT", x, at - 12))
            c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(near, half * 0.5, half * 1.3)), strength), c, rgb(color))
        return c, r, (fine, 0.02)
    return make


def away(n, x, z):
    """How far a point of the board is from this spot on it."""
    here = n.new("VectorMath", {0: n.pos, 1: (x, 0, z * TALL)}, operation="SUBTRACT").outputs[0]
    flat = n.new("VectorMath", {0: here, 1: (1, 0, 1)}, operation="MULTIPLY").outputs[0]
    return n.new("VectorMath", {0: flat}, operation="LENGTH").outputs["Value"]


def height(n):
    return n.math("DIVIDE", n.new("SeparateXYZ", {0: n.pos}).outputs[2], TALL)


def ball(n, c, r):
    """A round target."""
    d = away(n, 1.0, 11.9)
    c = n.mix(n.ramp(d, 4.15, 4.3), rgb(0x9E1F55), c)
    return n.mix(n.ramp(d, 3.75, 3.9), rgb(0x69284D), c), r, None


def confetti(n, c, r):
    """Dark and violet flecks."""
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.5, 2), 0.5, 0.56), 0.8), c, rgb(0x823879))
    for scale, color in ((0.62, 0x0C1879), (0.55, 0x14141C)):
        c = n.mix(n.ramp(n.cells(scale), 0.27, 0.33), rgb(color), c)
    return c, r, None


def hoop(n, c, r):
    """A pink ring over a pink foot."""
    d = n.math("ABSOLUTE", n.math("SUBTRACT", away(n, 1.4, 12.8), 3.0))
    c = n.mix(n.ramp(d, 0.4, 0.55), rgb(0xB65AA0), c)
    k = n.ramp(n.math("ADD", height(n), n.math("MULTIPLY", n.noise(0.7, 2), 1.6)), 10.9, 11.3)
    foot = n.mix(n.ramp(n.noise(0.9, 2), 0.46, 0.54), rgb(0x9A4596), rgb(0xC33892))
    return n.mix(k, foot, c), r, None


def swirl(n, c, r):
    """Blue and magenta with sparks of red."""
    c = n.mix(n.ramp(n.noise(0.42, 2, distort=1.5), 0.5, 0.54), c, rgb(0xA2008A))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 2), 0.54, 0.58), 0.9), c, rgb(0x3851EF))
    k = n.ramp(n.math("ADD", height(n), n.math("MULTIPLY", n.noise(0.7, 2), 1.6)), 10.6, 11.0)
    c = n.mix(k, rgb(0xA2008A), c)
    return n.mix(n.ramp(n.cells(0.45), 0.2, 0.27), rgb(0xCB1C0C), c), r, None


def net(k, ink):
    """Cords that wind down both ways and cross in diamonds."""
    x, y, z = RING
    steps, count = 5, 10
    for way in (-1, 1):
        for i in range(count):
            path = []
            for s in range(steps + 1):
                t = s / steps
                r = lerp(REACH - 0.1, 1.75, t ** 0.75)
                a = (i + way * s / 2) * TAU / count
                path.append((x + r * cos(a), y + r * sin(a), z - 0.15 - 3.75 * t))
            k.tube(path, 0.27, ink, 3)


def wall_hoop(name, wood, joints, streak, flecks, face, pattern, edge, ring, cord):
    def build():
        k, f = Plan("hoop"), Finish(name)
        panel = f.new("planks.paint", wood, 0.62, bevel=0, custom=planks(joints, streak, flecks))
        k.block((-12, 0.01, 0), (12, PANEL, 19.98), panel)
        side = f.dark("side", 0x17181C, bevel=0)
        front = f.new("board.paint", face, 0.4, bevel=0, custom=pattern)
        strip = f.paint("edge", edge, bevel=0)
        (x, X), y = BOARD, 1.25
        k.block((x, PANEL, LOW), (X, y - 0.2, HIGH), side)
        k.block((x, y - 0.2, LOW), (x + 0.9, y, HIGH), strip)
        k.block((x + 0.9, y - 0.2, LOW), (X, y, HIGH), front)
        metal, white = f.new("ring.trim", ring, 0.4, 0.3), f.new("net.suit", cord, 0.85, bevel=0)
        a, b, c = RING
        back = b - REACH
        k.block((a - 1.5, y, c - 0.75), (a + 1.5, y + 0.3, c + 0.6), metal)
        k.block((a - 0.9, y + 0.3, c - 0.2), (a + 0.9, back + 0.35, c + 0.15), metal)
        with k.at(RING):
            k.ring(REACH, WIRE, metal, 24, 6)
        net(k, white)
        k.done(512, sharp=62)
    return build


SOFT = [(x, 0.5, 0x9C6038, 0.85) for x in (6.5, 13.5, 19.5)]
SHARP = [joint for x in (1.5, 6.5, 13.5, 19.5) for joint in ((x, 0.6, 0x6E4E30, 0.95), (x + 1.1, 0.4, 0xE8D488, 0.7))]
TAN, KNOTS = ((0xC7928A, 0.3), (0xB58A5C, 0.35)), ((0xB47848, 0.12),)
GUESSES = ["underside", "sides of the board"]
MODELS = {name: entry(wall_hoop(name, *look), tag, *GUESSES) for name, tag, *look in (
    ("basketball-hoop-target", "15R40", 0xCFAA6A, SHARP, 0xE0B87A, TAN, 0xA2008A, ball, 0xF3AA55, 0x7A8E86, 0xB8BCB8),
    ("basketball-hoop-flecked", "10R36", 0xBE9858, SOFT, 0xD2AA68, TAN, 0xA2008A, confetti, 0x456DCF, 0x6D8271, 0xEFEFEF),
    ("basketball-hoop-ring", "03R35", 0xCFAA5D, SOFT, 0xC79F55, KNOTS, 0x041CBA, hoop, 0x4D8ADB, 0x418A71, 0xEFEFEF),
    ("basketball-hoop-swirl", "05R20", 0xCFAA5D, SOFT, 0xC79F55, KNOTS, 0x041CBA, swirl, 0x2861D3, 0x418A71, 0xEFEFEF),
)}

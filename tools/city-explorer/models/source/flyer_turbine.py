"""The loose turbine of the flyer factory. Sprite 25F3 shows it on its nozzle, 25F2
on its side, and one shape fits the outline of both: 28.9 units long and 7.6 in
radius. The map stands it up or lays it down, so there is one file. It is the engine
of 30F100 too, whose light model has neither the clamps nor the gearbox.

The mouth is up and the gearbox is on +x."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

SIDES = 20
LONG = 28.9
STEP = 1 / TALL  # heights below are true lengths, like the radii
CORE = 6.5


def around(n):
    """The turn round the engine from 0 to 1, and the height."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    return n.math("ADD", n.math("DIVIDE", n.math("ARCTAN2", x[1], x[0]), TAU), 0.5), x[2]


def works(n, c, r):
    """Machinery: small boxes and pipes of several metals between black gaps."""
    turn, z = around(n)
    a, b = n.math("MULTIPLY", turn, 14.0), n.math("MULTIPLY", z, 0.62)
    cell = n.new("CombineXYZ", {0: n.math("FLOOR", a), 1: n.math("FLOOR", b), 2: 0.0}).outputs[0]
    pick = n.new("TexWhiteNoise", {"Vector": cell}).outputs["Value"]
    for low, color in ((0.40, 0x2C2828), (0.62, 0x414446), (0.74, 0x40200F), (0.86, 0x6C7072)):
        c = n.mix(n.math("GREATER_THAN", pick, low), c, rgb(color))
    solid = 1.0
    for v in (a, b):
        edge = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
        solid = n.math("MULTIPLY", solid, n.math("SUBTRACT", 1.0, n.ramp(edge, 0.34, 0.45)))
    return n.mix(solid, rgb(0x0C0C0D), c), r, (solid, 0.35)


def sooty(tint, streak):
    """Bare metal with soot that runs along the engine."""
    def paint(n, c, r):
        s = n.noise(1.0, 4, n.scaled((0.9, 0.9, 0.10)), 0.6)
        c = n.mix(n.ramp(n.noise(0.35, 3), 0.35, 0.68), c, rgb(tint))
        k = n.math("MULTIPLY", n.ramp(s, 0.42, 0.72), streak)
        return n.mix(k, c, rgb(0x141416)), n.math("ADD", r, n.math("MULTIPLY", k, 0.25)), (s, 0.02)
    return paint


def fan(n, c, r):
    """Blades on the disc at the bottom of the mouth."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x[0], x[0]), n.math("MULTIPLY", x[1], x[1])))
    turn, _ = around(n)
    lit = n.math("FRACT", n.math("ADD", n.math("MULTIPLY", turn, 16.0), n.math("MULTIPLY", far, 0.12)))
    return n.mix(n.math("MULTIPLY", lit, n.ramp(far, 1.2, 2.4)), c, rgb(0x5C6064)), r, (lit, 0.3)


def turbine():
    k, f = Plan("turbine"), Finish("flyer-turbine")
    lip = f.new("lip.trim", 0x6C7A98, 0.5, 0.45, grime=(0x26282E, 0.5))
    cowl = f.new("cowl.plate", 0x393A3C, 0.6, 0.3, custom=sooty(0x384856, 0.6), wear=(0x707882, 0.5))
    clamp = f.new("clamp.trim", 0x5C6168, 0.55, 0.4, grime=(0x1C1C1E, 0.6), wear=(0xA0A8B2, 0.5))
    tail = f.new("tail.plate", 0x2C2E2E, 0.65, 0.25, custom=sooty(0x2A2828, 0.8), wear=(0x5E6262, 0.5))
    core = f.new("core.plate", 0x1A1A1B, 0.6, 0.3, bevel=0, custom=works)
    black = f.dark("box", 0x1B1C1E, 0.5, wear=(0x55595C, 0.5))
    inner = f.new("inner.dark", 0x2A2F2F, 0.65, 0.2, bevel=0, custom=sooty(0x1C2020, 0.6))
    blade = f.new("blade.dark", 0x101112, 0.5, 0.4, bevel=0, custom=fan)
    pipe, rust = f.steel("pipe", 0x6E7478, 0.4, 0.7), f.new("rust.paint", 0x44200F, 0.65, 0.2)

    # A band looks outward when its profile climbs, so these are turned round.
    turn = lambda profile, ink, sides=SIDES: k.lathe([(r, z * STEP) for r, z in reversed(profile)], ink, sides=sides)
    # From the hub of the fan out of the mouth, over the lip and down to the nozzle.
    turn([(0, 21.4), (1.5, 20.2)], black, 10)
    turn([(1.5, 20.2), (5.7, 20.2)], blade)
    turn([(5.7, 20.2), (6.6, 28)], inner)
    turn([(6.6, 28), (6.9, 28.8), (7.2, LONG), (7.5, 28.6), (7.6, 27.9)], lip)
    turn([(7.6, 27.9), (7.6, 24.2), (7.2, 23.7), (CORE, 23.7)], cowl)
    turn([(CORE, 23.7), (CORE, 11)], core)
    turn([(CORE, 22.4), (7.05, 22.2), (7.05, 21.4), (CORE, 21.2)], rust)
    turn([(CORE, 21.2), (7.5, 21), (7.6, 20.6), (7.6, 19.9), (7.4, 19.5), (CORE, 19.4)], clamp)
    turn([(CORE, 13.6), (7.35, 13.4), (7.45, 13), (7.45, 11.6), (7.2, 11.2)], clamp)
    turn([(7.2, 11.2), (7.0, 8.2)], tail)
    turn([(7.0, 8.2), (6.75, 8.0), (5.6, 0.5), (5.3, 0), (4.7, 0), (4.5, 1)], tail)
    turn([(4.5, 1), (0, 3)], inner)

    # Pipes and boxes on the core stand between the clamps.
    at = lambda r, deg, z: (r * cos(math.radians(deg)), r * sin(math.radians(deg)), z * STEP)
    for deg in (52, 84, 140, 171, 214, 262, 301):
        k.tube([at(7.0, deg, z) for z in (13.2, 19.8)], 0.42, pipe if deg % 2 else rust, 5, caps=False)
    for deg, low, high in ((68, 14.6, 18.2), (112, 15.4, 18.8), (190, 14.4, 17.6), (238, 15, 18.6), (282, 14.4, 17.4), (322, 15.2, 18.6)):
        with k.at((0, 0, 0), deg):
            k.block((6, -1.3, low * STEP), (7.35, 1.3, high * STEP), black)
    for deg in (60, 150, 240, 330):
        k.tube([at(7.0, deg, 24), at(7.25, deg + 7, 22.8), at(7.2, deg + 16, 21)], 0.4, pipe, 5, caps=False)

    # The gearbox on the flank, fed from the cowl, and the bent pipe under it.
    k.block((6, -2.9, 13.6 * STEP), (9.4, 2.9, 21.8 * STEP), black)
    k.block((9.3, -1.9, 15 * STEP), (9.75, 1.9, 20.4 * STEP), tail)
    k.tube([(7.2, 0, 25.6 * STEP), (8.4, 0, 24.6 * STEP), (8.5, 0, 21.6 * STEP)], 0.6, pipe, 6)
    k.tube([(8.6, 0, 14 * STEP), (9.6, 0, 12.6 * STEP), (10, 0, 10.6 * STEP), (9.6, 0, 8.4 * STEP), (8.4, 0, 6.8 * STEP), (6.2, 0, 6 * STEP)], 0.5, pipe, 6)
    k.done()


MODELS = {"flyer-turbine": entry(turbine, "25F2 25F3", "fan", "nozzle", "side away from the camera")}

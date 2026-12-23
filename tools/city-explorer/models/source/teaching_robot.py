"""The school's teaching robot: a screen for a face, sitting on a desk."""

from small_room_parts import *


def robot():
    look = Look("teaching-robot")
    wood = lacquer(look, "box.paint", 0x3C241A, 0.5, custom=grain(0x28160F, 0))
    front = lacquer(look, "front.paint", 0x84857A, 0.5)
    inset = lacquer(look, "inset.paint", 0x868C5A, 0.5)
    shell = lacquer(look, "shell.paint", 0x359C8C, 0.32, bevel=0.25)
    seal = look.new("seal.dark", 0x15504E, 0.45, 0.0, bevel=0.08)
    screen = look.new("screen.visor", 0x62626E, 0.35, 0.0, bevel=0)
    brow = look.new("brow.trim", 0xA9A9AC, 0.35, 0.1, bevel=0.08)
    eye = look.new("eye.visor", 0x15130F, 0.08, 0.0, bevel=0)

    m = Mesh("robot")
    # A wooden plinth with a knee hole and two painted fronts.
    m.box((-10.2, -3.4, 0), (10.2, 6.0, 9.9), wood, 0.15)
    m.box((-10.4, -6.2, 9.8), (10.4, 6.2, 11.0), wood, 0.25)
    for lo, hi in ((-10.2, -5.2), (4.6, 10.2)):
        m.box((lo, -5.7, 0), (hi, -3.2, 9.9), wood, 0.15)
        m.box((lo, -6.0, 0), (hi, -5.6, 9.9), front, 0.12)
        m.box((lo + 0.9, -6.18, 2.0), (hi - 0.9, -5.9, 8.4), inset, 0.12)

    with moved(m, (-0.3, -0.4, 0), (14, "Z")):
        ring = lambda w, y, back, z: [(-w, y, z), (w, y, z), (w, back, z), (-w, back, z)]
        stack(m, shell, [ring(8.4, -6.4, 5.8, 11.0), ring(8.4, -6.4, 5.8, 12.6), ring(5.1, -0.05, 4.2, 21.8)], 0.55)
        # The face lies on the slope: x across, y up it and z out of it.
        rise, run = 21.8 - 12.6, 6.35
        long = math.hypot(rise, run)
        with moved(m, (0, -6.4 + run / 2, (12.6 + 21.8) / 2), (math.degrees(math.atan2(rise, run)), "X")):
            half = lambda v: 6.75 - 3.3 * (v / long)
            low, high = -long / 2 + 0.95, long / 2 - 0.95
            trap = lambda a, b, i: [(-half(a) + 0.95 + i, a), (half(a) - 0.95 - i, a), (half(b) - 0.95 - i, b), (-half(b) + 0.95 + i, b)]
            surround(m, seal, trap(low, high, 0), trap(low + 0.4, high - 0.4, 0.4), 0.32, 0.08)
            mid = high - 3.1
            m.prism(trap(low + 0.3, mid, 0.3), -0.2, 0.14, screen, axis="z", bevel=0)
            m.prism(trap(mid, high - 0.3, 0.3), -0.2, 0.3, brow, axis="z", bevel=0.1)
            for x in (-2.15, 2.15):
                at = (x, (mid + high - 0.3) / 2, 0)
                m.lathe([(0.2, 1.1), (0.5, 1.1), (0.58, 1.0), (0.58, 0.8), (0.4, 0.78)], seal, axis="z", at=at, sides=16, caps=False, flow=1)
                m.lathe([(0.1, 0.82), (0.42, 0.8), (0.6, 0.55), (0.68, 0.2)], eye, axis="z", at=at, sides=12)

    for x in (-2.6, 1.4):
        leg = lambda t: curve([(0, 0.85), (0.3, 0.72), (0.52, 0.95), (0.72, 0.68), (1, 0.8)], t)[0]
        path = [(x, -4.6, 12.2), (x, -5.2, 9.8), (x, -5.45, 8.2), (x, -5.5, 6.8), (x, -5.4, 5.2), (x, -5.2, 3.6), (x, -5.0, 1.6)]
        m.tube(path, leg, shell, sides=10)
        rings = []
        for y, w, h in ((-3.9, 0.5, 0.75), (-4.3, 0.9, 1.05), (-5.4, 1.1, 1.15), (-6.7, 1.3, 1.0), (-7.8, 1.15, 0.8), (-8.3, 0.7, 0.5)):
            rings.append([(x + w * cos(a), y, h * (1 + max(-0.92, sin(a)))) for a in [i * TAU / 10 for i in range(10)]])
        loft(m, shell, rings)
    finish(m)

MODELS = {"teaching-robot": entry(robot, ["04F15"], "back", "right side of the box", "underside")}

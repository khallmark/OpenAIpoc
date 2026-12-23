"""Red seat cushions with gilt ends, on the Senate's marble steps and in piles.

A step is part of its sprite, so three models bring their own block of marble.
The sprites show the plain gold cloth behind on the cushion that leans.
"""

from small_room_parts import *

THICK = 2.65


def cushion(m, red, gilt, cloth, sides=12):
    """Lies on z = 0 and is 14 long, with a gilt roll at each end."""
    ends = [(-7, 0.8, 0.35), (-6.7, 0.95, 0.85), (-5.8, 1, 1), (-4.75, 0.97, 0.84), (-4.3, 0.98, 0.98)]
    stations = ends + [(-x, w, h) for x, w, h in ends[::-1]]
    square = lambda v: math.copysign(abs(v) ** 0.55, v)
    rows = []
    for x, wide, high in stations:
        rows.append([(x, 6.6 * wide * square(cos(a)), 1.55 + 1.55 * high * square(sin(a))) for a in [(i + 0.5) * TAU / sides for i in range(sides)]])
    ids = [[m.v(p) for p in r] for r in rows]
    for b, (p, q) in enumerate(zip(ids, ids[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            mat = gilt if b < 3 or b > 5 else cloth if sin((i + 1) * TAU / sides) < -0.7 else red
            m.f((p[i], p[j], q[j], q[i]), mat)
    m.cap(ids[0], gilt, flip=True)
    m.cap(ids[-1], gilt)


def fabrics(name):
    look = Look(name)
    return look, (look.new("seat.suit", 0x9C1A10, 0.7, bevel=0), look.new("roll.suit", 0xC49A52, 0.55, bevel=0), look.new("cloth.suit", 0x9E5C2C, 0.7, bevel=0))


def mottled(n, c, r):
    """Mauve marble with grey patches, like the steps beside it."""
    return n.mix(n.ramp(n.noise(0.24, 3, distort=0.6), 0.5, 0.55), c, rgb(0x848382)), r, None


def step(name, height, x, y, turn):
    def build():
        look, cloth = fabrics(name)
        # The colors match the neighboring steps as the maps light them: every
        # step has two pale sides and two dark ones.
        top = look.new("top.plate", 0x8D828B, 0.7, custom=mottled, bevel=0)
        pale = look.new("pale.plate", 0x8B8680, 0.7, bevel=0)
        dark = look.new("side.plate", 0x504F4E, 0.7, bevel=0)
        m = Mesh("step")
        block = height * TALL
        ring = [(-12, -12), (12, -12), (12, 12), (-12, 12)]
        low, high = [[m.v((a, b, z)) for a, b in ring] for z in (0, block)]
        m.f(low[::-1], dark, False)
        m.f(high, top, False)
        for i, mat in enumerate((pale, dark, pale, dark)):
            j = (i + 1) % 4
            m.f((low[i], low[j], high[j], high[i]), mat, False)
        with moved(m, (x, -y, block - 0.02), (-turn, "Z")):
            cushion(m, *cloth)
        finish(m)
    return build


LOW = [(1, .8, -45), (.8, .7, -10), (1.1, .6, -24), (1, .8, -14), (1.2, .7, -8)]
HIGH = [(1.8, -1.8, -8), (1.6, -1.5, -13), (1.9, -1.7, -7), (1.6, -1.8, -15), (1.8, -1.5, -9), (1.5, -1.7, -17), (1.7, -1.8, -12)]


def pile(name, stack_, leaning):
    def build():
        _, cloth = fabrics(name)
        m = Mesh("pile")
        for i, (x, y, turn) in enumerate(stack_):
            with moved(m, (x, -y, i * THICK), (-turn, "Z")):
                cushion(m, *cloth, sides=10)
        if leaning:
            # One more leans on the pile with its plain side out.
            with moved(m, (3.2, -8.7, 0.1), (10, "Z"), (68, "X"), (0, 6.6, 0)):
                with moved(m, (0, 0, 3.1), (180, "Y")):
                    cushion(m, *cloth, sides=10)
        finish(m)
    return build


MODELS = {
    "senate-cushion-high-step": entry(step("senate-cushion-high-step", 15, -1.5, -1, 0), ["01F40"], "underside"),
    "senate-cushion-middle-step": entry(step("senate-cushion-middle-step", 11, .3, 1.3, -24), ["01F41"], "underside"),
    "senate-cushion-low-step": entry(step("senate-cushion-low-step", 7, 1.8, 1.8, -9), ["01F42"], "underside"),
    "senate-cushion-pile": entry(pile("senate-cushion-pile", LOW, False), ["01F59"], "back"),
    "senate-cushion-tall-pile": entry(pile("senate-cushion-tall-pile", HIGH, True), ["01F60"], "back"),
}

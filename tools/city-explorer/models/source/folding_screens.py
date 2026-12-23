"""Hinged room screens with two broad leaves or three narrow ones.

They reach from the floor to the storey above, because some are stacked. The
wooden ones are black behind: two sprites show that side.
"""

from small_room_parts import *

H = 32.6
TWO = [(-10.86, -2.9), (0, 2.9), (10.86, -2.9)], (0.31, 0.75)
THREE = [(-11.49, -1.95), (-3.83, 1.95), (3.83, -1.95), (11.49, 1.95)], (0.32, 0.68)


def leaf(m, length, share, frame, back, panel, behind):
    """One leaf along +X; its front is at -Y."""
    a, b, t, c = 0.42, length - 0.42, 0.42, 0.1
    rect = lambda i, y, lo=a, hi=b, z=0.0, Z=H: [(lo + i, y, z + i), (hi - i, y, z + i), (hi - i, y, Z - i), (lo + i, y, Z - i)]
    lo, hi, z, Z = share[0] * length, share[1] * length, 7.2, 28.7
    hole = lambda i, y: rect(i, y, lo, hi, z, Z)
    loops = [rect(0, c - t), rect(c, -t), hole(-0.12, -t), hole(0.1, -0.1), hole(0.1, 0.1), hole(-0.12, t), rect(c, t), rect(0, t - c)]
    for k, (p, q) in enumerate(zip(loops, loops[1:] + loops[:1])):
        for i in range(4):
            j = (i + 1) % 4
            m.f([m.v(p[i]), m.v(p[j]), m.v(q[j]), m.v(q[i])], frame if k < 3 or k == 7 else back, False)
    for y, mat, way in ((-0.12, panel, 1), (0.12, behind, -1)):
        m.f([m.v(p) for p in hole(0, y)][::way], mat, False)


def screen(name, shape, frame, panel, middle=None, back=None, behind=None, hinge=0x8A8A8A, wood=None):
    def build():
        look = Look(name)
        more = dict(custom=grain(wood, 2)) if wood else {}
        front = lacquer(look, "frame.paint", frame, 0.42, **more)
        rear = front if back is None else lacquer(look, "back.paint", back, 0.42)
        cloth = look.new("panel.suit", panel, 0.75, bevel=0)
        centre = cloth if middle is None else look.new("middle.suit", middle, 0.75, bevel=0)
        lining = cloth if behind is None else look.new("lining.suit", behind, 0.75, bevel=0)
        post = look.new("hinge.trim", hinge, 0.5, bevel=0)
        path, share = shape
        m = Mesh("screen")
        for i, ((x, y), (X, Y)) in enumerate(zip(path, path[1:])):
            fill = centre if len(path) == 4 and i == 1 else cloth
            with moved(m, (x, y, 0), (math.degrees(math.atan2(Y - y, X - x)), "Z")):
                leaf(m, math.hypot(X - x, Y - y), share, front, rear, fill, fill if behind is None else lining)
        for x, y in path[1:-1]:
            m.lathe([(0, 0.5), (H, 0.5)], post, axis="z", at=(x, y, 0), sides=6)
        finish(m)
    return build


SAME = "back: repeats the front"
MODELS = {
    "folding-screen-lilac": entry(screen("folding-screen-lilac", THREE, 0x848AAA, 0xAC9072), ["03F238"], SAME),
    "folding-screen-grey": entry(screen("folding-screen-grey", THREE, 0x8A8A98, 0xBA9669), ["15F241"], SAME),
    "folding-screen-teal": entry(screen("folding-screen-teal", THREE, 0x8A9AA2, 0x44958A, 0x4D8ADB), ["15F242"], SAME),
    "folding-screen-oak": entry(screen("folding-screen-oak", THREE, 0x6B5843, 0x74746F, back=0x181818, behind=0x1C2828, hinge=0x4D4138, wood=0x4D4030), ["06F153", "06F154"]),
    "folding-screen-walnut": entry(screen("folding-screen-walnut", THREE, 0x5C5148, 0x62666A, back=0x181818, behind=0x185151, hinge=0x4D4138, wood=0x423932), ["15F243", "15F244"]),
    "folding-screen-blue": entry(screen("folding-screen-blue", TWO, 0x82828E, 0x344171), ["15F240"], SAME),
    "folding-screen-black": entry(screen("folding-screen-black", TWO, 0x1C1B19, 0x3E4136, hinge=0x303028), ["06F148"], SAME),
    "folding-screen-black-tan": entry(screen("folding-screen-black-tan", TWO, 0x1C1B19, 0x6D6155, hinge=0x303028), ["06F147", "06F155"], SAME),
    "folding-screen-black-rose": entry(screen("folding-screen-black-rose", TWO, 0x1C1C1E, 0x6D5551, hinge=0x283030), ["15F245", "15F237"], SAME),
}

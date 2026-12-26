"""Two polished black sculptures from the People Tubes, one crooked figure and a
pair that bend together. 35F87 and 35F88 repeat 06F49 and 06F50 down to the
pose; only the plinths differ. Limbs lie across the diagonal the art looks
along: (right, down, nearer, radius) in sprite pixels."""

from flesh_parts import *
from sculpture_parts import *
from statue_parts import *

ROOT2 = math.sqrt(2)
CROOK = [(-2, -3.4, 0, 3.6), (-3, -7, 0, 5), (-0.8, -12.5, 0, 3.4), (-1.2, -17, 0, 3), (1.5, -22, -1, 3.7), (4, -25.5, -1, 4.6), (-1, -29, 0, 5.3), (-5, -27.3, 0.5, 3.8), (-8.5, -25.5, 1, 4.8)]
LOVERS = [(-4, -3.5, 1, 3.4), (-7, -9, 2, 5.8), (-8, -15.5, 2, 6.3), (-7.8, -22, 1, 4.4), (-6.3, -27, 0, 2.9), (-5.7, -31.5, 0, 3.4), (-5.5, -36.5, 0, 4.9), (-1.6, -38.8, -1, 3.1), (1.6, -34.5, -1, 2.8),
          (3, -28.5, -1, 3.6), (3.4, -22, 0, 4.8), (0.5, -13.5, 1, 4.8), (-2, -7, 1, 3.8), (-3.6, -3.5, 1, 3.2)]


def sculpture(R, plinth, limb, size, at):
    def build():
        black = black_polish(f"{R}.figure.trim")
        base = stone(f"{R}.plinth.plate", 0x2E3A30, 0x181C18, 0.3)
        m = Prop()
        x, y, h = plinth
        with m.at((at[0] - 12, at[1] - 12, 0), size=size):
            m.box((-x + 0.4, -y + 0.4, 0), (x - 0.4, y - 0.4, 0.5), base, 0.05)
            m.box((-x, -y, 0.4), (x, y, h * T), base, 0.4)
            keys = [(i, right / ROOT2, near, (near / ROOT2 - down) / 2 * T, r / ROOT2) for i, (right, down, near, r) in enumerate(limb)]
            line = [curve(keys, i / 6) for i in range((len(limb) - 1) * 6 + 1)]
            body = Flesh(0.35)
            body.limb([p[:3] for p in line], [p[3] for p in line], "figure")
            with m.at(turn=-45):
                body.skin(m, black, 0.3, 1300)
        finish(m, angle=60)
    return build


USES = ["statue_parts.py", "sculpture_parts.py", "flesh_parts.py", "creature_parts.py"]
MODELS = {
    "gallery-crook": prop(sculpture("gallery-crook", (5.3, 5.3, 2.5), CROOK, 1, (12, 13)), ["35F87"], ["back"]),
    "gallery-lovers": prop(sculpture("gallery-lovers", (7.6, 7.6, 2.8), LOVERS, 0.86, (12.9, 14.9)), ["35F88"], ["back"]),
}

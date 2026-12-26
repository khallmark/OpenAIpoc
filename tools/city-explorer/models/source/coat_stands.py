"""A turned wooden coat stand: four splayed feet, an umbrella ring and six hooks.

Sprites 06F4, 07F26 and 36F3. It looks the same from every side; the feet point
along x and y, and the maps turn it by 45 degrees."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The post from the floor up: radius, height, and whether the band that ends
# there is a dark hub.
POST = ((0, 2.05, 0), (1.2, 2.15, 0), (1.5, 2.5, 0), (1.56, 2.85, 1), (1.5, 3.3, 1), (1.56, 3.75, 1), (1.48, 4.05, 1), (1.2, 4.4, 0),
        (1.12, 4.8, 0), (1.1, 8.3, 0), (1.2, 8.6, 0), (1.38, 8.85, 0), (1.42, 9.15, 1), (1.38, 9.45, 1), (1.2, 9.7, 1), (1.1, 9.9, 0),
        (1.08, 12.8, 0), (1.18, 13.15, 0), (1.38, 13.45, 0), (1.42, 13.8, 1), (1.34, 14.2, 1), (0.98, 14.45, 1), (0.78, 14.7, 0),
        (0.94, 14.95, 0), (0.96, 15.2, 0), (0.7, 15.5, 0), (0, 15.7, 0))


def arms(k, count, turn, path, radius, ink, sides=5):
    for i in range(count):
        a = (i + turn) * TAU / count
        k.tube([(r * cos(a), r * sin(a), z) for r, z in path], radius, ink, sides)


def stand(name):
    def build():
        k, f = Plan("stand"), Finish(name, bevel=0.06)
        wood, hub, brass = f.wood("post", 0x9A7450, "z", 0.45), f.wood("hub", 0x7A5C3C, "z", 0.4), f.brass("shoe")
        k.lathe([(r, z) for r, z, _ in POST], lambda band: hub if POST[band + 1][2] else wood, sides=8)
        # Splayed feet shod with brass.
        arms(k, 4, 0, [(0.7, 3.7), (1.6, 3.5), (2.5, 2.95), (3.5, 2.05), (4.5, 1.15), (5.3, 0.56), (5.9, 0.36), (6.35, 0.32)],
             [0.66, 0.68, 0.68, 0.64, 0.6, 0.56, 0.5, 0.46], wood)
        arms(k, 4, 0, [(6.25, 0.33), (6.4, 0.33), (6.62, 0.33), (6.7, 0.33)], [0.48, 0.52, 0.5, 0.3], brass)
        # Each hook dips from the post, fans outward and curls over to a knob.
        arms(k, 6, 0.25, [(0.7, 13.7), (1.6, 13.72), (2.4, 14.0), (3.4, 14.8), (4.3, 15.6), (5.0, 16.4), (5.6, 16.95), (6.15, 17.0), (6.45, 16.95)],
             [0.54, 0.52, 0.52, 0.5, 0.48, 0.46, 0.46, 0.56, 0.3], wood)
        # Four spokes hold the umbrella ring, with a collar at each joint.
        arms(k, 4, 0, [(0.6, 9.15), (4.5, 9.15)], 0.36, hub, 4)
        arms(k, 4, 0, [(4.0, 9.15), (4.12, 9.15), (4.38, 9.15), (4.5, 9.15)], [0.32, 0.48, 0.48, 0.32], hub, 4)
        with k.at((0, 0, 9.15)):
            k.ring(4.75, 0.5, wood, 20, 6)
        k.done(256, occlusion=2.0, sharp=75, margin=4)
    return build


MODELS = {"coat-stand": entry(stand("coat-stand"), "06F4 07F26 36F3", "underside")}

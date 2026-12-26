"""Shared parts of the fittings on the right-hand walls of the X-COM base maps.

A point is (along the wall, out from its face, height), with 24 units to a tile and
20 to a floor. The wall keeps its own paint, so every shape covers what it stands
for. The original angle shows a point that stands d out from the wall d further
left and d / 2 lower. Shapes that run on into the next tile end flat at its edge."""

from base_equipment_parts import *
from base_equipment_parts import coats as plain_coats
from tabletop_parts import inset

NEEDS = ["base_equipment_parts.py", "base_wall_parts.py", "tabletop_parts.py"]
L, R, TOP = 0.001, 23.999, 19.999  # the edges of a tile, a hair inside


def stone(n, c, r):
    """Pale cast stone with gray, blue and sandy blotches."""
    blotch, fine = n.noise(0.55, 3), n.noise(2.6, 3)
    c = n.mix(n.math("MULTIPLY", n.ramp(blotch, 0.52, 0.66), 0.75), c, rgb(0xBAB7A4))
    c = n.mix(n.math("MULTIPLY", n.ramp(blotch, 0.48, 0.36), 0.7), c, rgb(0x8B9698))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.5, 0.7), 0.4), c, rgb(0x72736E))
    return c, r, (fine, 0.05)


class Wall(Canvas):
    def panel(self, outline, out, ink, foot=0.0, ease=0.3, side=None):
        """A convex plate of (along, height) points with eased front edges. An edge
        on the border of the tile stays square, so that it meets its neighbour."""
        pts = [(a, h * TALL) for a, h in outline]
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        on = lambda p, q: any(abs(p[i] - e) < 0.01 and abs(q[i] - e) < 0.01 for i, e in ((0, L), (0, R), (1, 0), (1, TOP * TALL)))
        joints = [i for i, p in enumerate(pts) if on(p, pts[(i + 1) % len(pts)])]
        ease = min(ease, (out - foot) * 0.4)
        front = inset(pts, ease, joints)
        ring = lambda ps, d: [(a, d, h / TALL) for a, h in ps]
        self.loft([ring(pts, foot), ring(pts, out - ease), ring(front, out)],
                  (lambda band, j: side if band == 0 and j >= 0 else ink) if side else ink)

    def bar(self, a, A, h, H, out, ink, **more):
        self.panel([(a, h), (A, h), (A, H), (a, H)], out, ink, **more)


def fitting(covers, draw, look, size=256, guesses=(), bevel=0.0):
    """One model: draw(wall) with the inks of `look`, which are those of coats() or a
    (slot, color, function) for a surface of its own."""
    def make(model):
        def build():
            plain_coats(model, {k: v for k, v in look.items() if not callable(v[2])}, bevel)
            for ink, (slot, color, finish) in look.items():
                if callable(finish):
                    material(f"{model}.{ink}.{slot}", color, 0.78, bevel=bevel, grime=(tint(color, -0.6), 0.45), grime_size=1.4, custom=finish)
            # What glows has no picture, so it is a part of its own.
            solid, light = Wall(model), Wall(f"{model}-light")
            draw(solid, light)
            for k in (solid, light):
                k.slots = [f"{model}.{ink}.{look[ink][0]}" for ink in k.slots]
            bake([solid.object()], size, occlusion=2.6, margin=4)
            if light.faces:
                for name in light.slots:
                    publish(bpy.data.materials[name], PAINT[name], {})
                light.object()
        return build
    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers.split(), **({"inferred": list(guesses)} if guesses else {})}

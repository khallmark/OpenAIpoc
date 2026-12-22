"""Shared body building for the large aliens that walk on two legs: one loft
for limbs and trunks, open tubes, mirrored bones and a beaded hide."""

from kit import *


def pebbled(name, base, blot, crown, flush, net, rough=0.42, cell=1.6, height=(20, 40), mesh=0.16, thin=0.05, patchy=(0.46, 0.60), grime=(0x1E0D18, 0.8), bump=0.5, sockets=()):
    """Beaded hide with a net of raised cords. The colours are sRGB: the hide,
    its blotches, its lit upper side, where mask is 1, and the cords. sockets
    lists [(centre, radius), ...] of dark hollows with a raised rim."""

    def paint(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        bead, fine = n.cells(cell), n.cells(cell * 2.3)
        c = n.mix(n.math("MULTIPLY", n.ramp(z, *height), 0.55), c, rgb(crown))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.24, 6, rough=0.62, distort=0.5), 0.40, 0.66), 0.75), c, rgb(blot))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.3, 5, rough=0.7), 0.46, 0.68), 0.4), c, rgb(crown))
        # Thin the cords out, so they branch and stop instead of tiling.
        warp = n.new("TexNoise", {"Vector": n.pos, "Scale": 0.33, "Detail": 3}).outputs[1]
        bent = n.new("VectorMath", {0: warp, 1: (4.2, 4.2, 4.2), 2: n.pos}, operation="MULTIPLY_ADD").outputs[0]
        cord = n.math("SUBTRACT", 1.0, n.ramp(n.cells(mesh, "DISTANCE_TO_EDGE", bent), thin * 0.25, thin))
        cord = n.math("MULTIPLY", cord, n.ramp(n.noise(0.19, 3), *patchy))
        c = n.mix(n.math("MULTIPLY", n.ramp(bead, 0.36, 0.78), 0.8), c, n.mix(1.0, c, (0.24, 0.15, 0.19), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.ramp(bead, 0.3, 0.05), 0.35), c, rgb(crown))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.8, 4), 0.5), 0.5)), 0.15, 0.85), 0.9), c, rgb(flush))
        c = n.mix(n.math("MULTIPLY", cord, 0.85), c, rgb(net))
        for at, size in sockets:
            far = n.math("DIVIDE", n.new("VectorMath", {0: n.pos, 1: tuple(at)}, operation="DISTANCE").outputs[1], size)
            far = n.math("ADD", far, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 0.35))
            c = n.mix(n.math("MULTIPLY", n.ramp(far, 1.5, 1.0), 0.75), c, rgb(net))
            c = n.mix(n.ramp(far, 0.95, 0.6), c, rgb(0x12060F))
        up = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, bead), 0.55), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, fine), 0.2))
        return c, n.math("ADD", r, n.math("MULTIPLY", bead, 0.18)), (n.math("ADD", up, n.math("MULTIPLY", cord, 0.9)), bump)
    material(name, base, rough, 0.0, custom=paint, grime=grime, bevel=0, grime_size=2.4)


def both(bones):
    """Copy every bone that ends in _l to the right side."""
    flip = lambda p: (-p[0], *p[1:])
    out = {}
    for name, (parent, head, tail) in bones.items():
        out[name] = (parent, head, tail)
        if name.endswith("_l"):
            out[name[:-1] + "r"] = (parent[:-1] + "r" if parent.endswith("_l") else parent, flip(head), flip(tail))
    return out


class Beast(Mesh):
    """A mesh whose left side can be repeated on the right."""

    side = "l"

    def on(self, side):
        self.side, self.mirror = side, side == "r"
        self.xf = Matrix.Scale(-1, 4, (1, 0, 0)) if self.mirror else Matrix()
        return self

    def named(self, bone):
        return bone[:-1] + self.side if bone.endswith("_l") else bone

    def skin(self, keys, power=2.0):
        """Surface through [(x, y, z, half width, half depth, bone), ...].

        fn(t, turn, size, back) gives a point and its weight. t counts keys;
        turn is radians from the left towards the front of a standing trunk.
        Width runs across the body, depth is square to it and to the path."""
        shape = [(k, *key[:5]) for k, key in enumerate(keys)]
        end = len(keys) - 1

        def fn(t, turn, size=1.0, back=0.0, lift=0.0):
            x, y, z, w, h = curve(shape, t)
            d = (Vector(curve(shape, min(end, t + 0.3))[:3]) - Vector(curve(shape, max(0, t - 0.3))[:3])).normalized()
            across = (Vector((1, 0, 0)) - d * d.x).normalized()
            deep = across.cross(d)
            c, s = cos(turn), sin(turn)
            r = (abs(c) ** power + abs(s) ** power) ** (-1 / power) * size
            i = min(end - 1, int(t))
            a, b, k = self.named(keys[i][5]), self.named(keys[i + 1][5]), t - i
            weight = {a: 1 - k, b: k} if a != b and 0 < k < 1 else (b if k >= 1 else a)
            return Vector((x, y, z)) - d * back + across * c * (max(0.02, w) * r + lift) + deep * s * (max(0.02, h) * r + lift), weight
        return fn

    def loft(self, keys, mat, sides=20, step=3, power=2.0, bore=(), inner=None, mask=None):
        """Closed skin. bore continues the last ring inwards as
        [(distance back, size), ...] in the inner material and leaves an open
        mouth. mask may depend on the key."""
        fn, end = self.skin(keys, power), len(keys) - 1
        ring = lambda t, *more: [self.v(*fn(t, j * TAU / sides, *more), mask(t) if callable(mask) else mask) for j in range(sides)]
        rows = [ring(k / step) for k in range(end * step + 1)]
        hole = rows[-1:] + [ring(end, size, back) for back, size in bore]
        self.grid(rows, mat, wrap=True, flip=True)
        self.grid(hole, inner or mat, wrap=True, flip=True)
        self.cap(rows[0], mat, flip=False)
        self.cap(hole[-1], inner or mat if bore else mat, flip=True)
        return fn

    def vein(self, fn, path, r, mat, sides=5):
        """Raised cord on a skin, through [(t, degrees), ...], thinning out."""
        keyed = [(k, *p) for k, p in enumerate(path)]
        n = 4 * (len(path) - 1)
        spots = [fn(t, math.radians(a), lift=0.25 * r) for t, a in (curve(keyed, k / 4) for k in range(n + 1))]
        self.tube([p for p, _ in spots], lambda t: r * (1 - 0.7 * t), mat, sides, weight=lambda t: spots[round(t * n)][1])

    def pipe(self, a, b, r, mat, bone, sides=10, inner=None):
        """Short open tube with a rounded lip, such as a toe or a barrel."""
        a, b = Vector(a), Vector(b)
        self.loft([(*a, r * 0.95, r * 0.95, bone), (*a.lerp(b, 0.6), r * 0.92, r * 0.92, bone), (*a.lerp(b, 0.85), r, r, bone), (*b, r * 0.86, r * 0.86, bone)],
                  mat, sides, 1, bore=((0.05 * r, 0.62), (0.9 * r, 0.5)), inner=inner)

    def hose(self, points, r, mat, bones, sides=7):
        """Loose tube between two places. bones name its two ends."""
        keyed = [(k, *p) for k, p in enumerate(points)]
        n = 3 * (len(points) - 1)
        a, b = (self.named(x) for x in bones)
        self.tube([curve(keyed, k / 3) for k in range(n + 1)], r, mat, sides, weight=lambda t: {a: 1 - t, b: t} if a != b and 0 < t < 1 else (b if t >= 1 else a))

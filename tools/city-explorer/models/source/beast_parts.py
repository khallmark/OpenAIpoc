"""Shared body building for the large aliens that walk on two legs: one loft
for limbs and trunks, open tubes, mirrored bones and a creased hide."""

from kit import *
import numpy as np


def creases(n, stretch, size=1.0):
    """Lines where skin folds: (deep folds, fine lines). stretch scales them
    along each axis."""
    def ridge(scale, detail):
        wave = n.noise(scale / size, detail, n.scaled(stretch), 0.6, 0.5)
        return n.math("SUBTRACT", 1.0, n.math("ABSOLUTE", n.math("SUBTRACT", n.math("MULTIPLY", wave, 2.0), 1.0)))
    return n.ramp(ridge(0.7, 3), 0.88, 1.0), n.ramp(ridge(2.6, 4), 0.78, 1.0)


def leather(name, base, shade, light, flush, grain=5.5, folds=1.0, stretch=(0.55, 0.55, 2.6), size=1.0, rough=0.46, bump=0.34, grime=(0x120C08, 0.8), height=None, web=None, sockets=()):
    """Creased hide as the UFOpaedia paints it: fine grain, folds that run
    across the body, stained hollows and a paler upper side. flush colours the
    skin where mask is 1, and size is the body's scale beside a human's.
    height is the (low, high) range over which the body turns lighter, and
    web a net of raised cords: (colour, scale, width, (from, to)), the last
    being the noise range in which they fade in. sockets lists
    [(centre, radius), ...] of dark hollows."""

    def paint(n, c, r):
        up = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        blot = lambda scale, detail, **more: n.noise(scale / size, detail, **more)
        fold, line = (n.math("MULTIPLY", x, folds) for x in creases(n, stretch, size))
        bead, pore = n.cells(grain), n.cells(grain * 2.2)
        c = n.mix(n.math("MULTIPLY", n.ramp(blot(0.22, 4, rough=0.5, distort=0.4), 0.34, 0.74), 0.70), c, rgb(shade))
        c = n.mix(n.math("MULTIPLY", n.ramp(blot(0.45, 4, rough=0.5), 0.42, 0.78), 0.40), c, rgb(light))
        if height:
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            c = n.mix(n.math("MULTIPLY", n.ramp(z, *height), 0.55), c, rgb(light))
            c = n.mix(n.math("MULTIPLY", n.ramp(z, height[1], height[0]), 0.45), c, rgb(shade))
        c = n.mix(n.math("MULTIPLY", n.ramp(up, 0.1, 0.95), 0.40), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(up, -0.1, -0.9), 0.60), c, rgb(shade))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", blot(0.9, 5), 0.5), 0.6)), 0.15, 0.9), 0.85), c, rgb(flush))
        c = n.mix(n.math("MULTIPLY", n.ramp(bead, 0.40, 0.80), 0.50), c, n.mix(1.0, c, (0.30, 0.24, 0.22), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.math("MAXIMUM", fold, n.math("MULTIPLY", line, 0.6)), 0.62), c, n.mix(1.0, c, (0.22, 0.17, 0.16), "MULTIPLY"))
        # Hollows are dark. Skin buried in another part is not: a pose may bare it.
        deep = n.cavity(3.0 * size)
        deep = n.math("MULTIPLY", n.ramp(deep, 0.30, 0.85), n.ramp(deep, 0.97, 0.88))
        c = n.mix(n.math("MULTIPLY", deep, grime[1]), c, rgb(grime[0]))
        cord = 0.0
        if web:
            # Bend the cords and thin them out, so they branch and stop instead of tiling.
            warp = n.new("TexNoise", {"Vector": n.pos, "Scale": 0.33, "Detail": 3}).outputs[1]
            bent = n.new("VectorMath", {0: warp, 1: (4.2, 4.2, 4.2), 2: n.pos}, operation="MULTIPLY_ADD").outputs[0]
            cord = n.math("SUBTRACT", 1.0, n.ramp(n.cells(web[1], "DISTANCE_TO_EDGE", bent), web[2] * 0.25, web[2]))
            cord = n.math("MULTIPLY", cord, n.ramp(n.noise(0.19, 3), *web[3]))
            c = n.mix(n.math("MULTIPLY", cord, 0.85), c, rgb(web[0]))
        for at, wide in sockets:
            far = n.math("DIVIDE", n.new("VectorMath", {0: n.pos, 1: tuple(at)}, operation="DISTANCE").outputs[1], wide)
            far = n.math("ADD", far, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 0.35))
            c = n.mix(n.math("MULTIPLY", n.ramp(far, 1.6, 1.0), 0.75), c, rgb(shade))
            c = n.mix(n.ramp(far, 0.95, 0.6), c, rgb(0x12060F))
        high = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, bead), 0.40), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, pore), 0.16))
        high = n.math("SUBTRACT", high, n.math("ADD", n.math("MULTIPLY", fold, 0.60), n.math("MULTIPLY", line, 0.30)))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("ADD", fold, bead), 0.12)), (n.math("ADD", high, n.math("MULTIPLY", cord, 0.9)), bump)
    material(name, base, rough, 0.0, custom=paint, bevel=0)


def bared(images, least=0.55):
    """Lighten the baked occlusion. Parts sit inside each other at rest, where
    it bakes black, and a pose then bares that skin."""
    img = images["orm"]
    px = np.empty(len(img.pixels), np.float32)
    img.pixels.foreach_get(px)
    px[0::4] = least + (1 - least) * px[0::4]
    img.pixels.foreach_set(px)
    img.update()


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
        """Raised cord on a skin, through [(t, degrees), ...]. It lies half sunk
        and dives under at both ends."""
        keyed = [(k, *p) for k, p in enumerate(path)]
        n = 4 * (len(path) - 1)
        sink = lambda k: 0.05 * r - 0.95 * r * max(smoothstep(1.5, 0, k), smoothstep(n - 2, n, k))
        spots = [fn(*(lambda t, a: (t, math.radians(a)))(*curve(keyed, k / 4)), lift=sink(k)) for k in range(n + 1)]
        self.tube([p for p, _ in spots], lambda t: r * (1 - 0.65 * t) * (0.55 + 0.45 * smoothstep(0, 0.12, t)), mat, sides, weight=lambda t: spots[round(t * n)][1])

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

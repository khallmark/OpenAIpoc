"""The tight, stretchy bodysuit under the Megapol, Marsec and Disruptor plates.

All three suits are the same layer with their own plates on top. The plates
are cut from these surfaces, so they follow the wearer, and any two suits meet
at a seam without a step."""

from suit_parts import *

DEPTH = 1.12
SLEEVE = [(-0.13, 0.15), (-0.12, 0.45), (-0.09, 0.78), (-0.03, 0.99), (0.05, 1.03), (0.16, 0.96), (0.34, 0.82), (0.50, 0.70), (0.60, 0.75), (0.72, 0.72), (0.90, 0.53), (1.0, 0.48)]
STOCKING = [(-0.09, 0.55), (-0.06, 1.00), (0.0, 1.28), (0.06, 1.37), (0.16, 1.32), (0.32, 1.10), (0.47, 0.86), (0.53, 0.82), (0.62, 0.86), (0.72, 0.82), (0.88, 0.59), (1.0, 0.58)]
BUMPS = [  # angle from the front, height, spread of each, lift
    (27, 18.75, 19, 0.75, 0.17), (0, 18.6, 7, 1.0, -0.10), (0, 16.4, 6, 1.4, -0.05), (12, 16.5, 9, 0.9, 0.05),
    (90, 15.9, 40, 0.9, -0.17), (125, 18.3, 22, 1.2, 0.12), (180, 17.0, 9, 2.4, -0.13), (152, 13.4, 22, 0.75, 0.24),
]


def bell(x, spread):
    return math.exp(-((x / spread) ** 2))


def tone(u, z):
    """Chest, waist, back and seat, as a lift over the plain trunk."""
    a = abs((u + 180) % 360 - 180)
    return sum(h * bell(a - a0, su) * bell(z - z0, sz) for a0, z0, su, sz, h in BUMPS)


def skin(u, z, d=0.0):
    return torso(TRUNK)(u, z, d + tone(u, z))


def panel(back=False):
    """The front (or back) of the trunk, addressed by x instead of an angle."""
    flat = facing(TRUNK, back)

    def fn(x, z, d=0.0):
        # The same angle that skin() uses: that of the trunk before it is
        # stretched to its width and depth.
        p, (rx, ry, cy) = flat(x, z), curve(TRUNK, z)
        u = math.degrees(math.atan2(p.x / rx, (cy - p.y) / ry))
        return flat(x, z, d + tone(u, z))
    return fn


def arm_tone(v, a):
    """Biceps in front, triceps and the forearm muscle behind."""
    c = cos(a)
    return 1 + 0.10 * max(0, c) * bell(v - 0.27, 0.12) + 0.08 * max(0, -c) * bell(v - 0.22, 0.12) + 0.06 * max(0, -c) * bell(v - 0.63, 0.10)


def leg_tone(v, a):
    """Thigh and kneecap in front, hamstring and calf behind."""
    c = cos(a)
    return 1 + 0.06 * max(0, c) * bell(v - 0.24, 0.14) + 0.05 * max(0, c) * bell(v - 0.5, 0.035) + 0.05 * max(0, -c) * bell(v - 0.27, 0.12) + 0.20 * max(0, -c) * bell(v - 0.66, 0.10)


def surface(first, second, keys, shape, low):
    """Plate surface over one bone of a limb; low is 0 or 0.5 along it."""
    end = {"upperarm": "forearm", "forearm": "hand", "thigh": "shin", "shin": "foot"}[second if low else first]
    a, b = (Vector(LIMBS[n][1]) for n in (second if low else first, end))

    def radius(u, v):
        t = max(0.02, low + v / 2)
        return curve(keys, t)[0] * shape(t, math.radians(u))
    return around(a, b, radius)


UPPER, FORE = (surface("upperarm", "forearm", SLEEVE, arm_tone, k) for k in (0, 0.5))
THIGH, SHIN = (surface("thigh", "shin", STOCKING, leg_tone, k) for k in (0, 0.5))


def suit_trunk(m, mat):
    loft(m, skin, [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.4, 18.0, 18.6, 19.2, 19.8, 20.3, 20.7, 20.85, 21.0, 21.2, 21.6, 22.1], mat, trunk_weight, 28)


def suit_hips(m, mat):
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], mat, trunk_weight, 28)
    m.cap(rows[0], mat, flip=True)


def suit_leg(m, mat):
    limb(m, "thigh", "shin", STOCKING, mat, "hips", 30, 14, leg_tone, (0, 0.93))


def suit_sleeve(m, mat):
    limb(m, "upperarm", "forearm", SLEEVE, mat, f"clavicle_{m.side}", 26, 12, arm_tone, (0, 1))
    # Across the armpit, so the seam with the body stays covered.
    m.rigid("clavicle")
    m.ball(Vector(LIMBS["upperarm"][1]) + Vector((-0.55, 0, -0.25)), (1.15, 1.08, 1.12), mat, sides=12, rings=8)


def flex(m, first):
    """Let the trunk plates made since first bend with the suit under them."""
    m.weights[first:] = [trunk_weight(v.z) for v in m.verts[first:]]


def flex_knee(m, first, reach=2.6):
    """The same for plates across a knee, which then stay on it in a kneel."""
    z = LIMBS["shin"][1][2]
    m.weights[first:] = [mix(f"thigh_{m.side}", f"shin_{m.side}", 0.5 + (z - v.z) / reach) for v in m.verts[first:]]

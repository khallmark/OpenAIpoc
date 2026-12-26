"""Build city-landmarks.glb with Blender 5.3 in factory mode, without game art."""

import sys
from itertools import pairwise
from math import ceil, copysign, cos, floor, hypot, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def facade(u, v, sign=1):
    return "view", lambda x, y, z: (u + sign * (x - y), v + sign * (x + y) / 2 - z)


def packed_position(x):
    # The readers snap to 1/65536, then the web scene to 1/128. At a
    # midpoint, pick the adjacent fine step on the original side.
    fine = ceil(x*65536)
    if fine % 512 == 256 and fine > x*65536:
        return (fine-1)/65536
    return round(x*65536)/65536


def packed_light(light):
    # Select the nearer 16-bit grey (or reciprocal alpha) that also
    # rounds to the original 10-bit scene light.
    value = min(light, 1/light)*65535
    for n in sorted((floor(value), ceil(value)), key=lambda n: abs(n-value)):
        gain = n/65535 if light <= 1 else 65535/n
        if floor(gain*1024+.5) == floor(light*1024+.5):
            return gain
    raise ValueError(light)


class Landmark(Part):
    def mesh(self):
        self.faces = [([tuple(map(packed_position, p)) for p in points], paint, uv, packed_light(light))
                      for points, paint, uv, light in self.faces]
        return super().mesh()

    def course(self, x, y, w, z, X, Y, W, Z, sides, cap=None):
        def ring(a, b, r, h):
            return [(a + i, b + j, h) for i, j in (turn(-r, -r, k) for k in range(4))]

        low, high = ring(x, y, w, z), ring(X, Y, W, Z)
        for i, light in enumerate((.86, .83, 1, .97)):
            j = (i + 1) % 4
            self.quad(low[i], low[j], high[j], high[i], sides[i] if isinstance(sides, list) else sides, light)
        if cap is not None:
            self.quad(*high, cap)

    def span(self, x, X, profile, skin, end):
        for i, ((y, z), (Y, Z)) in enumerate(pairwise(profile)):
            self.quad((x, y, z), (X, y, z), (X, Y, Z), (x, Y, Z), skin[i] if isinstance(skin, list) else skin)
            if y != Y:
                for a in (x, X):
                    self.quad((a, y, profile[0][1]), (a, Y, profile[0][1]), (a, Y, Z), (a, y, z), end)

    def tube(self, path, radius, inks, normal=(0, 1, 0), caps=None):
        """A round pipe along a path in the plane with that normal. Its inks run around it, first on the normal side."""
        def unit(v):
            r = hypot(*v)
            return tuple(c/r for c in v)

        n = len(inks)
        loops = []
        for i, p in enumerate(path):
            a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
            if len(path) > 2 and path[0] == path[-1] and i in (0, len(path)-1):
                a, b = path[-2], path[1]
            t = unit(tuple(q-w for q, w in zip(b, a)))
            side = (t[1]*normal[2]-t[2]*normal[1], t[2]*normal[0]-t[0]*normal[2], t[0]*normal[1]-t[1]*normal[0])
            loops.append([tuple(c+radius*(cos(j*2*pi/n)*u+sin(j*2*pi/n)*w) for c, u, w in zip(p, normal, side))
                          for j in range(n+1)])
        for a, b in pairwise(loops):
            for j, ink in enumerate(inks):
                self.quad(a[j], b[j], b[j+1], a[j+1], ink)
        if caps is not None:
            for p, loop in ((path[0], loops[0]), (path[-1], loops[-1])):
                for a, b in pairwise(loop):
                    self.quad(p, a, b, p, caps)

    def cream(self, *corners):
        """Lay the Senate's roof on one quad, at most 32 by 36. The picture repeats every 16 by 18 units."""
        left, top = min(p[0] for p in corners), min(p[1] for p in corners)
        self.quad(*corners, ("roof", lambda x, y, z: (left % 16+x-left, top % 18+y-top)))

    def capsule(self, left, right, radius, heights, colors, cap):
        ring = []
        for s, x in ((-1, left), (1, right)):
            for i in range(13):
                a = i * pi / 12
                ring.append((x + s * radius * sin(a), -s * radius * cos(a)))
        center = ((left + right) / 2, 0, heights[-1])
        for a, b in pairwise(ring + ring[:1]):
            for (z, Z), color in zip(pairwise(heights), colors, strict=True):
                self.quad((*a, z), (*b, z), (*b, Z), (*a, Z), color)
            self.quad(center, (*a, center[2]), (*b, center[2]), center, cap)

    def rings(self, x, y, profile, steps=48):
        def point(i, r, h):
            a = i * 2 * pi / steps
            # Keep the lantern's 45-degree bevel on the wall side of the
            # dominant-normal tie after both readers snap to 1/65536.
            if steps == 24 and r in (7, 8, 9) and i % 6 in (1, 5):
                def outward(t):
                    return copysign(ceil(abs(t)*65536)/65536, t)

                return x + outward(r*cos(a)), y + outward(r*sin(a)), h
            # The rotunda door and spire podium have the same tie.
            if ((steps == 16 and r in (4, 6) and i % 4 in (1, 3)) or
                    (steps == 48 and r in (36, 38, 48, 50) and i % 12 in (1, 11))):
                snap = floor if r in (6, 38, 50) else ceil
                return (x + copysign(snap(abs(r*cos(a))*65536)/65536, cos(a)),
                        y + copysign(snap(abs(r*sin(a))*65536)/65536, sin(a)), h)
            return x + r * cos(a), y + r * sin(a), h

        for i in range(steps):
            light = .9 + .1 * sin(2 * pi * (i + .5) / steps)
            for (r, h, *_), (R, H, paint) in pairwise(profile):
                self.quad(point(i, r, h), point(i + 1, r, h), point(i + 1, R, H), point(i, R, H),
                          paint, light if isinstance(paint, int) else 1)


def silver_ball(m, x, y, z):
    """A silver dome between two fins, with a mast behind it."""
    m.rings(x, y, [(5.5, z), (6.6, z+2, 25), (6.8, z+4, 23), (6.2, z+6, 21), (4.5, z+8, 19), (2.2, z+9.3, 17), (0, z+9.7, 16)], 24)
    for a, b, h in ((-5.8, 5.8, 13), (-1, -8, 14)):
        r = hypot(a, b)
        u, v = a/r, b/r
        for t in (-.8, .8):
            m.quad(*[(x+u*q-v*t, y+v*q+u*t, z+w) for q, w in ((5.5, 0), (9.5, 0), (8.4, h), (7, h))], 191 if t < 0 else 188)
        for q, w, Q, W in ((5.5, 0, 7, h), (9.5, 0, 8.4, h)):
            m.quad(*[(x+u*c-v*t, y+v*c+u*t, z+k) for c, k, t in ((q, w, -.8), (q, w, .8), (Q, W, .8), (Q, W, -.8))], 189)
    m.course(x-5, y-5, 1.1, z, x-5, y-5, .7, z+26, [192, 191, 188, 189], 188)


def landing(t):
    m = Landmark(f"landing-{t}")
    if t == 142:
        # A glass fin stands between two brick shoulders, and its round nose shows at each end.
        shoulder = [(16, 16), (14, 15.5), (10, 12), (7, 8), (5, 0)]
        for s in (-1, 1):
            m.quad((16*s, -16, 0), (16*s, 16, 0), (16*s, 16, 16), (16*s, -16, 16), 75 if s > 0 else 179)
            for (x, z), (X, Z) in pairwise(shoulder):
                m.quad((x*s, -16, z), (X*s, -16, Z), (X*s, 16, Z), (x*s, 16, z), 73 if x == 16 else 121)
                for y in (-16, 16):
                    m.quad((x*s, y, 0), (X*s, y, 0), (X*s, y, Z), (x*s, y, z), 179, 1 if y > 0 else .86)
        fin = [(-5, 0, 6), (-5, 17, 7), (-4, 21, 8), (-2, 23, 9), (1, 22, 10), (4, 17, 11), (4, 0, 11)]
        for (x, z, _), (X, Z, ink) in pairwise(fin):
            m.quad((x, -16, z), (x, 16, z), (X, 16, Z), (X, -16, Z), ink)
        for y, tip in ((-16, -19), (16, 19)):
            nose = [(-5, y, 17), (-3, tip, 22), (1, tip, 22), (4, y, 17)]
            for (x, a, z), (X, b, Z), ink in zip(nose, nose[1:], (6, 7, 8)):
                m.quad((x, a, 0), (X, b, 0), (X, b, Z), (x, a, z), ink)
            m.quad((-5, y, 17), (-3, tip, 22), (-2, y, 23), (-4, y, 21), 8)
            m.quad((-3, tip, 22), (1, tip, 22), (1, y, 22), (-2, y, 23), 9)
            m.quad((1, tip, 22), (4, y, 17), (1, y, 22), (1, tip, 22), 10)
    elif t == 159:
        m.course(0, 0, 16, 0, 0, 0, 16, 16, [147, 27, 108, 147], 241)
        for z in (3, 11):
            for y in (-16.1, 16.1):
                m.quad((-16, y, z), (16, y, z), (16, y, z+1.2), (-16, y, z+1.2), 7)
            for x in (-16.1, 16.1):
                m.quad((x, -16, z), (x, 16, z), (x, 16, z+1.2), (x, -16, z+1.2), 10)
    elif t == 226:
        # The white block in front of the two drums, with a round-nosed control deck.
        # Its front edge stands on two legs before a recess.
        m.span(-16, 14, [(-16, 0), (-16, 5), (7, 5), (7, 0)], [26, 26, 87], 85)
        for x in (-16, 11):
            m.span(x, x+3, [(11, 0), (11, 5), (14, 5), (14, 0)], [26, 26, 23], 85)
        m.course(-1, -1, 16, 5, -1, -1, 16, 7, [18, 145, 18, 18], 16)
        m.quad((-17, -17, 5), (15, -17, 5), (15, 15, 5), (-17, 15, 5), 26)
        for (r, z), (R, Z), color in (((8, 7), (8, 11.5), None), ((8.6, 11.5), (8.6, 16), 19)):
            line = [(8, -15.9), (8, 5)] + [(8*cos(i*pi/12), 5+8*sin(i*pi/12)) for i in range(1, 12)]
            line += [(-8, 5), (-8, -15.9)]
            # Bands of dark and blue glass alternate around the deck.
            steps = []
            for (a, b), (c, d) in pairwise(line):
                n = ceil(hypot(c-a, d-b)/2.2)
                steps += [(a+(c-a)*i/n, b+(d-b)*i/n) for i in range(n)]
            steps.append(line[-1])
            for i, ((a, b), (c, d)) in enumerate(pairwise(steps+steps[:1])):
                k = r/8
                m.quad((a*k-1, b, z), (c*k-1, d, z), (c*k-1, d, Z), (a*k-1, b, Z),
                       color or (11 if i % 2 else 147), .94 if a > 0 else 1)
                if color:
                    m.quad((-1, 0, Z), (a*k-1, b, Z), (c*k-1, d, Z), (-1, 0, Z), 16)
                    m.quad((-1, 0, z), (a*k-1, b, z), (c*k-1, d, z), (-1, 0, z), 22)
    elif t in (717, 718):
        # A pointed wing of the slab under a cooling stack, on its left or its right.
        s = -1 if t == 717 else 1
        ring = [(16*s, -16), (16*s, 6), (8*s, 6)]
        for (x, y), (X, Y) in pairwise(ring + ring[:1]):
            m.quad((x, y, 0), (X, Y, 0), (X, Y, 6), (x, y, 6), 85)
            m.quad((x, y, 6), (X, Y, 6), (X, Y, 7), (x, y, 7), 225)
            m.quad((x, y, 7), (X, Y, 7), (X, Y, 9), (x, y, 9), 19)
        m.quad((*ring[0], 9), (*ring[1], 9), (*ring[2], 9), (*ring[0], 9), 16)
    elif t == 469:
        m.span(-1, 5, [(-16, 0), (-16, 16), (-4, 16), (-4, 0)], [27, 26, 24], 147)
    elif t == 413:
        # A ramp that stands on part 469.
        for x, light in ((-1, 1), (5, .9)):
            m.quad((x, -16, 0), (x, -4, 0), (x, -16, 16), (x, -16, 0), 147, light)
        m.quad((-1, -4, 0), (5, -4, 0), (5, -16, 16), (-1, -16, 16), 24)
        m.quad((-1, -16, 0), (5, -16, 0), (5, -16, 16), (-1, -16, 16), 27)
    elif t == 751:
        m.rings(-5, 1, [(11, 0), (11, 3, 80), (10, 4, 78), (0, 4, 77)], 24)
        silver_ball(m, -5, 1, 4)
    else:
        m.course(0, 0, 16, 0, 0, 0, 16, 16, [87, 86, 84, 85], 23)
        for y in (-16.1, 16.1):
            for z in (1, 13):
                m.quad((-16, y, z), (16, y, z), (16, y, z+2), (-16, y, z+2), 26)
    return m


def blue_vault(t):
    m = Landmark(f"blue-vault-{t}")

    def pt(u, v, z):
        # The pair along X stands 7 behind the middle of its tile, as in the sprites.
        return (v, u, z) if t in (481, 489) else (u, v-7, z)

    def arc(x, i, r):
        return pt(x, r*.8*cos(i*pi/16), 6 + r * sin(i*pi/16))

    for i, color in enumerate((134, 133, 132, 131, 130, 10, 9, 8, 7, 8, 9, 10, 131, 132, 133, 134)):
        m.quad(arc(-16, i, 10), arc(16, i, 10), arc(16, i+1, 10), arc(-16, i+1, 10), color)
        if t == 489:
            for x in (-9, 7):
                m.quad(arc(x, i, 10.5), arc(x+2, i, 10.5), arc(x+2, i+1, 10.5), arc(x, i+1, 10.5), 70 if i < 8 else 68)
        for x in (-16, 16):
            m.quad(arc(x, i, 10), arc(x, i+1, 10), arc(x, i+1, 7), arc(x, i, 7), 26)
    for s in (-1, 1):
        for r in (5.6*s, 8*s):
            m.quad(pt(-16, r, 0), pt(16, r, 0), pt(16, r, 6), pt(-16, r, 6), 25)
        m.quad(pt(-16, 0, 0), pt(16, 0, 0), pt(16, s*8, 0), pt(-16, s*8, 0), 26)
    return m


def cross_link(t):
    m = Landmark(f"cross-link-{t}")
    if t == 409:
        # A piece of the glass spout of the works.
        m.tube([(-6, 1, 0), (4, 1, 16)], 4.6, [228, 226, 225, 224, 224, 225, 227, 229], caps=225)
    else:
        # The nose of the works' ledge.
        for z, ink in ((0, 27), (3, 23)):
            m.quad((-16, -11, z), (-5, -7, z), (-5, 7, z), (-16, 11, z), ink)
        for a, b, ink in (((-16, 11), (-5, 7), 25), ((-5, 7), (-5, -7), 147), ((-5, -7), (-16, -11), 26), ((-16, -11), (-16, 11), 26)):
            m.quad((*a, 0), (*b, 0), (*b, 3), (*a, 3), ink)
    return m


def roof_slats():
    m = Landmark("roof-slats-655")
    m.course(0, 0, 15, 0, 0, 0, 15, 12, [135, 133, 131, 135], 131)
    for x in range(-12, 13, 4):
        m.quad((x, -14, 12), (x+2, -14, 12), (x+2, 14, 12), (x, 14, 12), 135)
        m.quad((x, -15.1, 3), (x+2, -15.1, 3), (x+2, -15.1, 10), (x, -15.1, 10), 130)
    return m


def spire(name, levels, tip):
    """Four fins round a stack of green bells. A white dome or, one level higher, a pale cone ends it."""
    m = Landmark(name)
    top = 16*levels - (32 if tip else 16)

    def glow(i):
        return cos((i+.5)*pi/16 - .7*pi)

    def green(i):
        return 108 - round(1.5+1.5*glow(i))

    def pale(i):
        return 209 if glow(i) > .3 else 207

    def lathe(profile, sides):
        for (r, z), (R, Z), paint in profile:
            for i in sides:
                a, b = i*pi/16, (i+1)*pi/16
                m.quad((r*cos(a), r*sin(a), z), (r*cos(b), r*sin(b), z), (R*cos(b), R*sin(b), Z),
                       (R*cos(a), R*sin(a), Z), paint(i) if callable(paint) else paint, .92+.08*glow(i))

    def bell(radius, z, neck, height):
        # A red rim hangs below a skirt that sweeps up to the neck.
        middle = neck+(radius-neck)*.36
        lathe([((neck-2, z-.5), (radius, z), 109), ((radius, z), (radius-.2, z+1.7), 32),
               ((radius-.2, z+1.7), (middle, z+height*.5), green), ((middle, z+height*.5), (neck, z+height), green)],
              range(32))

    # Each bell is smaller than the one below. The top bell carries the dome.
    rims = [(12, 15.5, 8)] if top else []
    rims += [(z, 13, 7.5) for z in range(46, top-8, 32)]
    rims.append((top+7.5, 10.5, 6.7))
    lathe([((4, 0), (4, rims[0][0]), 109)], range(32))
    for (z, radius, neck), (Z, *_) in zip(rims, [*rims[1:], (top+16.5, 0)]):
        height = min(10, Z-z)
        bell(radius, z, neck, height)
        if Z-z > height:
            # White windows look out between the fins.
            window = [i for i in range(32) if 1 <= i % 8 <= 6]
            lathe([((neck, z+height), (neck-1, Z), 108)], [i for i in range(32) if i not in window])
            lathe([((neck, z+height), (neck-1, Z), pale)], window)
    dome = [(6.7, top+16.5), (6.7, top+21), (5.8, top+24), (3.6, top+26.2), (0, top+27)]
    lathe([(a, b, pale) for a, b in pairwise(dome[:2] if tip else dome)], range(32))
    if tip:
        lathe([((6.7, top+18), (7, top+21), pale)], range(32))
        bell(8, top+20.5, 6, 8)
        lathe([((6, top+28.5), (5.8, top+33), pale)], range(32))
        bell(6.6, top+32.5, 5.4, 5)
        cone = [(5.4, top+37.5), (4.9, top+41), (3.8, top+44.5), (2, top+47), (0, top+47.8)]
        lathe([(a, b, pale) for a, b in pairwise(cone)], range(32))

    # The fins rise straight, then lean in against the top bell. An arch below leaves four feet.
    outer = [(17, 0), *([(17, top-6)] if top else []), (16.5, top+1), (15.4, top+6), (12.5, top+12), (9.5, top+18), (7.4, top+21)]
    if not top:
        outer = [(16.5, 0), *outer[2:]]
    steps = sorted({0, 2.5, 5, 7, *(z for _, z in outer), *range(16, max(top-6, 0), 16)})

    def reach(line, z):
        for (r, a), (R, b) in pairwise(line):
            if a <= z <= b:
                return r+(R-r)*(z-a)/(b-a)
        return line[-1][0]

    foot = [(15, 0), (12, 2.5), (8.5, 5), (4, 7)]
    for k in range(4):
        def p(x, y, z):
            return *turn(x, y, k), z

        for z, Z in pairwise(steps):
            r, R = reach(outer, z), reach(outer, Z)
            q, Q = (min(reach(foot, h), a) for h, a in ((z, r), (Z, R)))
            for s in (-1.5, 1.5):
                m.quad(p(q, s, z), p(r, s, z), p(R, s, Z), p(Q, s, Z), 110 if k % 2 else 108)
            m.quad(p(r, -1.5, z), p(r, 1.5, z), p(R, 1.5, Z), p(R, -1.5, Z), 60 if k % 2 else 61)
            if q != Q:
                m.quad(p(q, -1.5, z), p(q, 1.5, z), p(Q, 1.5, Z), p(Q, -1.5, Z), 109)
    return m


def lantern(levels, tip):
    return spire(f"lantern-{levels}" + ("-tip" if tip else ""), levels, tip)


def green_spire():
    return spire("green-spire", 6, True)


def pitched(name, profile, depth, u, v, offset=0):
    m = Landmark(name)
    front, back = facade(u-offset, v-offset/2), ("view", lambda x, y, z: (u+offset-x+y, v+(offset-x-y)/2-z))
    for (x, z), (X, Z) in pairwise(profile):
        a, b = x+offset, X+offset
        m.quad((a, -depth, z), (b, -depth, Z), (b, depth, Z), (a, depth, z),
               back if x < 0 else front, 1.06 if x < 0 else 1)
        for y in (-depth, depth):
            m.quad((a, y, 0), (b, y, 0), (b, y, Z), (a, y, z), front if y > 0 else back, 1 if y > 0 else .87)
    for x, z in (profile[0], profile[-1]):
        a = x+offset
        m.quad((a, -depth, 0), (a, depth, 0), (a, depth, z), (a, -depth, z),
               front if x > 0 else back, 1 if x > 0 else 1.08)
    return m


def warehouse():
    # Model a three-bay span. The two projected ends occupy columns 0..64
    # and 96..160, so the caller can move them apart with the end walls.
    # The painted hall stops short of its lot, 2.5 off the middle. Here it stands in the middle.
    profile = [(-29, 30), (-24.5, 34), (-14.5, 40), (0, 44), (14.5, 40), (24.5, 34), (29, 30)]
    m = pitched("warehouse", profile, 42.5, 77.5, 86.75)
    # A canopy on two posts stands before the door at each end.
    for s in (-1, 1):
        def p(x, y, z):
            return s*x, s*y, z

        light = 1 if s > 0 else .86
        m.quad(p(-29, 42.7, 0), p(-3, 42.7, 0), p(-3, 42.7, 14), p(-29, 42.7, 14), 244, light)
        m.quad(p(-32, 42.5, 18), p(-1, 42.5, 18), p(-1, 48, 18), p(-32, 48, 18), 24)
        m.quad(p(-32, 42.5, 14), p(-1, 42.5, 14), p(-1, 48, 14), p(-32, 48, 14), 147)
        m.quad(p(-32, 48, 14), p(-1, 48, 14), p(-1, 48, 18), p(-32, 48, 18), 25, light)
        for x in (-32, -1):
            m.quad(p(x, 42.5, 14), p(x, 48, 14), p(x, 48, 18), p(x, 42.5, 18), 147)
        for x in (-32, -4):
            m.quad(p(x, 48, 0), p(x+3, 48, 0), p(x+3, 48, 14), p(x, 48, 14), 26, light)
            for a in (x, x+3):
                m.quad(p(a, 42.5, 0), p(a, 48, 0), p(a, 48, 14), p(a, 42.5, 14), 147)
    return m


def block():
    m = Landmark("plain-block-357")
    m.course(0, 0, 16, 0, 0, 0, 16, 32, [27, 27, 25, 25], 87)
    return m


def skylights():
    m = Landmark("skylights")

    def wall(sign):
        # The painted walls stop short of the lot and of its foot. Stretch them over both.
        project = facade(64, 64, sign)[1]
        return "view", lambda x, y, z: project(x*.94, y*.94, 4+z*.86)

    front, back = wall(1), wall(-1)
    m.course(0, 0, 26, 0, 0, 0, 26, 35, [back, front, front, back])
    m.course(0, 0, 27.5, 35, 0, 0, 27.5, 36, 121)
    m.course(0, 0, 27.5, 36, 0, 0, 0, 41, [177, 178, 176, 176])
    m.quad((-27.5, -27.5, 35), (27.5, -27.5, 35), (27.5, 27.5, 35), (-27.5, 27.5, 35), 121)
    for y in (-15, 15):
        # A low white dome on two of the slopes.
        m.rings(3, y, [(9, 37), (8.5, 39, 20), (7, 41, 18), (4, 42.4, 16), (0, 43, 16)], 16)
    return m


def cooling_stack():
    m = Landmark("cooling-stack")
    slab = [(-16, 21), (-10, 27), (10, 27), (16, 21), (16, -21), (10, -27), (-10, -27), (-16, -21)]
    for (a, b), (c, d) in pairwise(slab + slab[:1]):
        light = .92 + .08*(b+d-a-c)/60
        for z, Z, ink in ((0, 4, 84), (4, 5.5, 11), (5.5, 10, 83)):
            m.quad((a, b, z), (c, d, z), (c, d, Z), (a, b, Z), ink, light)
        m.quad((a, b, 10), (c, d, 10), (c*.8, d*.88, 10), (a*.8, b*.88, 10), 16)
        m.quad((0, 0, 10), (a*.8, b*.88, 10), (c*.8, d*.88, 10), (0, 0, 10), 24)
    profile = [(10, 12), (12, 12), (12, 11), (27, 11), (27, 11.4), (28.5, 11.4), (28.5, 11), (62, 11),
               (62, 11.4), (63.5, 11.4), (63.5, 11), (74, 11), (74, 11.4), (75, 11.4), (97, 14), (99.5, 14.4),
               (99.5, 12), (95, 12)]

    def pos(i, r, z):
        return r*cos(i*pi/12), r*1.17*sin(i*pi/12), z

    for i in range(24):
        # A green pane runs up the left of the barrel, and dark joints divide the funnel.
        lower, funnel = 107 if i in (8, 9, 20, 21) else 87, 87 if i % 6 == 4 else 85
        inks = [147, 147, lower, 109, 109, 109, lower, 109, 109, 109, lower, 109, 109, funnel, 16, 16, 24]
        for ((z, r), (Z, R)), ink in zip(pairwise(profile), inks, strict=True):
            m.quad(pos(i, r, z), pos(i+1, r, z), pos(i+1, R, Z), pos(i, R, Z), ink, .9+.1*sin((i+.5)*pi/12))
        m.quad((0, 0, 95), pos(i, 12, 95), pos(i+1, 12, 95), (0, 0, 95), facade(48, 136))
    gold = [72, 70, 68, 66, 67, 69, 71, 74]
    # A thin pipe climbs one side, crosses the mouth and comes down the other.
    side = [(15, 10), (15, 19), (13, 24), (13, 72), (15.4, 95), (15.4, 100), (13, 103)]
    m.tube([(x, 0, z) for x, z in side] + [(-x, 0, z) for x, z in side[::-1]], 1.2, gold)
    for s in (-1, 1):
        m.course(15*s, 0, 1.8, 10, 15*s, 0, 1.8, 13, [183, 39, 37, 39], 36)
        for z in (47, 80):
            m.course(12.5*s, 0, 2.2, z, 12.5*s, 0, 2.2, z+3, [183, 39, 37, 39], 36)
    # The main pipe bends out of the barrel into a red foot.
    m.tube([(0, 11, 44), (0, 16, 44), (0, 19.5, 41.5), (0, 21.5, 37), (0, 23, 18)], 3, gold, (1, 0, 0))
    m.tube([(0, 10, 44), (0, 14.5, 44)], 4.2, [183, 39, 37, 36, 37, 39, 183, 183], (1, 0, 0), 183)
    m.course(0, 22, 5, 10, 0, 22.5, 4, 19, [183, 39, 37, 39], 36)
    # A slim tank stands behind, held by two red arms.
    tank = [(0, 10), (4, 10, 147), (4, 58, 147), (3, 60, 26), (0, 60.5, 25)]
    m.rings(0, -20, tank, 16)
    for z in (22, 42):
        m.course(0, -14, 2.4, z, 0, -14, 2.4, z+4, [183, 39, 37, 39], 36)
        m.rings(0, -20, [(4.1, z), (4.7, z, 183), (4.7, z+4, 39), (4.1, z+4, 36)], 16)
    return m


def plinth(levels, windows=False):
    m = Landmark("plinth-590" if windows else f"plinth-{levels}")
    h = levels * 16
    m.course(0, 0, 16, 0, 0, 0, 16, h-2, [87, 86, 84, 85])
    m.course(0, 0, 16, h-2, 0, 0, 16, h, 26, 81)
    if windows:
        for z in (0, 16):
            m.span(-16, 16, [(13, z), (13, z+12), (16.2, z+12), (16.2, z)], [27, 25, 225], 26)
    return m


def works():
    m = Landmark("works-crown")
    m.capsule(-32, 8, 15, [80, 86, 91, 95, 98], [27, 11, 10, 25], 23)
    yield m
    m = Landmark("works-floor")
    m.capsule(-32, 8, 15, [0, 12, 16], [27, 25], 23)
    yield m
    m = Landmark("works-base")
    m.span(-47, 40, [(-14, 69), (-14, 78), (-8, 80), (8, 80), (14, 78), (14, 69)], [27, 25, 23, 25, 27], 26)
    # The ledge ends in a narrow nose.
    for s in (-1, 1):
        m.quad((40, s*14, 69), (47, s*7, 71), (47, s*7, 78), (40, s*14, 78), 26)
        m.quad((40, s*14, 78), (47, s*7, 78), (47, 0, 79), (40, s*8, 80), 24)
        m.quad((40, 0, 80), (40, s*8, 80), (47, 0, 79), (40, 0, 80), 24)
        m.quad((40, s*14, 69), (47, s*7, 71), (47, 0, 71), (40, 0, 69), 27)
        m.quad((47, 0, 71), (47, s*7, 71), (47, s*7, 78), (47, 0, 79), 25)
    m.quad((-47, -14, 69), (40, -14, 69), (40, 14, 69), (-47, 14, 69), 27)
    # The round shaft at the back, with four green pipes wound about its head.
    m.rings(-32, 0, [(15, 0), (15, 4, 27), (13.5, 6, 25), (13.5, 40, 27), (13.5, 69, 27)], 32)
    green = [107, 106, 105, 104, 105, 107, 109, 109]
    for z in (43, 50, 57, 64):
        ring = [(-32+14.3*cos(i*pi/12), 14.3*sin(i*pi/12), z) for i in range(24)]
        m.tube(ring + ring[:1], 1.7, green, (0, 0, 1))
    # The front pier: a splayed foot with a notched head, and a slimmer neck above it.
    for s in (-1, 1):
        def p(x, y, z):
            return x, s*y, z

        light = 1 if s > 0 else .86
        for (x, X, y, z), (a, b, c, h), ink in (((-8, 21, 13, 0), (-7, 13, 12, 26), 26),
                                                ((-9, 15, 13.5, 26), (-9, 15, 13.5, 29), 23),
                                                ((-9, 7, 11, 29), (-13, 12, 13, 69), 27)):
            m.quad(p(x, y, z), p(X, y, z), p(b, c, h), p(a, c, h), ink, light)
            m.quad(p(x, 0, z), p(x, y, z), p(a, c, h), p(a, 0, h), 27)
            m.quad(p(X, 0, z), p(X, y, z), p(b, c, h), p(b, 0, h), 27 if ink != 23 else 24)
        m.quad(p(-9, 0, 29), p(15, 0, 29), p(15, 13.5, 29), p(-9, 13.5, 29), 22)
        m.quad(p(-9, 0, 26), p(15, 0, 26), p(15, 13.5, 26), p(-9, 13.5, 26), 27)
        # A window set in the neck, and a green bracket on the foot.
        m.quad(p(-6, 11.6, 32), p(4, 11.6, 32), p(4, 12.7, 52), p(-6, 12.7, 52), 27)
        for i, ink in enumerate((228, 225, 224, 226, 228, 229)):
            m.quad(p(-5+i*4/3, 12, 33), p(-5+(i+1)*4/3, 12, 33), p(-5+(i+1)*4/3, 13, 51), p(-5+i*4/3, 13, 51), ink)
        for x, X, z, h in ((-7, 7, 18, 22), (3, 7, 0, 18)):
            m.quad(p(x, 15, z), p(X, 15, z), p(X, 15, h), p(x, 15, h), 107, light)
            for a in (x, X):
                m.quad(p(a, 11, z), p(a, 15, z), p(a, 15, h), p(a, 11, h), 109)
            m.quad(p(x, 11, h), p(X, 11, h), p(X, 15, h), p(x, 15, h), 105)
    # The spout runs from the ledge down to the foot: gold, blue glass, gold.
    glass, brass = [228, 226, 225, 224, 224, 225, 227, 229], [73, 70, 68, 67, 68, 71, 74, 75]
    m.tube([(16, 0, 24), (23.5, 0, 37)], 5, brass, caps=74)
    m.tube([(23, 0, 36), (35, 0, 57)], 4.6, glass, caps=225)
    m.tube([(34.5, 0, 56), (42, 0, 69)], 2, brass, caps=74)
    # Two silver drums lie at the foot.
    steel = [23, 20, 17, 16, 18, 22, 25, 26]
    m.tube([(17, 0, 6), (44, 0, 6)], 4, [27]*8, caps=27)
    for x in (22, 35):
        m.tube([(x, 0, 6), (x+8, 0, 6)], 6, steel, caps=24)
    yield m
    m = Landmark("works-pipe")
    path = [(-43, 18, 0), (-43, 26, 0), (-41, 30, .75), (-37, 32, pi/2),
            (-1, 32, pi/2), (3, 30, 2.39), (5, 26, pi), (5, 18, pi)]

    def pipe(point, j):
        x, z, a = point
        b = j*pi/6
        return x-3*cos(a)*cos(b), -5+3*sin(b), 80+z+3*sin(a)*cos(b)

    for a, b in pairwise(path):
        for j, color in enumerate((55, 105, 106, 107, 108, 109, 110, 109, 108, 107, 106, 104)):
            m.quad(pipe(a, j), pipe(b, j), pipe(b, j+1), pipe(a, j+1), color)
    for x in (-43, 5):
        m.course(x, -5, 4, 98, x, -5, 4, 100, 146, 27)
    yield m


def beds():
    # The readers move the ends outwards for a longer row, so no corner may lie at x = 0. The
    # back wall, at y < -79, stays with the lot. Domes and ribs keep their size and pitch.
    for posts in (False, True):
        m = Landmark("bed-long" if posts else "bed-short")
        steps = [(32, 0, 0, None), (31, -1, 2.5, 139), (30, -2.5, 3, 74), (29.4, -3.4, 5.5, 140), (28, -5, 8, 139)]
        for (x, y, z, _), (X, Y, Z, ink) in pairwise(steps):
            m.quad((-x, y, z), (x, y, z), (X, Y, Z), (-X, Y, Z), ink)
            for s in (-1, 1):
                m.quad((s*x, -96, z), (s*x, y, z), (s*X, Y, Z), (s*X, -96, Z), 74 if ink == 74 else 141, .92)
            m.quad((-x, -96, z), (x, -96, z), (X, -96, Z), (-X, -96, Z), 141, .9)
        m.quad((-28, -96, 8), (28, -96, 8), (28, -5, 8), (-28, -5, 8), 140)
        if posts:
            # A higher terrace runs along the back, behind the glass.
            m.quad((-30, -80, 8), (30, -80, 8), (29, -80, 16), (-29, -80, 16), 140)
            m.quad((-30, -96, 7), (30, -96, 7), (29, -96, 16), (-29, -96, 16), 141, .9)
            m.quad((-29, -96, 16), (29, -96, 16), (29, -80, 16), (-29, -80, 16), 140)
            for s in (-1, 1):
                m.quad((s*30, -96, 7), (s*30, -80, 7), (s*29, -80, 16), (s*29, -96, 16), 142, .95)
        yield m
    m = Landmark("bed-divider")
    m.quad((-1, -53, 8.1), (1, -53, 8.1), (1, -7, 8.1), (-1, -7, 8.1), 74)
    m.quad((-.4, -53, 8.2), (.4, -53, 8.2), (.4, -7, 8.2), (-.4, -7, 8.2), 70)
    yield m
    m = Landmark("bed-rails")
    for y in (-52, -28, -7):
        m.quad((-27.5, y, 8.1), (27.5, y, 8.1), (27.5, y+1, 8.1), (-27.5, y+1, 8.1), 73)
    yield m
    m = Landmark("bed-dome")

    def point(i, j):
        r, z = [(9.5, 8.15), (8, 8.6), (7.4, 10.4), (6, 12.7), (3.8, 14.3), (1.6, 15), (0, 15.1)][j]
        return r*cos(i*pi/12), r*sin(i*pi/12), z

    for i in range(24):
        glow = .5 + .5*cos((i+.5)*pi/12 - .7*pi)
        for j in range(6):
            ink = (75, 74, round(74-2*glow), round(73-2*glow), round(72-2*glow), 70 if glow > .5 else 71)[j]
            m.quad(point(i, j), point(i+1, j), point(i+1, j+1), point(i, j+1), ink)
    yield m
    # One greenhouse on its own terrace. The ends of the terrace swell into round lobes.
    m = Landmark("bed-roof")
    right = [(14, 9.5), (15, 13), (18, 15.3), (23, 15.3), (27, 13), (28, 9.5), (28, -8)]
    edge = [(-x, y) for x, y in right[::-1]] + right
    for (r, z), (R, Z), ink in [((.5, 8), (.5, 10), 140), ((.5, 10), (0, 10.5), 67), ((0, 10.5), (0, 13), 226),
                                ((0, 13), (.5, 13.5), 67), ((.5, 13.5), (0, 16), 140)]:
        for (x, y), (X, Y) in pairwise(edge):
            m.quad((x, y+r, z), (X, Y+r, z), (X, Y+R, Z), (x, y+R, Z), ink)
        m.quad((-28, -8+r, z), (28, -8+r, z), (28, -8+R, Z), (-28, -8+R, Z), 141, .9)
    for (x, y), (X, Y) in pairwise(right):
        m.quad((-x, y, 16), (x, y, 16), (X, Y, 16), (-X, Y, 16), 140)
    m.quad((-14, 9.5, 16), (14, 9.5, 16), (28, -8, 16), (-28, -8, 16), 140)
    roof = [(-7, 16), (-7, 21), (-5.5, 25), (-2, 28), (2, 28), (5.5, 25), (7, 21), (7, 16)]
    m.span(-14, 14, roof, [228, 226, 225, 224, 225, 226, 227], 228)
    yield m
    m = Landmark("bed-rib")
    m.span(0, 1, [(y*1.04, z+.35) for y, z in roof], 68, 69)
    yield m
    # A yellow lamp house with a bent pipe.
    m = Landmark("bed-post")
    m.course(-1, 0, 5.5, 16, 0, -1, 2, 28, [140, 141, 67, 67], 67)
    m.quad((-2.2, 3.7, 20.5), (.6, 3.7, 20.5), (.6, 2.9, 23.3), (-2.2, 2.9, 23.3), 74)
    m.quad((-1.4, 3.9, 21.2), (-.2, 3.9, 21.2), (-.2, 3.4, 22.6), (-1.4, 3.4, 22.6), 17)
    path = [(0, 27), (1.5, 29), (4.5, 29), (6, 27.5), (6, 16)]
    for (x, z), (X, Z) in pairwise(path):
        def rim(x, z, t):
            return (x+t, z) if z < 29 else (x, z+t)

        a, b, c, d = rim(x, z, -.9), rim(X, Z, -.9), rim(X, Z, .9), rim(x, z, .9)
        for y in (-2, 0):
            m.quad(*[(u, y, v) for u, v in (a, b, c, d)], 73)
        for (u, v), (U, V) in ((a, b), (d, c)):
            m.quad((u, -2, v), (U, -2, V), (U, 0, V), (u, 0, v), 72)
    yield m


def vault(m, x, X, y, r, eave, crown, paint, side):
    """A round roof along x on straight walls, with a tall window in each end."""
    arc = [(y-r*cos(i*pi/8), eave+(crown-eave)*sin(i*pi/8)) for i in range(9)]
    m.span(x, X, [(y-r, 0), *arc, (y+r, 0)], [side, *[paint]*8, side], 147)
    for s, a in ((-1, x-.15), (1, X+.15)):
        def pane(b, c, z, h, ink, out=0):
            m.quad((a+s*out, b, z), (a+s*out, c, z), (a+s*out, c, h), (a+s*out, b, h), ink)

        pane(y-r*.6, y+r*.6, 2, crown-3, 229)
        for t in (-.2, .2):
            pane(y+r*t-.35, y+r*t+.35, 2, crown-3, 74, .1)
        for z in range(9, int(crown)-4, 7):
            pane(y-r*.6, y+r*.6, z, z+.7, 74, .1)


def greenhouses(m, x, X):
    # Two pairs of low vaults, with a violet gutter between the two and along each side.
    for y in (-40, -20, 18, 38):
        vault(m, x, X, y, 10, 20, 26, 106, 108)
    for a, b in ((-50, 1), (-30, 0), (-10, -1), (8, 1), (28, 0), (48, -1)):
        y, Y = (a-1, a+1) if not b else sorted((a-b*.6, a+b))
        m.span(x-.3, X+.3, [(y, 15), (y, 21.5), (Y, 21.5), (Y, 15)], [97, 93, 97], 97)


def violet_arch(m, x, X):
    # The arch rises over the lantern. Its two buttresses climb from the ground, then fall to it.
    vault(m, x, X, -1, 9.6, 60, 67, 151, 94)
    for s in (-1, 1):
        def at(a, y, z):
            return a, s*y-1, z

        for (y, z), (Y, Z), ink in [((63, 0), (39, 46), 93), ((39, 46), (9, 25), 150)]:
            m.quad(at(x, y, z), at(X, y, z), at(X, Y, Z), at(x, Y, Z), ink)
            for a in (x, X):
                m.quad(at(a, y, 0), at(a, Y, 0), at(a, Y, Z), at(a, y, z), 147)
        for a, b in ((x, -.2), (X, .2)):
            for (y, z), (Y, Z) in [((63, 0), (39, 46)), ((39, 46), (9, 25))]:
                m.quad(at(a+b, y, z-3 if z else 0), at(a+b, Y, Z-3), at(a+b, Y, Z), at(a+b, y, z), 157)


def garden(arch):
    m = Landmark("garden-393" if arch else "garden-397")
    greenhouses(m, -16, 16)
    vault(m, -16, 16 if arch else -5, -1, 9.5, 34, 41, 106, 108)
    if arch:
        violet_arch(m, -10, 9)
    return m


def small_hangar():
    profile = [(-33, 12), (-31, 20), (-24, 29), (-13, 36), (0, 38), (13, 36), (24, 29), (31, 20), (33, 12)]
    m = Landmark("small-hangar")
    for (x, z), (X, Z) in pairwise(profile):
        s = -1 if x < 0 else 1
        steep = max(abs(x), abs(X)) > 24
        m.quad((x, -40, z), (X, -40, Z), (X, 40, Z), (x, 40, z), (123 if s > 0 else 179) if steep else 178, 1.06 if s < 0 else 1)
        for t in (-1, 1):
            m.quad((x, 40*t, 0), (X, 40*t, 0), (X, 40*t, Z), (x, 40*t, z), facade(96, 96, t), 1 if t > 0 else .87)
    for s in (-1, 1):
        x = s*33
        m.quad((x, -40, 0), (x, 40, 0), (x, 40, 12), (x, -40, 12), 123 if s > 0 else 179)
        for y in (-37, 37):
            m.course(s*35, y, 4, 0, s*34, y, 3, 10, 179, 178)
        # A bay with a lean-to skylight stands out of each side.
        m.quad((x, -22, 0), (x, 22, 0), (x, 22, 30), (x, -22, 30), 244 if s > 0 else 123)
        # A low step lies along the foot of each side.
        m.quad((s*33, -30, 3), (s*43, -30, 2), (s*43, 24, 2), (s*33, 24, 3), 179)
        m.quad((s*43, -30, 0), (s*43, 24, 0), (s*43, 24, 2), (s*43, -30, 2), 122)
        for y in (-30, 24):
            m.quad((s*33, y, 0), (s*43, y, 0), (s*43, y, 2), (s*33, y, 3), 180)
        m.quad((s*32, -20, 30.6), (s*32, 20, 30.6), (s*25, 20, 33.1), (s*25, -20, 33.1), 10)
        for y in (-22, 22):
            m.quad((x, y, 0), (x, y, 30), (s*22, y, 34), (s*22, y, 0), 179)
        m.quad((x, -22, 30), (x, 22, 30), (s*22, 22, 34), (s*22, -22, 34), 178)
        # Panes along the lantern on the ridge.
        m.quad((3*s, -40, 36), (3*s, 40, 36), (3*s, 40, 46), (3*s, -40, 46), 122)
        for y in range(-36, 37, 12):
            m.quad((3.1*s, y-3, 38), (3.1*s, y+3, 38), (3.1*s, y+3, 46), (3.1*s, y-3, 46), 11 if s > 0 else 9)
        for y in (-40, 40):
            m.quad((-3, y, 36), (3, y, 36), (3, y, 46), (-3, y, 46), 121)
    m.quad((-3, -40, 46), (3, -40, 46), (3, 40, 46), (-3, 40, 46), 178)
    for y in range(-36, 37, 12):
        m.quad((-3, y-3, 46.1), (3, y-3, 46.1), (3, y+3, 46.1), (-3, y+3, 46.1), 7)
    return m


def white_hall(levels):
    # A white block with a round hall behind it, columns along the front, a low apron
    # and four slabs across the roof.
    m = Landmark(f"white-hall-{levels}")
    h = 16*levels-16
    apron = [(-45, -20), (-45, 20), (-32, 29), (21, 29), (36, 24), (45, 18), (45, -20)]
    for (x, y), (X, Y) in pairwise(apron + apron[:1]):
        m.quad((x, y, 0), (X, Y, 0), (X, Y, 4), (x, y, 4), 21)
        m.quad((0, 0, 4), (x, y, 4), (X, Y, 4), (0, 0, 4), 18)

    # Three blue lines run round the head of the walls.
    bands = [(3, 4.6), (6.4, 8), (9.8, 11.4)]
    for x, y, X, Y, wall, blue in [(-41, 14, 44, 14, 20, 9), (44, 14, 44, -17, 24, 11),
                                   (44, -17, -41, -17, 24, 10), (-41, -17, -41, 14, 21, 9)]:
        m.quad((x, y, 0), (X, Y, 0), (X, Y, h), (x, y, h), wall)
        out = (.12 if x == X == 44 else -.12 if x == X else 0, .12 if y == Y == 14 else -.12 if y == Y else 0)
        for a, b in bands if x == X else []:
            m.quad(*((p+out[0], q+out[1], z) for p, q, z in
                     ((x, y, h-b), (X, Y, h-b), (X, Y, h-a), (x, y, h-a))), blue)
    for a, b in bands:
        m.quad((34, 14.12, h-b), (44.1, 14.12, h-b), (44.1, 14.12, h-a), (34, 14.12, h-a), 9)
    m.quad((-41, -17, h), (44, -17, h), (44, 14, h), (-41, 14, h), 17)

    def ring(i, r=16):
        return 4+r*cos(i*pi/12), -16-r*sin(i*pi/12)

    for i in range(12):
        (x, y), (X, Y) = ring(i), ring(i+1)
        light = .9+.1*cos(i*pi/12)
        m.quad((x, y, 0), (X, Y, 0), (X, Y, h), (x, y, h), 22, light)
        m.quad((4, -16, h), (x, y, h), (X, Y, h), (4, -16, h), 17)
        (x, y), (X, Y) = ring(i, 16.15), ring(i+1, 16.15)
        for a, b in bands:
            m.quad((x, y, h-b), (X, Y, h-b), (X, Y, h-a), (x, y, h-a), 10)

    # Columns with dark slots between them.
    for x, X in [(-31, -26.5), (-25, -20.5), (-19, -14.5), (-9, -2), (1, 5.5), (7, 11.5), (13, 17.5), (19, 23), (25, 33)]:
        m.quad((x, 14.2, 4), (X, 14.2, 4), (X, 14.2, h-3), (x, 14.2, h-3), 26)
    for x in (-32, -25.7, -19.7, -12, -.5, 6.2, 12.2, 18.2, 24):
        w = 2.2 if x == -12 else .8
        m.quad((x-w, 17, 4), (x+w, 17, 4), (x+w, 17, h-2), (x-w, 17, h-2), 19)
        m.quad((x-w, 14, h), (x+w, 14, h), (x+w, 17, h-2), (x-w, 17, h-2), 17)
        for a in (x-w, x+w):
            m.quad((a, 14, 4), (a, 17, 4), (a, 17, h-2), (a, 14, h), 22 if a < x else 24)
    # A round porch, and thin ledges along the right side.
    m.rings(30, 17, [(8, 3), (8, 11, 22), (7, 12, 19), (0, 12, 18)], 16)
    for z in (6, 11, 16)[:1 if levels < 3 else 3]:
        for a, b, ink in [(z+1.4, z+1.4, 18), (z, z, 26)]:
            m.quad((44, -18, a), (47, -15, b), (47, 1, b), (44, 5, a), ink)
        m.quad((44, -18, z), (47, -15, z), (47, -15, z+1.4), (44, -18, z+1.4), 20)
        m.quad((47, -15, z), (47, 1, z), (47, 1, z+1.4), (47, -15, z+1.4), 22)
        m.quad((47, 1, z), (44, 5, z), (44, 5, z+1.4), (47, 1, z+1.4), 20)
    for x, top, y, Y in [(-11, 11, -14, 12), (-5, 14, -18, 14), (1, 12, -20, 14), (7, 8, -20, 12)]:
        m.span(x-2, x+2, [(Y, h), (Y, h+top-5), (Y-5, h+top), (y+3, h+top), (y, h+top-3), (y, h)],
               [20, 18, 16, 19, 22], 25)
    m.quad((-13, -20, h+.2), (9, -20, h+.2), (9, 14, h+.2), (-13, 14, h+.2), 24)
    return m


def glass_spire(levels):
    m = Landmark(f"glass-spire-{levels}")
    h = 16*levels
    for s in (1, -1):
        def p(x, y, z):
            return s*(x+5)-5, s*y, z

        paint = facade(80, h+24) if s > 0 else facade(70, h+19, -1)
        m.quad(p(-30, 15, 0), p(20, 15, 0), p(20, 15, h-23), p(-30, 15, h-23), paint)
        m.quad(p(20, 15, 0), p(20, -15, 0), p(20, -15, h-23), p(20, 15, h-23), paint)
    fins = [-30, -19, -7, 6, 20]
    for i, x in enumerate(fins):
        top = h-(8 if i in (0, 4) else 1)
        for j in range(12):
            y = -16+j*32/12
            Y = y+32/12
            z, Z = top-6*(y/16)**2, top-6*(Y/16)**2
            for d in (-1, 1):
                paint = "view", lambda u, v, a: (80+x-d*v, h+24+(x+d*v)/2-a)
                m.quad((x+d, y, h-23), (x+d, Y, h-23), (x+d, Y, Z), (x+d, y, z), paint)
            m.quad((x-1, y, z), (x+1, y, z), (x+1, Y, Z), (x-1, Y, Z), 17)
        for y in (-16, 16):
            m.quad((x-1, y, h-23), (x+1, y, h-23), (x+1, y, top-6), (x-1, y, top-6), 19)
        if i < 4:
            X, z = fins[i+1], h-23
            m.quad((x, -15, z), (X, -15, z), (X, 15, z), (x, 15, z), 131)
    return m


def glass_plinth():
    m = Landmark("glass-plinth")
    for s in (-1, 1):
        x, y = 32*s, 16*s
        m.quad((x, -16, 0), (x, 16, 0), (x, 16, 32), (x, -16, 32), facade(80, 56, s))
        canopy = "canopy", lambda a, b, h: (123+s*a, 77+s*a/2-h)
        m.quad((-32, y, 0), (32, y, 0), (32, y, 32), (-32, y, 32), canopy)
    m.quad((-32, -16, 32), (32, -16, 32), (32, 16, 32), (-32, 16, 32), 133)
    return m


def stepped_hall():
    # Two yellow halls in three steps, each with a glass roof, on both sides of a tall brown spine.
    m = Landmark("stepped-hall")
    for s in (-1, 1):
        def p(x, y, z):
            return s*x, y-7, z

        for i, (z, Z) in enumerate(((0, 9), (9, 17), (17, 25))):
            d, D, e, E = 16-2*i, 14.8-2*i, 46-1.5*i, 45.2-1.5*i
            for t in (-1, 1):
                m.quad(p(4, t*d, z), p(e, t*d, z), p(E, t*D, Z), p(4, t*D, Z), 67, 1 if t > 0 else .86)
                m.quad(p(4, t*D, Z), p(E, t*D, Z), p(E, t*(D-1), Z), p(4, t*(D-1), Z), 71)
                # A strip of light under each ledge.
                y, Y = t*(d-.2), t*(d-.75)
                m.quad(p(17, y, z+3.5), p(39, y, z+3.5), p(39, Y, z+6.5), p(17, Y, z+6.5), 8)
            m.quad(p(e, -d, z), p(e, d, z), p(E, D, Z), p(E, -D, Z), 69, .95)
            m.quad(p(E, -D, Z), p(E, D, Z), p(E-1, D, Z), p(E-1, -D, Z), 71)
        m.quad(p(4, -10.8, 25), p(42.2, -10.8, 25), p(42.2, 10.8, 25), p(4, 10.8, 25), 71)
        m.quad(p(6, -8.3, 25.2), p(39.5, -8.3, 25.2), p(39.5, 8.3, 25.2), p(6, 8.3, 25.2), 58)
        m.quad(p(7, -8, 25.4), p(7, 5, 25.4), p(32, -5, 25.4), p(7, -8, 25.4), 7)
        for i, (z, Z) in enumerate(((0, 8), (8, 15), (15, 22), (22, 32))):
            w, W = 13-3*i, 12.4-3*i
            m.quad((s*w, -28, z), (s*w, 24, z), (s*W, 24, Z), (s*W, -28, Z), 75, 1 if s > 0 else .9)
            m.quad((s*W, -28, Z), (s*W, 24, Z), (s*(W-3), 24, Z), (s*(W-3), -28, Z), 72)
            for y in (-28, 24):
                m.quad((0, y, z), (s*w, y, z), (s*W, y, Z), (0, y, Z), 74 if y > 0 else 75)
    m.quad((-1, -26, 32.2), (1, -26, 32.2), (1, 22, 32.2), (-1, 22, 32.2), 10)
    for s, y in ((-1, -28.15), (1, 24.15)):
        m.quad((-3.4, y, 0), (3.4, y, 0), (3.4, y, 29), (-3.4, y, 29), 147)
        m.quad((-3.2, y+s*.15, 0), (3.2, y+s*.15, 0), (3.2, y+s*.15, 11), (-3.2, y+s*.15, 11), 10)
        m.quad((-3.2, y+s*.15, 11), (3.2, y+s*.15, 11), (3.2, y+s*.15, 15), (-3.2, y+s*.15, 15), 7)
    return m


def large_hangar():
    m = Landmark("large-hangar")
    profile = [(0, 73), (15, 71), (30, 65), (40, 59), (45, 54), (49, 40), (51, 26), (57, 22), (57, 0)]
    front = facade(128, 144)
    # No sprite shows the far end, so it is plain brick.
    rear = 180
    for s in (-1, 1):
        paint = facade(128, 144, s)
        for (y, z), (Y, Z) in pairwise(profile):
            m.quad((-56, s*y, z), (56, s*y, z), (56, s*Y, Z), (-56, s*Y, Z), paint)
            for x, finish in [(56, front), (-56, rear)]:
                m.quad((x, s*y, 0), (x, s*Y, 0), (x, s*Y, Z), (x, s*y, z), finish)
        m.quad((-39, 0, 79), (39, 0, 79), (39, s*27, 73), (-39, s*27, 73), paint)
        m.quad((-39, s*27, 73), (39, s*27, 73), (39, s*27, 63), (-39, s*27, 63), paint)
        for d in (-1, 1):
            x = 39*d
            m.quad((x, 0, 79), (x, s*27, 73), (x, s*27, 63), (x, 0, 65), facade(128, 144, d))
        # A brick visor with six panes rises outwards from each eave.
        x = -54
        for i in range(13):
            X = x+(5 if i % 2 else 78/7)
            for t in (0, 1.2):
                m.quad((x, s*(45+t), 54), (X, s*(45+t), 54), (X, s*(51.5+t), 65), (x, s*(51.5+t), 65), 7 if i % 2 else 31)
            m.quad((x, s*51.5, 65), (X, s*51.5, 65), (X, s*52.7, 65), (x, s*52.7, 65), 6 if i % 2 else 177)
            x = X
        for x in (-54, 54):
            m.quad((x, s*45, 54), (x, s*46.2, 54), (x, s*52.7, 65), (x, s*51.5, 65), 123)
    return m


def broadcast(compact):
    m = Landmark("broadcast-short" if compact else "broadcast")
    front, back = facade(80, 184), facade(48, 168, -1)
    rear = -16 if compact else -46

    # Rounded green terraces around the shaft, cut off at the edge of the lot.
    def ring(r):
        points = []
        for i in range(32):
            a = (i+.5)*pi/16
            points.append((max(-32, min(32, -16+r*cos(a))), max(rear, min(46, r*sin(a)))))
        return points + points[:1]

    for low, high, r, wall, top in [(0, 15, 35, 109, 105), (15, 19, 31.5, 227, 227), (19, 32, 32, 109, 105)]:
        for i, (a, b) in enumerate(pairwise(ring(r))):
            if a == b:
                continue
            light = .9+.1*sin((i+1)*pi/16)
            m.quad((*a, low), (*b, low), (*b, high), (*a, high), wall, light)
            m.quad((-16, 0, high), (*a, high), (*b, high), (-16, 0, high), top)
            m.quad((*a, high-1.5), (*b, high-1.5), (*b, high+.05), (*a, high+.05), top, light)

    def prism(profile, y, Y, side, top):
        # Extrude a convex outline in x and z between two depths.
        for a, b in pairwise(profile + profile[:1]):
            m.quad((a[0], y, a[1]), (b[0], y, b[1]), (b[0], Y, b[1]), (a[0], Y, a[1]),
                   top if a[1] > 40 or b[1] > 40 else side)
        for d in (y, Y):
            for b, c in pairwise(profile[1:]):
                m.quad(*((q[0], d, q[1]) for q in (profile[0], b, c, profile[0])), side)

    # The stair to the door, between two purple cheeks.
    for k in range(5):
        m.course(4-3*k, 0, 13, 32+3*k, 4-3*k, 0, 13, 35+3*k, [146, 84, 86, 146], 84)
    prism([(-21, 45), (3, 45), (10, 32), (17, 32), (7, 51), (-21, 51)], 13.5, 16.5, 159, 155)
    prism([(1, 32), (14, 32), (12, 59), (3, 60)], -16, -13, 159, 157)
    # Glass: a sloping canopy beside the stair, two low lights and the pavilion at the foot.
    m.course(-10, 19.5, 6.5, 32, -12, 17, 3.5, 44, [227, 226, 225, 225], 224)
    m.course(13, 2, 4, 15, 13, 2, 4, 19, [227, 207, 226, 226], 226)
    m.course(-6, 25, 11, 0, -6, 25, 10, 13, [228, 228, 227, 227], 225)
    m.course(16, -4, 4.5, 0, 16, -4, 4.5, 9, 207, 206)
    # Above the stair the shaft is clear in the picture. Mirror that part down to the terrace.
    # Its left edge lies four columns into the picture.
    faces = [facade(84, 184), facade(52, 168, -1)]
    faces = [faces[1], faces[0], faces[0], faces[1]]
    for low, high, skins in [(32, 62, [("view", lambda x, y, z, f=w[1]: f(x, y, 124-z)) for w in faces]),
                             (62, 112, faces)]:
        m.course(-16, 0, 14, low, -16, 0, 14, high, skins)
    for s in (-1, 1):
        def p(x, y, z):
            return x*s-16, max(-16, y*s) if compact else y*s, z

        m.quad(p(-15, 33, 110), p(15, 33, 110), p(15, 33, 114), p(-15, 33, 114), 157)
        m.quad(p(-15, 0, 114), p(15, 0, 114), p(15, 33, 114), p(-15, 33, 114), 151)
        m.quad(p(15, -33, 110), p(15, 33, 110), p(15, 33, 114), p(15, -33, 114), 158)
        m.quad(p(-15, 0, 110), p(15, 0, 110), p(15, 33, 110), p(-15, 33, 110), 159)
        for y in (-9, 4):
            m.quad(p(14.1, y, 46), p(14.1, y+5, 46), p(14.1, y+5, 110), p(14.1, y, 110), 11)

    def block(y, Y, high, side, top):
        for a in (-23, -1):
            m.quad((a, y, 114), (a, Y, 114), (a, Y, high), (a, y, high), 159)
        for b in (y, Y):
            m.quad((-23, b, 114), (-1, b, 114), (-1, b, high), (-23, b, high), side)
        m.quad((-23, y, high), (-1, y, high), (-1, Y, high), (-23, Y, high), top)

    # The studio on top: a purple slab at each end, a green roof between them, and a window in each long side.
    block(6, 15, 144, 155, 151)
    block(-15, -6, 144, 155, 151)
    block(-6, 6, 140, 105, 105)
    for x, d in ((-23, -.15), (-1, .15)):
        m.quad((x+d, -8, 120), (x+d, 9, 120), (x+d, 9, 141), (x+d, -8, 141), 207)
        m.quad((x+2*d, -6.5, 121.5), (x+2*d, 7.5, 121.5), (x+2*d, 7.5, 139.5), (x+2*d, -6.5, 139.5), 228)
    m.rings(-10, 0, [(3, 139.9), (4.8, 142, 185), (5, 144, 188), (4, 146.5, 190), (2, 148, 192), (0, 148.5, 194)], 16)
    m.course(-10, -4, .7, 140, -10, -4, .5, 161, 192, 192)
    m.course(-18, 2, .6, 140, -18, 2, .5, 151, 143, 143)
    if compact:
        m.faces = [([(x, y-16, z) for x, y, z in points], *paint) for points, *paint in m.faces]
    return m


def rotunda():
    # Six levels in the reference drum. Move the upper courses and entrance
    # together, inserting a ceiling and a belt at each additional level.
    m = Landmark("rotunda")
    x, y = -15, 11
    # Store horizontal texels relative to the crown centre. A float32
    # absolute coordinate loses which side of column 102 a seam is on.
    def dome(k):
        # Turn the picture with the quarter, mirrored every other time, so that it meets at each seam.
        def paint(u, v, h):
            a, b = turn(u-x, v-y, -k)
            return .94*(a-b)*(-1 if k % 2 else 1), 160-h+abs(a+b)*.43

        return "dome", paint

    profile = [(0, 0), (49, 0, 87), (49, 3, 86), (48, 3, 83), (48, 18, 228), (54, 18, 158),
               (55, 20, 157), (55, 38, 159), (56, 40, 156), (56, 43, 154), (52, 43, 152)]
    m.rings(x, y, profile, 96)

    def shell(i, j):
        r = 52*cos(j*pi/48)
        return x+r*cos(i*pi/48), y+r*sin(i*pi/48), 43+37*sin(j*pi/48)

    for i in range(96):
        for j in range(24):
            m.quad(shell(i, j), shell(i+1, j), shell(i+1, j+1), shell(i, j+1), dome(i//24))

    def point(i, z):
        return x+48.1*cos(i*pi/24), y+48.1*sin(i*pi/24), z

    for i in range(48):
        m.quad(point(i, 3), point(i+.44, 3), point(i+.44, 18), point(i, 18), 84 if i % 2 else 86)
    yield m
    m = Landmark("rotunda-ceiling")
    m.rings(x, y, [(0, 0), (48, 0, 86)])
    yield m
    m = Landmark("rotunda-belt")
    # Only the lowest storey is glazed. Each storey above it is a plain purple wall with a crease.
    m.rings(x, y, [(48, 0), (54, 0, 158), (55, 2, 157), (55, 14, 159), (54, 16, 156)], 96)
    yield m
    m = Landmark("rotunda-entry")
    for k in range(4):
        def pt(u, v, h):
            a, b = turn(u, v, k)
            return x+a, y+b, h

        if k:
            for s in (-1, 1):
                def p(u, z):
                    return pt(s*u, 58-u/8, z)

                m.quad(p(0, 8), p(8, 17), p(8, 40), p(0, 47), 72 if s > 0 else 70)
                m.quad(p(8, 17), pt(s*8, 46, 17), pt(s*8, 46, 40), p(8, 40), 75)
                m.quad(p(0, 8), pt(0, 46, 8), pt(s*8, 46, 17), p(8, 17), 74)
                m.quad(p(0, 47), p(8, 40), pt(s*8, 50, 40), pt(0, 50, 47), 68)
            continue
        for s in (-1, 1):
            a, b = s*6, s*27
            front = [pt(a, 56, 0), pt(b*.83, 56, 0), pt(b, 61, 41), pt(a, 61, 41)]
            m.quad(*front, 140, .54)
            m.quad(front[3], front[2], pt(b, 46, 41), pt(a, 46, 41), 68)
            m.quad(pt(a, 38, 0), front[0], front[3], pt(a, 46, 41), 75)
            m.quad(pt(b*.83, 38, 0), front[1], front[2], pt(b, 46, 41), 75)
        m.rings(x, y+57, [(6, 0), (6, 3, 32), (5, 3, 35), (5, 37, 9), (6, 37, 34),
                          (6, 41, 32), (4, 43, 33), (0, 43, 31)], 16)
    yield m


def concourse():
    # Two round-ended white halls, the rear one a step higher and cut off square
    # where the front one begins. Two ribbons of glass run around both.
    m = Landmark("concourse")

    def hall(ring, bands, top):
        for r, z, Z, color in bands:
            line = [(x+(r if x > 0 else -r)*cx, y*(1+r/15.9)) for x, y, cx in ring]
            for i, (a, b) in enumerate(pairwise(line+line[:1])):
                light = .92 if a[0] > 20 else 1
                m.quad((*a, z), (*b, z), (*b, Z), (*a, Z), color, light)
                if Z == top:
                    m.quad((0 if ring[0][0] < 0 else 20, 0, Z), (*a, Z), (*b, Z),
                           (0 if ring[0][0] < 0 else 20, 0, Z), 16)
                elif r:
                    m.quad((*a, Z), (*b, Z), (b[0]*.98, b[1]*.98, Z), (a[0]*.98, a[1]*.98, Z), 16)

    def end(x, s):
        return [(x+s*15.6*sin(i*pi/12), -s*15.6*cos(i*pi/12), abs(sin(i*pi/12))) for i in range(13)]

    ribbons = [(0, 0, 9.5, 21), (0, 9.5, 11, 8), (.3, 11, 13, 17), (0, 13, 20.5, 21), (0, 20.5, 22, 8)]
    hall([(13, -15.6, 0)] + end(29, 1) + [(13, 15.6, 0)], ribbons+[(.3, 22, 27, 18)], 27)
    hall([(14, 15.6, 0)] + end(-22, -1) + [(14, -15.6, 0)], ribbons+[(.3, 22, 32, 18)], 32)
    return m


def hospital():
    m = Landmark("hospital")
    profile = [(16, 37), (43, 37), (46, 38), (58, 38), (61, 36), (87, 36),
               (89, 38), (94, 38), (96, 36), (125, 36), (127, 38), (128, 38)]
    for k in range(4):
        def edge(u, v, z):
            return *turn(u, -v, k), z

        def panel(x, y, z):
            u = (-x, y, x, -y)[k]
            return (134-.92*u if k % 2 else 58+.92*u), 210+.46*u-z

        for (z, w), (Z, W) in pairwise(profile):
            m.quad(edge(-23, w, z), edge(23, w, z), edge(23, W, Z), edge(-23, W, Z), ("view", panel))
        m.quad(edge(-3, 0, 140), edge(3, 0, 140), edge(3, 38, 128.2), edge(-3, 38, 128.2), 33)
        for s in (-3, 3):
            m.quad(edge(s, 0, 128), edge(s, 0, 140), edge(s, 38, 128.2), edge(s, 38, 128), 39)

        def beam(u, v, z):
            return edge((v+u)*sqrt(.5), (v-u)*sqrt(.5), z)

        m.quad(beam(-3, 0, 140.3), beam(3, 0, 140.3), beam(3, 44, 140.3), beam(-3, 44, 140.3), 16)
        for s in (-3, 3):
            m.quad(beam(s, 0, 128), beam(s, 0, 140.3), beam(s, 44, 140.3), beam(s, 44, 128), 85 if s > 0 else 26)
    m.course(0, 0, 34, 16, 0, 0, 34, 127, 110, 16)
    m.quad((-38, -38, 128), (38, -38, 128), (38, 38, 128), (-38, 38, 128), 17)
    outline = [(21, 21), (39, 21), (41, 24), (41, 34), (34, 41), (24, 41), (21, 39)]
    for k in range(4):
        def p(i, z):
            return *turn(*outline[i % 7], k), z

        def shaft(x, y, z):
            a, b = turn(x, y, -k)
            return 96+(a-b)*.94, 226-z-.22*abs(a-b)

        for i in range(7):
            m.quad(p(i, 0), p(i+1, 0), p(i+1, 126), p(i, 126), 110 if i in (0, 6) else ("view", shaft))
            m.quad(p(i, 126), p(i+1, 126), p(i+1, 138), p(i, 138), 85 if i < 3 else 26)
        x, y = turn(32, 32, k)
        cap = "view", lambda u, v, h: (96+.82*((u-x)-(v-y)), 16+.41*((u-x)+(v-y)))
        # A round head flares out on each shaft.
        m.rings(x, y, [(8, 128), (8.5, 136, 85), (12.5, 142, 26), (12.8, 144, 19), (0, 144, cap)], 16)
    return m


def house(tall):
    m = Landmark("house-tall" if tall else "house")

    def storey(z):
        front, back = facade(32, 48+z), facade(32, 48+z, -1)
        m.course(0, 0, 16, z, 0, 0, 16, z+32, [back, front, front, back], front)

    storey(0)
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = 9*i, 9*j
            if tall:
                metal = [84, 85, 79, 80]
                m.course(i*12, j*12, 2.7, 32, x, y, 1.9, 47, metal)
                m.course(x, y, 1.9, 47, x, y, 1.9, 82, metal)
                m.course(x, y, 1.9, 82, x, y, 6, 94, metal)
            else:
                for d in (-1, 1):
                    foot = [159, 123, 93, 94]
                    m.course(x+d*4, y, 2.8, 32, x+d, y, 2, 47, foot)
                    m.course(x, y+d*4, 2.8, 32, x, y+d, 2, 47, foot)
                m.course(x, y, 4, 46, x, y, 5, 64, [123, 123, 176, 119], 119)
    if tall:
        m.course(0, 0, 15, 93, 0, 0, 16, 96, 80, 77)
    else:
        storey(64)
    m.course(0, 0, 15, 96, 0, 0, 16, 104, 159, ("cap", facade(32, 128)[1]))
    return m


def gold_spire():
    m = Landmark("gold-spire")

    def section(r):
        # Four round pillars with a flat panel between each pair. The groove on the far side
        # of a panel, seen from the front or the back, is wide and holds a pipe.
        loop = []
        for k in range(4):
            s = 1 if k % 2 else -1
            steps = [(.45, 0), (.45, 5), (.16, 5), (.16, 1.5), (-.38, 1.5), (-.38, 4), (-.45, 4), (-.45, 0)]
            for t, depth in steps if s < 0 else [(-t, d) for t, d in steps[::-1]]:
                loop.append((*turn(r-depth, -t*r, k), "deep" if depth > 3 else k))
            for j in range(1, 8):
                a = j*pi/16
                loop.append((*turn(r*(.45+.55*cos(a)), r*(.45+.55*sin(a)), k), "round"))
        return loop

    def skin(a, b, z, c, d, Z):
        # Lay the speckled gold on from the front, and turned round from the back. Where a face
        # is edge on, use a plain part of a pillar.
        n = (b[1]-a[1], a[0]-b[0])
        facing = (n[0]+n[1])/max(hypot(*n), .001)
        low = 62 if z >= 62 else 0

        def plain(x, y, h):
            return 58+max(-4, min(4, (x+y)/6)), 104-(h-low)*.7

        def beside(x, y, h, s=copysign(1, n[1]-n[0])):
            # The two hidden sides mirror the front, so that the grooves and pipes keep their places.
            return 64-s*(x+y), 160+s*(y-x)/2-h

        if "deep" in (a[2], b[2]) and a[2] != "round" and b[2] != "round":
            paint = 75
        elif abs(facing) > .5:
            paint = facade(64, 160, copysign(1, facing))
        elif abs(n[1]-n[0]) > .5*hypot(*n):
            paint = "view", beside
        else:
            paint = "view", plain
        m.quad((*a[:2], z), (*b[:2], z), (*d[:2], Z), (*c[:2], Z), paint)

    def ring(loop, i):
        return loop[i % len(loop)]

    for rows in ([(0, 22.3), (56, 22.3), (58.5, 21.6), (59.5, 20)], [(62, 25.5), (63.5, 27.2), (124.5, 22.4), (126.5, 21.6), (127, 20)]):
        for (z, r), (Z, R) in pairwise(rows):
            low, high = section(r), section(R)
            for i in range(len(low)):
                skin(ring(low, i), ring(low, i+1), z, ring(high, i), ring(high, i+1), Z)
        # The yellow caps, and the dark underside of the upper half.
        for z, r, ink in ((rows[0][0], rows[0][1], 75), (rows[-1][0], rows[-1][1], 139)):
            loop = section(r)
            hole = 14.5 if z == 127 else 0
            for i in range(len(loop)):
                a, b = ring(loop, i), ring(loop, i+1)
                c, d = [(x*hole/hypot(x, y), y*hole/hypot(x, y)) for x, y, _ in (a, b)]
                m.quad((*a[:2], z), (*b[:2], z), (*d, z), (*c, z), ink)
                if hole:
                    m.quad((*c, z), (*d, z), (d[0]*.6, d[1]*.6, 119), (c[0]*.6, c[1]*.6, 119), 225 if c[1] < c[0] else 227)
                    m.quad((c[0]*.6, c[1]*.6, 119), (d[0]*.6, d[1]*.6, 119), (0, 0, 118), (0, 0, 118), 228)
    m.course(0, 0, 14, 59, 0, 0, 14, 63, 75)

    for k in range(4):
        s = 1 if k % 2 else -1

        def at(t, r, z):
            return *turn(r, s*t, k), z

        normal = (*turn(1, 0, k), 0)
        green = (105, 107, 108, 109, 108, 107)
        m.tube([at(5.4, 19.6, 0), at(5.4, 19.6, 53), at(4.4, 20.2, 55.6), at(1, 21, 57)], .9, green, normal)
        m.tube([at(0, 26, 64), at(4, 25, 64), at(5.8, 23.6, 66), at(5.2, 19.8, 119), at(4.6, 18.8, 124), at(3, 17, 127.4),
                at(2, 14, 127.4)], .9, green, normal)

        def leaf(i, j):
            a, b = i/10, j*pi/6
            w = sin(pi*a**.85)**.75
            return *turn(27*a, 8.5*w*cos(b), k), 119+20*a+(9 if sin(b) > 0 else 6)*w*sin(b)

        for i in range(10):
            for j in range(12):
                shine = sin((j+.5)*pi/6)+.35*cos((j+.5)*pi/6)*(1 if k in (0, 1) else -1)
                ink = 103 if shine > 1 and 3 < i < 8 else round(107-2.2*shine)
                m.quad(leaf(i, j), leaf(i+1, j), leaf(i+1, j+1), leaf(i, j+1), ink)
    return m


def podium():
    m = Landmark("podium")
    m.rings(0, 0, [(37, 0), (37, 2, 141), (38, 3, 143), (38.5, 13, 142), (40, 14.5, 140), (39.5, 16, 138), (0, 16, 139)])
    yield m
    # Each glazed wing and its neighbouring fin can be missing independently.
    for k in range(4):
        m = Landmark(f"podium-wing-{k}")

        def point(i, j):
            a, b = i*pi/20, j*pi/24
            return *turn(28*cos(a), 34+14*sin(a)*cos(b), k), 23*sin(a)*sin(b)

        for i in range(20):
            for j in range(24):
                a, b = (i+.5)*pi/20, (j+.5)*pi/24
                x, y = turn(cos(a)/28, sin(a)*cos(b)/14, k)
                n = x, y, sin(a)*sin(b)/23
                shine = (-.35*n[0]+.5*n[1]+.79*n[2])/hypot(*n)
                ink = 224 if shine > .95 else 225 if shine > .84 else 226 if shine > .68 else 227 if shine > .42 else 228 if shine > .05 else 229
                m.quad(point(i, j), point(i+1, j), point(i+1, j+1), point(i, j+1), ink)
        yield m
        for rise in (30, 42):
            m = Landmark(f"podium-fin-{k}-{rise}")
            # The two at the sides stand closer to the tower.
            middle = 32 if k % 2 else 48

            def edge(i, r, s):
                a = i*pi/24
                u, v = middle+r*cos(a), s
                return *turn(u+v, u-v, k), (rise+3+(r-6.5)*2)*sin(a)

            for i in range(24):
                for s in (-1, 1):
                    a, b = edge(i, 5.5, s), edge(i+1, 5.5, s)
                    m.quad((*a[:2], 0), (*b[:2], 0), b, a, 109)
                    m.quad(a, b, edge(i+1, 6.5, s), edge(i, 6.5, s), 106)
                m.quad(edge(i, 6.5, -1), edge(i+1, 6.5, -1), edge(i+1, 6.5, 1), edge(i, 6.5, 1), 105)
            yield m


def terminal(short):
    # A teal hall with six red masts behind three yellow ducts. Where a second hall
    # stands right in front, the apron ends at the ducts.
    m = Landmark("terminal-short" if short else "terminal")
    # Middle of the hall. The picture has it at the same place in both lots.
    Y, u, v = -16.5 if short else -32.5, 144, 104

    def bay(a, b, light=1):
        """A wall from a to b. Only the short front of a wing is clear of ducts in the picture."""
        n = ceil(hypot(b[0]-a[0], b[1]-a[1])/17)
        for i in range(n):
            (x, y), (X, Z) = [tuple(p+(q-p)*k/n for p, q in zip(a, b)) for k in (i, i+1)]
            m.quad((x, y, 0), (X, Z, 0), (X, Z, 9), (x, y, 9), 147, light)
            paint = "view", lambda px, py, h, x=x, y=y, X=X, Z=Z: (
                u+60.5+16.5*hypot(px-x, py-y)/hypot(X-x, Z-y), v-6+8.25*hypot(px-x, py-y)/hypot(X-x, Z-y)-(h-9))
            m.quad((x, y, 9), (X, Z, 9), (X, Z, 35), (x, y, 35), paint, light)

    roof = 106
    for s in (-1, 1):
        def p(x, y):
            return s*x, Y+s*y

        bay(p(-30, 16.5), p(30, 16.5), 1 if s > 0 else .86)
        for t in (-1, 1):
            bay(p(30, 16.5*t), p(30, 4.5*t), .83 if s > 0 else .78)
            bay(p(31*t, 4.5), p(50*t, 4.5), 1 if s > 0 else .86)
        bay(p(50, -4.5), p(50, 4.5), .83 if s > 0 else .78)
        for x, X, d in [(-30, 30, 16.5), (30, 50, 4.5)]:
            m.quad((*p(x, 0), 36), (*p(X, 0), 36), (*p(X, d), 35), (*p(x, d), 35), roof)
            if x > 0:
                m.quad((*p(x, 0), 36), (*p(X, 0), 36), (*p(X, -d), 35), (*p(x, -d), 35), roof)
        for x, y in [(30, 16.5), (-30, 16.5), (50.5, 0)]:
            x, y = p(x, y)
            m.course(x, y, 1.7, 0, x, y, 1.7, 44, [183, 39, 37, 39])
            m.course(x, y, 1.7, 44, x, y, .6, 50, [183, 39, 37, 39], 36)
        # A silver tank lies in front of each wing, along the hall.
        for i in range(16):
            (a, h), (b, k) = [(6*cos(j*pi/8), 6+6*sin(j*pi/8)) for j in (i, i+1)]
            y = Y+10.5
            m.quad((s*33, y+a, h), (s*54, y+a, h), (s*54, y+b, k), (s*33, y+b, k),
                   [21, 19, 16, 17, 18, 21, 23, 25, 26, 27, 27, 27, 27, 26, 25, 23][i])
            for x in (33, 54):
                m.quad((s*x, y, 6), (s*x, y+a, h), (s*x, y+b, k), (s*x, y, 6), 23)
    # The raised deck with its blue edge, under the tank in its red cage.
    ring = [(-24, 4), (-18, 10), (18, 10), (24, 4), (24, -4), (18, -10), (-18, -10), (-24, -4)]
    for (a, b), (c, d) in pairwise(ring + ring[:1]):
        light = .92 + .08*(b+d)/20
        m.quad((a, Y+b, 35), (c, Y+d, 35), (c*.95, Y+d*.95, 38), (a*.95, Y+b*.95, 38), 229, light)
        m.quad((a*.95, Y+b*.95, 38), (c*.95, Y+d*.95, 38), (c*.6, Y+d*.6, 43), (a*.6, Y+b*.6, 43), roof, light)
        m.quad((0, Y, 43), (a*.6, Y+b*.6, 43), (c*.6, Y+d*.6, 43), (0, Y, 43), roof)
    for z in (43, 53):
        m.rings(0, Y, [(5.6, z), (5.6, z+.8, 183), (4.8, z+.8, 36), (4.8, z, 39)], 16)
    for k in range(4):
        x, y = turn(5.2, 0, k)
        m.course(x, Y+y, .4, 43, x, Y+y, .4, 57, [183, 39, 37, 39], 36)
    m.rings(0, Y, [(1.2, 43), (1.2, 53, 244)], 8)
    ball = [(5.3*cos(i*pi/12), 58+5.3*sin(i*pi/12)) for i in range(-6, 7)]
    m.rings(0, Y, ball[:1]+[(max(r, 0), z, c) for (r, z), c in zip(
        ball[1:], (26, 25, 24, 23, 22, 21, 20, 19, 18, 17, 16, 16), strict=True)], 24)
    # Round ducts, from the apron up to the wall.
    for x in (-14, 0, 14):
        for i, color in enumerate((68, 67, 66, 66, 67, 68, 71, 73, 75, 75, 73, 71)):
            (a, h), (b, k) = [(2.3*cos(j*pi/6), 2.3*sin(j*pi/6)) for j in (i, i+1)]
            low, high = [((x+q, Y+36-r*.6, 9+r*.8), (x+q, Y+16-r*.6, 24+r*.8)) for q, r in ((a, h), (b, k))]
            m.quad(low[0], low[1], high[1], high[0], color)
            m.quad((x, Y+36, 9), low[0], low[1], (x, Y+36, 9), 75)
    apron = [(-16.5, 8, 9, 9), (8, 14, 9, 4), (14, 44, 4, 1)]
    if short:
        apron = [(-.5, 28, 9, 9), (28, 31.5, 9, 0)]
    for y, Z, z, h in apron:
        m.quad((-30, y, z), (30, y, z), (30, Z, h), (-30, Z, h), 21 if short or y < 8 else facade(u, v))
        for x in (-30, 30):
            m.quad((x, y, 0), (x, Z, 0), (x, Z, h), (x, y, z), 24)
    return m


def arboretum():
    m = Landmark("arboretum")
    greenhouses(m, -48, 48)
    vault(m, -28, 27, -1, 9.5, 34, 41, 106, 108)
    violet_arch(m, -10, 9)
    return m


def red_bays():
    # A red frame on grey walls: a spine with three docking arms, whose ends hang over
    # the road, and a short bridge to the control block under its white arch.
    m = Landmark("red-bays")

    def box(x, X, y, Y, z, Z, sides, top):
        corners = [(x, y), (X, y), (X, Y), (x, Y)]
        for (a, b), (c, d), light in zip(corners, corners[1:]+corners[:1], (.86, .83, 1, .97), strict=True):
            m.quad((a, b, z), (c, d, z), (c, d, Z), (a, b, Z), sides, light)
        m.quad((x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z), top)
        m.quad((x, y, z), (X, y, z), (X, Y, z), (x, Y, z), 183)

    box(-46, -32, -28, 22, 29, 37, 183, 36)
    box(-45, -33, -27, 21, 0, 29, 25, 25)
    box(-32, -4, -14, 10, 29, 36.5, 183, 36)
    box(-33, -4, -11, 7, 0, 29, 25, 25)
    # A low annexe behind the bridge.
    box(-20, -3, -34, -10, 0, 17.5, 25, 23)
    box(-4, 12, -41, 36, 28.5, 36.5, 183, 36)
    box(-3.9, 11.9, -40.9, 35.9, 0, 28.5, 24, 24)
    for y in (-41, -9, 23):
        Y = y+13
        box(12, 45, y, Y, 28.5, 36.5, 183, 36)
        for e, light in ((y+.1, .86), (Y-.1, 1)):
            m.quad((11, e, 0), (28, e, 0), (44, e, 28.5), (11, e, 28.5), 24, light)
        m.quad((28, y+.1, 0), (28, Y-.1, 0), (44, Y-.1, 28.5), (44, y+.1, 28.5), 27)
        for a, b in ((y+1, y+5.5), (y+7.5, y+12)):
            m.quad((45.1, a, 29.3), (45.1, b, 29.3), (45.1, b, 35.7), (45.1, a, 35.7), 244)
        # The red foot runs the whole length of the arm.
        box(-4.2, 29, y-.3, Y+.3, 0, 4, 183, 181)
    # The rounded end of glass, floor to frame.
    for i in range(8):
        (x, y), (X, Y) = [(-39.5-5*cos(j*pi/8), 21+4*sin(j*pi/8)) for j in (i, i+1)]
        m.quad((x, y, 0), (X, Y, 0), (X, Y, 29), (x, y, 29), (6, 7, 8, 9, 10, 10, 11, 11)[i])
    arch = [(-2-14.2*cos(i*pi/12), 37+10*sin(i*pi/12)) for i in range(13)]
    for (y, z), (Y, Z) in pairwise(arch):
        low, high = 37+(z-37)*.8, 37+(Z-37)*.8
        a, b = -2+(y+2)*.86, -2+(Y+2)*.86
        m.quad((-42.5, y, z), (-35.5, y, z), (-35.5, Y, Z), (-42.5, Y, Z), 16)
        m.quad((-42.5, a, low), (-35.5, a, low), (-35.5, b, high), (-42.5, b, high), 24)
        for x in (-42.5, -35.5):
            m.quad((x, a, low), (x, y, z), (x, Y, Z), (x, b, high), 86)
    # The lawn at the foot of the front arm.
    lawn = [(-19, 36), (-19, 49), (-16, 54), (-11, 56), (4, 56), (14, 51), (20, 44), (22, 36)]
    for (x, y), (X, Y) in pairwise(lawn):
        m.quad((x, y, 0), (X, Y, 0), (X, Y, 2), (x, y, 2), 108)
        m.quad((0, 36, 2), (x, y, 2), (X, Y, 2), (0, 36, 2), 105)
    return m


def plant_wing(s, plain=False):
    # Both ends use the seven-row composite. The entire end moves as a
    # unit when there are additional links between the two buildings.
    m = Landmark("plant-front" if s > 0 else "plant-back")
    origin, inner = s*41-8, -16.8 if s > 0 else -21

    def pt(x, y, z):
        return s*x, origin+s*y, z

    def wing(v):
        return "view", lambda x, y, z: (370+s*(x-y+origin), v+s*(x+y-origin)/2)

    roof = "view", lambda x, y, z: (127+s*(x-y+origin), 176.5+s*(x+y-origin)/2-z)
    red, metal = wing(30.5), wing(115.5)
    wall = "view", lambda x, y, z: (370-s*(y-origin), 210+s*(y-origin)/2-z)
    end = "view", lambda x, y, z: (340+abs(x), 277+abs(x)/2-z)
    rear = "view", lambda x, y, z: (350+abs(x), 210-z)
    trim = "view", lambda x, y, z: (340+x, 64-z)
    lid = roof
    if plain:
        # The furnaces have no composite of their own, so inks stand in for it.
        red, metal, wall, end, rear, trim, lid = 179, 24, 147, 26, 147, 87, 19
    for side in (-1, 1):
        def at(x, y, z):
            return pt(side*x, y, z)

        m.quad(at(47, inner, 0), at(47, 22, 0), at(47, 22, 44), at(47, inner, 44), wall, 1 if side > 0 else 1.14)
        m.quad(at(0, inner, 0), at(47, inner, 0), at(47, inner, 44), at(0, inner, 44), end)
        m.quad(at(0, 22, 0), at(47, 22, 0), at(47, 22, 44), at(0, 22, 44), rear)
        m.quad(at(0, inner, 44), at(47, inner, 44), at(47, 0, 44), at(0, 0, 44), metal)
        m.quad(at(0, 0, 44), at(47, 0, 44), at(47, 22, 44), at(0, 22, 44), red)
        for a, c in enumerate((86, 20, 87), -10):
            m.quad(at(47.1, a, 0), at(47.1, a+1, 0), at(47.1, a+1, 44), at(47.1, a, 44), c)
        m.quad(at(47.1, 0, 26), at(47.1, 22, 26), at(47.1, 22, 44), at(47.1, 0, 44), 87)
        m.quad(at(34, 22.1, 26), at(47, 22.1, 26), at(47, 22.1, 44), at(34, 22.1, 44), trim, .57)
        m.quad(at(36, 22.2, 42), at(47, 22.2, 42), at(47, 22.2, 44), at(36, 22.2, 44), 31)
        m.quad(at(36, 20, 44.1), at(47, 20, 44.1), at(47, 22, 44.1), at(36, 22, 44.1), 32)
        m.quad(at(39, 20, 44.2), at(44, 20, 44.2), at(44, 22, 44.2), at(39, 22, 44.2), 30)

        def fin(x, y, z):
            depth, across = s*(origin-y)+inner, abs(x-2)-12
            return 202+across-depth, 153+(across+depth)/2-z

        def cap(x, y, z):
            x, y = x+side*s*.2, y-s*.2
            return fin(x, y, z) if side < 0 else (160+x-y, 160+(x+y)/2-z)

        def corner(x, y, z):
            return 2+side*s*(12+x), origin+s*(inner-y), z

        depths = [0, 3.25, 7.875, 12]
        for row, (y, Y) in enumerate(pairwise(depths)):
            x, X = 15.625-Y, 0 if row == 2 else 15.625-depths[row+2]
            m.quad(corner(0, y, 44), corner(x, y, 44), corner(x, Y, 44), corner(0, Y, 44), 24 if plain else ("view", cap))
            for along in (False, True):
                def a(z):
                    return corner(x, Y, z)

                def b(z):
                    return corner(X, Y, z) if along else corner(x, y, z)

                light = (.86 if s > 0 else 1) if along else (.83 if s*side > 0 else .97)
                m.quad(a(0), b(0), b(3), a(3), 147, light)
                exposed = side < 0 and s < 0
                top, base = 43 if side > 0 and s > 0 and not along else 44, 14 if exposed else 3
                if exposed:
                    m.quad(a(3), b(3), b(base), a(base), 227 if plain else ("view", fin), light)

                # Keep each upright inside its four columns of the picture.
                def panel(u, v, z):
                    U, V = fin(u, v, z)
                    if exposed and z == base:
                        return U, V
                    left = 206-8*row+(0 if along else 4)
                    low = 2.5 if row == 2 and along and z == base else .5
                    return min(left+3.5, max(left+low, U)), min(154.5, max(118.5, V))

                m.quad(a(base), b(base), b(top), a(top), (227 if along else 225) if plain else ("view", panel), light)
                if top < 44:
                    m.quad(a(top), b(top), b(44), a(44), 24 if plain else ("view", cap), light)

    # Column, foot and head of the glazing at each knot of the curved wall.
    bays = [(71, 170.5, 148.5), (64, 175, 153), (59, 180, 158), (58, 185, 163), (60, 191, 169),
            (63, 196.75, 176.5), (65, 199.25, 169), (67, 201.75, 167.33), (68, 202.31, 166.5),
            (75, 206.25, 169.03), (77, 206.97, 169.75), (84, 209.5, 176.56), (86, 209.67, 178.5),
            (90, 210, 187.75), (98, 213.25, 191.5), (114, 212.25, 190.45), (117, 211.79, 190.25),
            (127, 210.25, 188.29), (131, 208.75, 187.5), (133, 208, 186), (139, 204.5, 182.5)]

    def bay(knot, z):
        u, foot, _ = knot
        return pt(foot-187.5+(u-105)/2, foot-165.5-(u-105)/2, z)

    back = "view", lambda x, y, z: (min(131, max(99, 127+abs(x)-s*(y-origin))), 206-.7*z)
    for i, (a, b) in enumerate(pairwise(bays)):
        hidden = b[1] < 196
        arch = 63 <= a[0] < 90 and not hidden
        pier = b[0] in (63, 98, 139) or i == 0
        l, r = bay(a, a[1]-a[2]), bay(b, b[1]-b[2])
        pane = (225 if a[0] < 98 else 228) if plain else back if hidden else roof
        m.quad(bay(a, 0), bay(b, 0), r, l, 146 if pier else pane)
        m.quad(l, r, bay(b, 44), bay(a, 44), 146 if arch else 87)
        m.quad(pt(0, 22, 44), bay(a, 44), bay(b, 44), pt(0, 22, 44), metal if arch else red)
    y = origin+s*32
    m.course(0, y, 13, 44, 0, y, 13, 49, [146, 87, 146, 87], 146)
    m.course(0, y, 12, 49, 0, y, 12, 56, [147, 86, 195, 87], lid)
    profile = [(44, 1.18), (48, 1), (55, .87), (62, .87), (68, .97), (70, 1), (70, .88), (65, .83), (47, .75)]
    stack = -5.9+s*41

    def ring(j, r, z):
        return 2+s*11*r*cos(j*pi/16), stack+s*17*r*sin(j*pi/16), z

    def ledge(j, r):
        x, y, z = ring(j, r, 44.08)
        return x, max(16.2, y) if s > 0 else min(-28, y), z

    for i in range(32):
        skin = [87, 147, 244, 110, 244, 87, 86, 145, 85, 86, 87, 244, 87, 87, 146, 87][i//2]
        m.quad(ledge(i, 1), ledge(i+1, 1), ledge(i+1, 1.34), ledge(i, 1.34), 146, .8)
        for j, ((z, r), (Z, R)) in enumerate(pairwise(profile)):
            color = [skin, skin, skin, skin, 145, 195, 87, 244][j]
            m.quad(ring(i, r, z), ring(i+1, r, z), ring(i+1, R, Z), ring(i, R, Z), color, 1+.12*sin((i+.5)*pi/16))
        m.quad((2, stack, 47), ring(i, .75, 47), ring(i+1, .75, 47), (2, stack, 47), 244)
    return m


def plant_link(plain=False):
    m = Landmark("plant-link")
    lo, hi = -28, 16.2
    wall = "wall", lambda x, y, z: (370-y, 210-z)
    roof = "roof", lambda x, y, z: (370+x-y, 115.5+(x+y)/2)
    if plain:
        wall, roof = 26, 24
    for s in (-1, 1):
        x = 2+12*s
        m.quad((x, lo, 0), (x, hi, 0), (x, hi, 44), (x, lo, 44), wall)
        m.quad((2, lo, 44), (2, hi, 44), (x, hi, 44), (x, lo, 44), roof, .85)
        for dx in (6, 10):
            a = 2+dx*s
            b = a+s*1.5
            m.quad((a, lo, 44.2), (a, hi, 44.2), (b, hi, 44.2), (b, lo, 44.2), 22)

    def pipe(i, y):
        return 2+5*cos(i*pi/8), y, 47+5*sin(i*pi/8)

    for i, c in enumerate([244, 87, 86, 145, 85, 86, 87, 244]*2):
        m.quad(pipe(i, lo-5.4), pipe(i, hi+5.4), pipe(i+1, hi+5.4), pipe(i+1, lo-5.4), c)
    return m


def terraces():
    m = Landmark("terraces")
    profile, paints = [(-46, 0)], []
    for i in range(4):
        y, z = -46+10*i, 34+16*i
        profile.extend([(y, z), (y, z+6), (y+1, z+9), (y+3, z+11), (y+5, z+12), (y+10, z+12)])
        paints.extend([79 if i else 80, 9, 8, 7, 6, 77])
    profile.extend([(6, 94), *((-y, z) for y, z in reversed(profile[:-1]))])
    paints.extend([77, *reversed(paints)])
    for ((y, z), (Y, Z)), paint in zip(pairwise(profile), paints, strict=True):
        if paint == 77:
            for x, X in pairwise((-47, -27, -8, 11, 31)):
                m.cream((x, y, z), (X, y, z), (X, Y, Z), (x, Y, Z))
        else:
            m.quad((-47, y, z), (31, y, z), (31, Y, Z), (-47, Y, Z), paint)
        if y != Y:
            for x in (-47, 31):
                m.quad((x, y, 0), (x, Y, 0), (x, Y, Z), (x, y, z), 86)
    ribs = [(-48, 0)]
    for i in range(4):
        ribs.extend([(-48+i*10, 48+i*16), (-38+i*10, 48+i*16)])
    ribs.extend([(8, 96), *((-y, z) for y, z in reversed(ribs[:-1]))])
    for x in range(-48, 29, 19):
        for (y, z), (Y, Z) in pairwise(ribs):
            if y == Y:
                m.quad((x, y, z), (x+4, y, z), (x+4, y, Z), (x, y, Z), 79)
                continue
            m.cream((x, y, z), (x+4, y, z), (x+4, Y, z), (x, Y, z))
            for a in (x, x+4):
                m.quad((a, y, 0), (a, Y, 0), (a, Y, z), (a, y, z), 86)
    return m


def senate():
    m = Landmark("senate")

    def bay(a, b, top, picture, w, h):
        def project(x, y, z):
            return 0 if (x, y) == a[:2] else w, 0 if z == top else h

        m.quad(a, b, (*b[:2], top), (*a[:2], top), (picture, project))

    def drum(x, rx, ry, z, Z, color, cap=False):
        def p(i, h):
            return x+rx*cos(i*pi/24), ry*sin(i*pi/24), h

        for i in range(48):
            m.quad(p(i, z), p(i+1, z), p(i+1, Z), p(i, Z), color(i) if callable(color) else color)
            if cap:
                for k, K in pairwise((0, .3, .65, 1)):
                    m.cream(*[(x+rx*q*cos(j*pi/24), ry*q*sin(j*pi/24), Z) for q, j in ((k, i), (K, i), (K, i+1), (k, i+1))])

    def stone(i):
        # The wall is pale towards +Y and dark towards +X.
        return 80 if 8 <= i < 30 else 83 if i < 40 else 85

    drum(-23, 68, 74, 0, 10, stone)
    drum(-23, 69, 75, 10, 12, 86)
    drum(-23, 70, 76, 12, 16, lambda i: 78 if 6 <= i < 30 else 81, True)
    for s in (-1, 1):
        def p(i, r, z):
            return 80-r*cos(i*pi/32), s*(28+r*sin(i*pi/32)), z

        for i in range(16):
            bay(p(i, 52, 0), p(i+1, 52, 0), 20, "arcade", 8, 16)
            x, y, _ = p(i, 51.9, 0)
            m.course(x, y, 1, 0, x, y, .8, 20, [82, 83, 79, 81], 80)
            bay(p(i, 82, 0), p(i+1, 82, 0), 20, "ribbon", 7, 14)
            for r in (52, 82):
                m.quad(p(i, r, 20), p(i+1, r, 20), p(i+1, r, 21), p(i, r, 21), 79)
            m.cream(p(i, 52, 21), p(i, 82, 21), p(i+1, 82, 21), p(i+1, 52, 21))
        m.quad(p(0, 52, 0), p(0, 82, 0), p(0, 82, 21), p(0, 52, 21), 85)
        for y in range(80, 110, 5):
            bay((80, s*y, 0), (80, s*(y+5), 0), 20, "ribbon", 7, 14)
            m.course(80, s*y, .8, 0, 80, s*y, .8, 20, [82, 83, 79, 81], 80)
        m.quad(p(16, 52, 20), p(16, 82, 20), p(16, 82, 21), p(16, 52, 21), 80)

    # The curved hall between the wings, with a step up to the round tower.
    def front(i, z, r=0):
        return 22+(34-r)*cos(i*pi/32), (46-r)*sin(i*pi/32), z

    for i in range(-14, 14):
        bay(front(i, 0), front(i+1, 0), 17, "arcade", 8, 16)
        x, y, _ = front(i, 0)
        m.course(x, y, .9, 0, x, y, .8, 17, [82, 83, 79, 81], 80)
        for z, Z, r in ((17, 19, -1), (19, 21, 5)):
            m.quad(front(i, z, r), front(i+1, z, r), front(i+1, Z, r), front(i, Z, r), 79 if i > 3 else 82)
            inner = r+(6 if z == 17 else 14)
            m.cream(front(i, Z, r), front(i+1, Z, r), front(i+1, Z, inner), front(i, Z, inner))

    for s in (-1, 1):
        for i in range(4):
            # A thin steel buttress climbs to the tower in four steps.
            y, Y, Z = s*(25-2.5*i), s*(22.5-2.5*i if i < 3 else 12), (31, 39, 48, 56)[i]
            m.quad((3, y, 16), (7, y, 16), (7, y, Z), (3, y, Z), 188)
            m.quad((3, y, Z), (7, y, Z), (7, Y, Z), (3, Y, Z), 22)
            for x in (3, 7):
                m.quad((x, y, 16), (x, Y, 16), (x, Y, Z), (x, y, Z), 146)
    drum(22, 20.5, 19.5, 16, 56, lambda i: 86 if i < 6 or i >= 42 else 80 if 9 <= i < 30 else 83)

    def pane(i):
        return 22+20.7*cos(i*pi/24), 19.7*sin(i*pi/24), 16

    for i in range(-6, 6, 2):
        bay(pane(i), pane(i+2), 56, "glazing", 7, 10)
    drum(22, 21.5, 20.5, 56, 58, 77, True)
    drum(22, 16, 15, 58, 62, 133)
    drum(22, 17, 16, 62, 64, 79, True)

    # The top of the silver dome stays at 72.
    m.rings(22, 0, [(8.5, 64), (9, 66, 25), (8, 68.5, 21), (5.5, 70.8, 19), (2.5, 71.8, 17), (0, 72, 16)], 24)
    for y in (-10.5, 10.5):
        for t in (-.8, .8):
            m.quad((19, y+t, 64), (25, y+t, 64), (22.6, y+t, 78), (21.4, y+t, 78), 188 if y > 0 else 191)
        for a, b in ((19, 21.4), (25, 22.6)):
            m.quad((a, y-.8, 64), (a, y+.8, 64), (b, y+.8, 78), (b, y-.8, 78), 189)
    m.course(10, -2, .8, 64, 10, -2, .35, 86, [192, 191, 188, 189], 188)
    for s in (-1, 1):
        m.course(56, 15*s, 4.5, 0, 56, 15*s, 3.5, 14, [82, 85, 79, 83], 77)
        m.span(48, 61, [(10*s, 13), (10*s, 18), (22*s, 22), (25*s, 22), (25*s, 13)], [80, 77, 77, 80], 85)
    m.span(40, 60, [(-12, 11), (-12, 18), (12, 18), (12, 11)], [80, 77, 80], 85)
    for s in (-1, 1):
        m.cream((48, 10*s, 18.15), (61, 10*s, 18.15), (61, 22*s, 22.15), (48, 22*s, 22.15))
        m.cream((48, 22*s, 22.15), (61, 22*s, 22.15), (61, 25*s, 22.15), (48, 25*s, 22.15))
    m.cream((40, -12, 18.1), (60, -12, 18.1), (60, 12, 18.1), (40, 12, 18.1))
    return m


def senate_road():
    # CITY 776: the end of the drive, under the gate. Repeat eight clean units of its own picture along it.
    m = Landmark("tile-776")
    for x in range(-16, 16, 8):
        def paint(a, b, z, x=x):
            return 32+(a-x-4)-b, 32+(a-x-4+b)/2-z

        for y, Y in ((-16, -11), (-11, 11), (11, 16)):
            m.quad((x, y, 2), (x+8, y, 2), (x+8, Y, 2), (x, Y, 2), ("tile", paint))
    m.course(0, 0, 16, 0, 0, 0, 16, 2, 26)
    m.course(8, -14.5, .5, 2, 8, -14.5, .4, 17, [22, 21, 18, 20], 18)
    m.course(8, -13.5, .9, 16.6, 8, -13.5, .9, 17.4, 18, 17)
    m.course(8, -11.8, .9, 16.6, 8, -11.8, .9, 17.4, 18, 17)
    return m


def watchtower():
    m = Landmark("watchtower")
    m.course(0, -16, 14.3, 0, 0, -16, 14.3, 27, [27, 87, 26, 26], 23)
    m.course(0, -16, 13, 27, 0, -16, 13, 110, [27, 87, 26, 26])
    for k in range(4):
        def p(u, z):
            x, y = turn(u, -13.2, k)
            return x, y-16, z

        m.quad(p(-5, 86), p(5, 86), p(11, 110), p(-11, 110), 11 if k % 2 else 8)
    m.course(0, -16, 15, 110, 0, -16, 16, 112, 147, 23)
    m.span(-10, 10, [(-5, 64), (-5, 70), (28, 67), (28, 65), (0, 64)], [26, 23, 26, 27], 26)
    return m


def approach(full):
    m = Landmark("approach-full" if full else "approach")
    y = 16 if full else 0
    if full:
        m.span(-30, 30, [(-32, 0), (-32, 10), (-8, 10), (0, 5), (0, 0)], [26, 23, 20, 24], 26)
        for x in (-14, 0, 14):
            m.course(x, -10, 2, 10, x, -31, 1, 25, [74, 72, 68, 66], 68)
    for x, picture in [(-16, "left"), (16, "right")]:
        ramp = picture, facade(32-x+y, 32-(x+y)/2)[1]
        m.span(x-16, x+16, [(y-16, 0), (y-16, 5), (y+16, 1), (y+16, 0)], [24, ramp, 24], 26)
    return m


def furnace():
    # The same works as the plant: a row of rear halls, joined by links, that ends in a front hall.
    # Each hall stands on the map cell of its stack.
    def named(name, *sources):
        m = Landmark(name)
        for part, dy, keep in sources:
            for points, paint, uv, light in part.faces:
                if keep(points):
                    m.faces.append((tuple((x, y+dy, z) for x, y, z in points), paint, uv, light))
        return m

    def core(name, x, y, Y, z):
        # Out of sight inside a hall.
        m = Landmark(name)
        m.span(-x, x, [(y, 1), (y, z), (Y, z), (Y, 1)], 26, 26)
        return m

    def glazing(points):
        return min(y for _, y, _ in points) > 54.5 and max(z for *_, z in points) <= 44

    front, rear = plant_wing(1, True), plant_wing(-1, True)
    yield core("furnace-spine", 9, -30, 30, 30)
    yield core("furnace-hall", 28, -4, 14, 40)
    yield named("furnace-stack-64", (rear, 64, lambda p: True))
    yield named("furnace-stack-70", (front, -32, lambda p: not glazing(p)))
    # The rear of a bank with one stack only. No code places it yet. furnaceBank() needs, after the hall:
    #   citylandmarks.js:  if(depth===4)addLandmark(shape,authored('furnace-rear'),0,y);
    #   citylandmarks.cpp: if (depth == 4) append(m, authored("furnace-rear"), offset);
    back = named("furnace-rear", (rear, 64, lambda p: max(z for *_, z in p) <= 44.1 and min(y for _, y, _ in p) <= -14.9))
    # A little smaller than the front hall, so that no two walls or roofs share a plane.
    back.faces = [(tuple((x*.99, y, z*.99) for x, y, z in points), *rest) for points, *rest in back.faces]
    yield back
    yield named("furnace-entry", (front, -32, glazing))
    yield named("furnace-pipe", (plant_link(True), 64, lambda p: True))


def terminal_wing():
    m = Landmark("terminal-wall")
    m.span(-96, 96, [(-15, 0), (-15, 77), (-13, 80), (13, 80), (15, 77), (15, 0)], [27, 24, 23, 24, 27], 26)
    yield m
    m = Landmark("terminal-bay")
    # A pylon in the middle of the bay carries two wings, which sweep back and up.
    m.course(0, 3, 13, 78, 0, 3, 13, 92, 27, 24)
    m.quad((-13, 17, 20), (13, 17, 20), (13, 17, 95), (-13, 17, 95), 26)
    m.quad((-13, 15, 20), (13, 15, 20), (13, 17, 20), (-13, 17, 20), 27)
    for x in (-13, 13):
        m.quad((x, 15, 20), (x, 17, 20), (x, 17, 95), (x, 15, 95), 27)

    def edge(t, s, front, low=0):
        x, rise = s*(13+51*t), 14*t*t-low
        return (x, 18-28*t**1.1, 95+rise) if front else (x, -15+2*t, 96+rise)

    m.quad((-13, -15, 96), (13, -15, 96), (13, 18, 95), (-13, 18, 95), 23)
    m.quad((-13, -15, 92), (13, -15, 92), (13, 18, 91), (-13, 18, 91), 87)
    for y, z in ((-15, 96), (18, 95)):
        m.quad((-13, y, z-4), (13, y, z-4), (13, y, z), (-13, y, z), 26)
    for s in (-1, 1):
        for i in range(8):
            t, u = i/8, (i+1)/8
            for low, ink in ((0, 23), (4, 87)):
                m.quad(edge(t, s, False, low), edge(u, s, False, low), edge(u, s, True, low), edge(t, s, True, low), ink)
            for front in (False, True):
                m.quad(edge(t, s, front, 4), edge(u, s, front, 4), edge(u, s, front), edge(t, s, front), 26)
        m.quad(edge(1, s, False, 4), edge(1, s, True, 4), edge(1, s, True), edge(1, s, False), 26)
        # A strut holds each wing on the wall.
        m.course(s*34, -9, 4, 80, s*40, -9, 3, 97, [27, 26, 24, 26])
        # Lamps along the rear edge, glass and gilded rails on both faces of the wall.
        m.course(s*38, -13, 4, 97, s*38, -13, 5, 104, 73, 69)
        for y in (-15.2, 15.2):
            for d in (15, 25, 36, 47):
                m.quad((s*d-3, y, 7), (s*d+3, y, 7), (s*d+3, y, 30+d/2), (s*d-3, y, 30+d/2), 225)
        for y in (-15.4, 15.4, 17.2):
            for z in (64, 67):
                m.quad((0, y, z), (s*(13 if y > 16 else 64), y, z), (s*(13 if y > 16 else 64), y, z+3), (0, y, z+3),
                       73 if z == 64 else 69)
    m.course(0, -13, 5, 95, 0, -13, 7, 105, 73, 69)
    for i in range(24):
        (x, z), (X, Z) = [(8*sin(j*pi/12), 83+8*cos(j*pi/12)) for j in (i, i+1)]
        m.quad((0, 17.2, 83), (x, 17.2, z), (X, 17.2, Z), (0, 17.2, 83), 71)
    for x in (-3, 0, 3):
        m.quad((x-.6, 17.4, 78), (x+.6, 17.4, 78), (x+.6, 17.4, 88), (x-.6, 17.4, 88), 18 if x else 75)
    for y in (-15.3, 15.3):
        m.quad((-11, y, 6), (11, y, 6), (11, y, 20), (-11, y, 20), 224)
    yield m


def parts():
    for t in (142, 159, 226, 413, 469, 607, 717, 718, 751):
        yield landing(t)
    for t in (481, 483, 489, 491):
        yield blue_vault(t)
    for t in (400, 409):
        yield cross_link(t)
    yield roof_slats()
    # Levels 1..9 can be occupied above the ground, including broken stacks.
    for levels in range(1, 10):
        yield lantern(levels, False)
        if levels >= 2:
            yield lantern(levels, True)
    yield green_spire()
    yield warehouse()
    yield block()
    yield skylights()
    yield cooling_stack()
    for levels in range(1, 10):
        yield plinth(levels)
    yield plinth(2, True)
    yield from works()
    yield from beds()
    yield garden(True)
    yield garden(False)
    yield small_hangar()
    for levels in range(2, 10):
        yield white_hall(levels)
    for levels in (5, 7):
        yield glass_spire(levels)
    yield glass_plinth()
    yield pitched("glass-base", [(-37, 26), (-25, 26), (-24, 29), (-13, 32), (0, 33),
                                 (13, 32), (24, 29), (25, 26), (37, 26)], 16, 139, 69.5, 11)
    yield stepped_hall()
    yield large_hangar()
    yield broadcast(False)
    yield broadcast(True)
    yield from rotunda()
    yield concourse()
    yield hospital()
    yield house(False)
    yield house(True)
    yield gold_spire()
    yield from podium()
    yield terminal(False)
    yield terminal(True)
    yield arboretum()
    yield red_bays()
    yield plant_wing(1)
    yield plant_wing(-1)
    yield plant_link()
    yield terraces()
    yield senate()
    yield senate_road()
    yield watchtower()
    yield approach(False)
    yield approach(True)
    yield from furnace()
    yield from terminal_wing()


if __name__ == "__main__":
    export("city-landmarks.glb", parts())

"""Cut a finished suit to a body.

Every point of a suit is described by where it lies on the average trooper:
which way round him, how far along, and how high above his undersuit. The same
description is then read on another body. Plates keep their layout and
thickness, the undersuit follows the new shape, and any two parts cut to one
body still meet, because the seams move by the same rule.

`ROOM` is the space left between skin and undersuit, in model units."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
import bodysuit_parts as old  # noqa: E402

from fit import ANGLES, Tube  # noqa: E402

# How much each finished suit was stretched front to back. Helmets differ.
DEPTH = old.DEPTH
HELMET_DEPTH = {"megapol": 1.12, "marsec": 1.04, "xcom-disruptor": 1.0}
# Scale and lift for a helmet modelled tighter than a real skull.
HELMET = {"xcom-disruptor": (1.10, 0.45)}
# Undersuit left free between groin plate and thigh guards that nearly touch.
CREASE = {"xcom-disruptor": 0.15}
# How far chest plates that stand proud of a man's chest are drawn in on women,
# whose bust already fills them.
PODS = {"megapol": 0.35, "marsec": 0.4, "xcom-disruptor": 0.6}
ROOM = {"skin": 0.14, "limb": 0.17, "bust": 0.10, "belly": 0.14, "groin": {"male": 0.42, "female": 0.14}}


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def through(x, y):
    """Monotone curve through points, straight beyond the ends."""
    x, y = np.array(x, float), np.array(y, float)
    h, s = np.diff(x), np.diff(y) / np.diff(x)
    m = np.r_[s[0], 2 * s[:-1] * s[1:] / (s[:-1] + s[1:]), s[-1]]

    def at(v):
        i = np.clip(np.searchsorted(x, v) - 1, 0, len(h) - 1)
        t = (np.clip(v, x[0], x[-1]) - x[i]) / h[i]
        inside = (2 * t**3 - 3 * t**2 + 1) * y[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i] + (3 * t**2 - 2 * t**3) * y[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]
        return inside + np.minimum(0, v - x[0]) * m[0] + np.maximum(0, v - x[-1]) * m[-1]
    return at


def average():
    """The bodysuit all suits share, as tubes. Plate heights are above it."""
    levels = np.linspace(old.TRUNK[0][0], old.TRUNK[-1][0], 80)
    rows, mids = [], []
    for z in levels:
        cy = old.curve(old.TRUNK, z)[2]
        p = np.array([old.skin(u, z) for u in range(0, 360, 3)])[:, :2] - (0, cy)
        rows.append(np.interp(ANGLES, np.unwrap(np.arctan2(p[:, 0], -p[:, 1])), np.hypot(*p.T), period=2 * np.pi))
        mids.append((0, cy))
    limbs = {}
    for keys, tone, bones in ((old.SLEEVE, old.arm_tone, ("upperarm", "forearm")), (old.STOCKING, old.leg_tone, ("thigh", "shin"))):
        for k, bone in enumerate(bones):
            v = np.linspace(0, 1, 40)
            limbs[bone] = Tube(v, np.zeros((40, 2)), np.array([[old.curve(keys, max(0.02, (k + t) / 2))[0] * tone((k + t) / 2, a) for a in ANGLES] for t in v]))
    return Tube(levels, mids, rows), limbs


def pieces(points, faces):
    """Number the loose piece each point belongs to."""
    _, same = np.unique(np.round(points, 3), axis=0, return_inverse=True)
    same = same.ravel()
    group = np.arange(same.max() + 1)
    edges = same[np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]]])]
    while True:
        low = np.minimum(group[edges[:, 0]], group[edges[:, 1]])
        new = group.copy()
        np.minimum.at(new, edges[:, 0], low)
        np.minimum.at(new, edges[:, 1], low)
        new = new[new]
        if (new == group).all():
            break
        group = new
    return group[same]


def middle(points, weights, faces):
    """Point masks of the narrow plates that hang from the hips between the
    legs, front and back."""
    piece, hips, out = pieces(points, faces), weights.get("hips", np.zeros(len(points))), []
    for k in np.unique(piece):
        i = piece == k
        lo, hi = points[i].min(0), points[i].max(0)
        if hips[i].min() > 0.99 and lo[2] < 13 and 0.5 < hi[0] < 1.4 and abs(lo[0] + hi[0]) < 0.1:
            out.append(i)
    return out


def draped(fit, share=0.75):
    """The trunk a woman's breastplate is cut to. It curves over the bust as
    one form and falls towards the waist, instead of tucking in under it. The
    sides keep the body's own waist."""
    t, m = fit.trunk, fit.marks
    z, front = t.levels, np.maximum(0, np.cos(ANGLES))
    lean = t.centres[:, 1:] * np.cos(ANGLES)
    out = t.radius - lean  # How far forward of one upright line.
    top = fit.bones["upperarm_l"][1][2]
    use = (z > m["crotch"] + 0.5) & (z < top + 0.3)
    full = out.copy()
    for k in np.nonzero(front > 0.05)[0]:
        ring = []
        for q in zip(z[use], out[use, k]):
            while len(ring) > 1 and (ring[-1][0] - ring[-2][0]) * (q[1] - ring[-2][1]) >= (ring[-1][1] - ring[-2][1]) * (q[0] - ring[-2][0]):
                ring.pop()
            ring.append(q)
        full[use, k] = np.interp(z[use], *np.array(ring).T)
    fade = smooth(m["crotch"] + 0.5, m["waist"], z) * (1 - smooth(m["bust"] + 0.8, top + 0.3, z))
    new = out + (full - out) * share * fade[:, None] * front**0.7
    # Round the crest, without going inside the body.
    soft = new
    for _ in range(14):
        p = np.pad(soft, ((1, 1), (0, 0)), "edge")
        soft = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        soft = (np.roll(soft, 1, 1) + 2 * soft + np.roll(soft, -1, 1)) / 4
    w = (fade[:, None] * np.sqrt(front))
    new = np.maximum(new * (1 - w) + soft * w, out)
    return Tube(z, t.centres, new + lean)


class Refit:
    def __init__(self, fit):
        self.fit, self.bones = fit, fit.bones
        self.trunk, self.limbs = average()
        self.onto = draped(fit) if fit.person["sex"] == "female" else fit.trunk
        b, marks = self.bones, fit.marks
        self.height = through([12.35, 13.2, 15.8, 18.7, 20.1, 21.1, 22.3], [marks["crotch"], b["thigh_l"][1][2], marks["waist"], marks["bust"], b["upperarm_l"][1][2], b["neck"][1][2], b["head"][1][2] - 0.2])
        self.helmet, self.free, self.pods = (1.0, 0.0), 0.0, 0.0
        self.gap = np.clip(b["thigh_l"][1][0] / old.LIMBS["thigh"][1][0], 0.85, 1.1)
        self.marks, self.sex = marks, fit.person["sex"]

    def room(self, angle, z):
        front = np.maximum(0, np.cos(angle))
        near = lambda at, size: np.exp(-(((z - at) / size) ** 2))
        m = self.marks
        return ROOM["skin"] + ROOM["bust"] * front**2 * near(m["bust"], 1.6) + ROOM["belly"] * front * near((m["waist"] + m["crotch"]) / 2, 1.8) + ROOM["groin"][self.sex] * front**10 * near(m["crotch"] + 0.55, 0.95)

    @staticmethod
    def swap(flat, was, now, room, thick=1.0):
        """Move flat offsets from one tube's surface to another's.

        was and now give the radius for an angle. The angle is first evened out
        for width and depth, so a front plate stays on the front of a body that
        is deeper than it is wide."""
        size = lambda f: (f(np.pi / 2), (f(0.0) + f(np.pi)) / 2)
        (wx, wy), (nx, ny) = size(was), size(now)
        far = np.hypot(flat[:, 0], flat[:, 1])
        a = np.arctan2(flat[:, 0], -flat[:, 1])
        b = np.arctan2(flat[:, 0] / wx * nx, -flat[:, 1] / wy * ny)
        r0, r1 = was(a), now(b)
        r1 = r1 + room(b)
        lift = far - r0
        r = np.where(lift > 0, r1 + lift * thick, r1 * far / r0)
        return np.stack([np.sin(b), -np.cos(b)], 1) * r[:, None]

    def on_trunk(self, p):
        z = self.height(p[:, 2])
        lo, hi = self.trunk.levels[[0, -1]]
        v0 = np.clip(p[:, 2], lo, hi)
        v1 = np.clip(z, *self.fit.trunk.levels[[0, -1]])
        c0, c1 = self.trunk.centre(v0), self.fit.trunk.centre(v1)
        ones = np.ones(len(p))
        flat = self.swap(p[:, :2] - c0, lambda a: self.trunk(a * ones, v0), lambda a: self.onto(a * ones, v1), lambda a: self.room(a, z), 1 - self.pods * smooth(0.0, 1.0, -p[:, 1]) * np.exp(-(((z - self.marks["bust"]) / 1.5) ** 2)))
        return np.c_[flat + c1, z]

    def on_limb(self, p, bone, side):
        x = 1 if side == "l" else -1
        a0, b0 = (np.array(q, float) * (x, 1, 1) for q in old.LIMBS[bone][1:])
        _, a1, b1 = self.bones[f"{bone}_{side}"]
        (d0, f0, s0), (d1, f1, s1) = self.fit.frame(a0, b0), self.fit.frame(a1, b1)
        l0, l1 = np.linalg.norm(b0 - a0), np.linalg.norm(b1 - a1)
        q = p - a0
        along = q @ d0 / l0
        t0, t1 = self.limbs[bone], self.fit.limbs[f"{bone}_{side}"]
        v0, v1 = np.clip(along, *t0.levels[[0, -1]]), np.clip(along, *t1.levels[[0, -1]])
        ones = np.ones(len(p))
        flat = self.swap(np.stack([q @ s0, -(q @ f0)], 1), lambda a: t0(a * ones, v0), lambda a: t1(a * ones, v1), lambda a: ROOM["limb"])
        # Past the ends a plate keeps its own size: a shoulder cap stays round.
        down = np.clip(along, 0, 1) * l1 + (along - np.clip(along, 0, 1)) * l0
        return a1 + down[:, None] * d1 + flat[:, :1] * s1 - flat[:, 1:] * f1

    def on_chain(self, p, upper, lower, side):
        knee = np.array(old.LIMBS[lower][1], float) * (1 if side == "l" else -1, 1, 1)
        k = smooth(-0.7, 0.7, knee[2] - p[:, 2])[:, None]
        return self.on_limb(p, upper, side) * (1 - k) + self.on_limb(p, lower, side) * k

    def on_head(self, p):
        m = self.fit.head
        size, lift = self.helmet
        return ((p - (0, 0.18, 24.15)) * size + (0, 0, lift)) * m["scale"] + m["centre"]

    def on_hand(self, p, side):
        x = 1 if side == "l" else -1
        at = np.array(old.LIMBS["hand"][1], float) * (x, 1, 1)
        bone = self.bones[f"hand_{side}"]
        return (p - at) * self.fit.hand + bone[1]

    def on_foot(self, p, side):
        x = 1 if side == "l" else -1
        at = np.array(old.LIMBS["foot"][1], float) * (x, 1, 1)
        to, m = self.bones[f"foot_{side}"][1], self.fit.foot
        y = m["heel"] + (p[:, 1] - 1.32) * m["length"] / 4.20
        z = np.where(p[:, 2] < at[2], p[:, 2] * to[2] / at[2], p[:, 2] - at[2] + to[2])
        return np.c_[(p[:, 0] - at[0]) * m["width"] + to[0], y, z]

    @staticmethod
    def stiffen(was, now, faces, size=1.7):
        """Keep small fittings, such as buckles, bosses and tubes, in shape.

        Each loose piece shorter than `size` is moved, turned and scaled as a
        whole instead of being bent. Also returns the turn given to each
        point's piece, or NaN where the piece was bent."""
        piece, out = pieces(was, faces), now.copy()
        turns = np.full((len(was), 3, 3), np.nan)
        for k in np.unique(piece):
            i = piece == k
            if i.sum() < 4 or np.ptp(was[i], 0).max() > size:
                continue
            a, b = was[i] - was[i].mean(0), now[i] - now[i].mean(0)
            u, s, v = np.linalg.svd(a.T @ b)
            flip = np.diag([1, 1, np.sign(np.linalg.det(u @ v))])
            scale = np.clip((s * np.diag(flip)).sum() / max(1e-9, (a**2).sum()), 0.85, 1.1)
            out[i] = a @ (u @ flip @ v) * scale + now[i].mean(0)
            turns[i] = u @ flip @ v
        return out, turns

    def crease(self, points, weights, faces, depth, plate):
        """Turn the inner edge of each front thigh guard outwards, in place,
        until `free` units of undersuit show beside the groin plate."""
        part = lambda i: {k: v[i] for k, v in weights.items()}
        put = self(points[plate], part(plate), depth)
        low, high, piece = put[:, 2].min(), put[:, 2].max(), pieces(points, faces)
        steps = np.linspace(low, high, 12)
        wide = np.array([abs(put[abs(put[:, 2] - z) < 0.45, 0]).max(initial=0) for z in steps])
        a, b = (np.array(q) for q in old.LIMBS["thigh"][1:])
        for side, x in (("l", 1), ("r", -1)):
            thigh = weights.get(f"thigh_{side}", np.zeros(len(points))) > 0.99
            axis = a + ((a[2] - points[:, 2]) / (a[2] - b[2]))[:, None] * (b - a)
            flat = (points - axis * (x, 1, 1))[:, :2] * (x, 1)
            turn, far = np.arctan2(flat[:, 0], -flat[:, 1]), np.hypot(*flat.T)
            front = [piece == k for k in np.unique(piece[thigh]) if abs(turn[piece == k]).max() < 1.7 and points[piece == k, 2].max() > 12.5]
            if not front:
                continue
            g = max(front, key=lambda i: np.ptp(turn[i]))
            lo, hi = turn[g].min(), turn[g].max()
            worn = np.any([i for i in front if turn[i].min() >= lo and turn[i].max() <= hi], 0)
            for trim in np.arange(0, 0.5, 0.04):
                t = hi - (hi - turn[worn]) * (hi - lo - trim) / (hi - lo)
                points[worn, 0] = (axis[worn, 0] + np.sin(t) * far[worn]) * x
                points[worn, 1] = axis[worn, 1] - np.cos(t) * far[worn]
                q = self(points[g], part(g), depth)
                q = q[(q[:, 2] > low) & (q[:, 2] < high)]
                if (q[:, 0] * x - np.interp(q[:, 2], steps, wide)).min() > self.free:
                    break

    def cut(self, points, weights, faces, normals, depth=1.0):
        """Points and their normals on the new body."""
        points0, points = points, points.copy()
        for i in middle(points, weights, faces):
            # As wide as it was made, however wide the hips, so the undersuit
            # between it and the thigh plates stays free to flex.
            for _ in range(3):
                points[i, 0] *= self.gap * np.ptp(points0[i, 0]) / np.ptp(self(points[i], {k: v[i] for k, v in weights.items()}, depth)[:, 0])
            if self.free and points[i, 1].mean() < 0:
                self.crease(points, weights, faces, depth, i)
        out, turns = self.stiffen(points, self(points, weights, depth), faces)
        side = np.cross(normals, np.where(abs(normals[:, 2:]) < 0.7, (0, 0, 1.0), (1.0, 0, 0)))
        side /= np.linalg.norm(side, axis=1)[:, None]
        up, e = np.cross(normals, side), 0.02
        slope = lambda way: self(points + way * e, weights, depth) - self(points - way * e, weights, depth)
        new = np.cross(slope(side), slope(up))
        whole = ~np.isnan(turns[:, 0, 0])
        new[whole] = np.einsum("ni,nij->nj", normals[whole], turns[whole])
        size = np.linalg.norm(new, axis=1)[:, None]
        return out, np.where(size > 1e-12, new / np.maximum(size, 1e-12), normals)

    def __call__(self, points, weights, depth=1.0):
        """weights: {bone: array}. Returns the points on the new body."""
        p = np.array(points, float)
        p[:, 1] /= 1 + (depth - 1) * smooth(1.2, 3.2, p[:, 2])
        w = lambda *names: sum((weights.get(n, 0) for n in names), np.zeros(len(p)))
        out, total = np.zeros_like(p), np.zeros(len(p))
        jobs = [(w("root", "hips", "spine", "chest", "neck"), self.on_trunk), (w("head"), self.on_head)]
        for s in "lr":
            jobs += [
                (w(f"clavicle_{s}", f"upperarm_{s}", f"forearm_{s}"), lambda q, s=s: self.on_chain(q, "upperarm", "forearm", s)),
                (w(f"thigh_{s}", f"shin_{s}"), lambda q, s=s: self.on_chain(q, "thigh", "shin", s)),
                (w(f"hand_{s}"), lambda q, s=s: self.on_hand(q, s)),
                (w(f"foot_{s}"), lambda q, s=s: self.on_foot(q, s)),
            ]
        for share, move in jobs:
            use = share > 1e-4
            if use.any():
                out[use] += move(p[use]) * share[use, None]
                total += share
        return out / total[:, None]

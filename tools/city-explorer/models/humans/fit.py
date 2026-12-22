"""Turn a finished body into something a suit can be cut to.

Everything here is in model units (26.1 to the average trooper), z up, facing
-y, left on +x, like the models in `../source`. `Fit` holds one body in the
suits' rest pose with the 20 named bones, plus the room a suit needs round it:
smooth radii round the trunk, arms and legs that never enter the body."""

import numpy as np

from shape import CURL, mirror

UNIT = 26.1 / 17.6  # Model units to a decimetre.
# The 20 bones from MakeHuman's 53; anything else follows its nearest parent.
BONES = {
    "root": (None, None, "Root"), "hips": ("root", "pelvis", "pelvis"), "spine": ("hips", "spine-4", "spine_01"), "chest": ("spine", "spine-2", "spine_02 spine_03"),
    "neck": ("chest", "neck", "neck_01"), "head": ("neck", "head", "head"),
}
SIDE = {
    "clavicle": ("chest", "clavicle", "clavicle"), "upperarm": ("clavicle", "shoulder", "upperarm"), "forearm": ("upperarm", "elbow", "lowerarm"), "hand": ("forearm", "hand", "hand"),
    "thigh": ("hips", "upper-leg", "thigh"), "shin": ("thigh", "knee", "calf"), "foot": ("shin", "ankle", "foot ball"),
}
DOWN = {"upperarm": (0.70, 0.10, -3.90), "lowerarm": (0.40, -0.35, -3.30), "thigh": (0.17, -0.15, -5.70), "calf": (0.10, 0.40, -5.75)}
AROUND = 72


def swap(p):
    p = np.asarray(p)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def between(a, b):
    """Smallest rotation that takes direction a to b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def hull(p):
    """Convex hull of 2D points, anticlockwise."""
    p = p[np.lexsort((p[:, 1], p[:, 0]))]
    out = []
    for run in (p, p[::-1]):
        row = []
        for q in run:
            while len(row) > 1 and (row[-1][0] - row[-2][0]) * (q[1] - row[-2][1]) - (row[-1][1] - row[-2][1]) * (q[0] - row[-2][0]) <= 0:
                row.pop()
            row.append(q)
        out += row[:-1]
    return np.array(out)


def reach(ring, turns):
    """Distance from the origin to a convex ring in each direction (x, y)."""
    a, b = ring, np.roll(ring, -1, 0)
    n = np.stack([(b - a)[:, 1], -(b - a)[:, 0]], 1)
    away = (n * a).sum(1)
    across = turns @ n.T
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(across > 1e-9, away / across, np.inf)
    return t.min(1)


def slices(points, faces, height, levels):
    """Where a mesh crosses each level of `height`: a list of point sets."""
    edges = np.unique(np.sort(np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])]), 1), axis=0)
    a, b = edges.T
    ha, hb = height[a], height[b]
    out = []
    for z in levels:
        hit = (ha - z) * (hb - z) < 0
        t = ((z - ha[hit]) / (hb[hit] - ha[hit]))[:, None]
        out.append(points[a[hit]] * (1 - t) + points[b[hit]] * t)
    return out


class Tube:
    """Radius round a straight axis or the upright trunk, by angle and level."""

    def __init__(self, levels, centres, radius):
        self.levels, self.centres, self.radius = map(np.asarray, (levels, centres, radius))

    def centre(self, v):
        return np.stack([np.interp(v, self.levels, self.centres[:, k]) for k in range(self.centres.shape[1])], -1)

    def __call__(self, angle, v):
        """angle in radians from the front towards the body's left."""
        i = np.interp(v, self.levels, np.arange(len(self.levels)))
        i0 = np.clip(i.astype(int), 0, len(self.levels) - 2)
        j = (np.asarray(angle) / (2 * np.pi) % 1) * AROUND
        j0 = j.astype(int)
        s, t, r, n = i - i0, j - j0, self.radius, AROUND
        return (r[i0, j0 % n] * (1 - s) + r[i0 + 1, j0 % n] * s) * (1 - t) + (r[i0, (j0 + 1) % n] * (1 - s) + r[i0 + 1, (j0 + 1) % n] * s) * t


ANGLES = np.arange(AROUND) * 2 * np.pi / AROUND
TURNS = np.stack([np.sin(ANGLES), -np.cos(ANGLES)], 1)


def eased(radius, up=1.2):
    """Smooth a radius map, then lift it so it is nowhere inside the original."""
    def blur(r, k):
        for _ in range(k):
            r = (np.roll(r, 1, 1) + 2 * r + np.roll(r, -1, 1)) / 4
            p = np.pad(r, ((1, 1), (0, 0)), "edge")
            r = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        return r
    soft = blur(radius, 6)
    return soft + blur(np.maximum(0, radius - soft) * up, 3).clip(0) + np.maximum(0, radius - soft - blur(np.maximum(0, radius - soft) * up, 3))


class Fit:
    def __init__(self, base, person, spread=0.0, sole=0.28):
        """`spread` holds the arms further out; `sole` is what the boots add."""
        self.person = person
        points = base.shape(person["sex"], parts=person["parts"], **person["body"])
        self.sole = sole
        self.points, joints = self.rest(base, points, spread)
        self.bones = self.name(joints)
        names, weights = base.bones()
        self.names = list(names)
        order = list(self.bones)
        self.weights = np.zeros((len(points), len(order)))
        for k, name in enumerate(self.names):
            self.weights[:, order.index(self.owner(name))] += weights[:, k]
        self.landmarks(base)
        self.faces = [base.faces[k] for k in base.faces_of("body")]
        self.body = base.groups["body"]
        if person["sex"] == "female":
            self.support(base.rest)
            self.settle(base.rest)
        self.measure()

    def landmarks(self, base):
        """Heights that lie on the same ring of the shared mesh on every body,
        and the sizes of the head, hands and feet."""
        r, p, body = base.rest, self.points, np.zeros(len(self.points), bool)
        body[base.groups["body"]] = True
        order = list(self.bones)
        main = self.weights.argmax(1)
        ring = lambda y, size, *bones: p[body & (abs(r[:, 1] - y) < size) & np.isin(main, [order.index(b) for b in bones])]
        mid = body & (abs(r[:, 0]) < 0.02) & (r[:, 1] < 0.3) & (r[:, 1] > -1)
        tip = body & (abs(abs(r[:, 0]) - 0.78) < 0.22) & (abs(r[:, 1] - 3.8) < 0.2) & (r[:, 2] > 0.8)
        self.marks = {"crotch": p[mid, 2].min() - 0.08, "waist": ring(2.35, 0.12, "hips", "spine", "chest")[:, 2].mean(), "bust": p[tip, 2].mean()}
        self.marks["waist"] = min(self.marks["waist"], self.marks["bust"] - 1.2)
        # The helmet spans the skull above the ears; hair goes inside it.
        skull = p[body & (r[:, 1] > 7.2)]
        lo, hi = skull.min(0), skull.max(0)
        # Inside the helmet: half width 1.72, half depth 2.02, crown 1.92 up.
        scale = max((hi[0] - lo[0]) / 2 / 1.50, (hi[1] - lo[1]) / 2 / 1.80, 0.90)
        self.head = {"scale": scale, "centre": np.array([0, (lo[1] + hi[1]) / 2, hi[2] + 0.14 - 1.92 * scale])}
        self.hand = np.linalg.norm(self.bones["hand_l"][2] - self.bones["hand_l"][1]) / 3.05
        foot = p[body & (main == order.index("foot_l"))]
        self.foot = {"heel": foot[:, 1].max() + 0.14, "length": np.ptp(foot[:, 1]) + 0.34, "width": np.ptp(foot[:, 0]) / 1.50}

    def settle(self, rest):
        """Let the bust ride on the ribcage. A raised arm must not drag it, so
        the arm's pull fades out through the armpit instead."""
        order, w = list(self.bones), self.weights
        arms = [k for k, b in enumerate(order) if b.split("_")[0] in ("clavicle", "upperarm")]
        out = abs(rest[:, 0]) - 0.78
        far = np.hypot(np.where(out > 0, 1.5, 0.9) * out, rest[:, 1] - 3.75)
        t = np.clip((1.35 - far) / 0.6, 0, 1) * np.clip((rest[:, 2] + 0.1) / 0.4, 0, 1)
        hold = (t * t * (3 - 2 * t))[:, None]
        edges = np.array([(a, b) for f in self.faces for a, b in zip(f, f[1:] + f[:1])])
        edges = np.concatenate([edges, edges[:, ::-1]])
        count = np.maximum(1, np.bincount(edges[:, 0], minlength=len(w)))[:, None]
        t = np.clip((2.4 - np.hypot(out, rest[:, 1] - 3.75)) / 1.2, 0, 1)
        for _ in range(25):
            held = w[:, arms] * hold
            w[:, arms] -= held
            w[:, order.index("chest")] += held.sum(1)
            mean = np.stack([np.bincount(edges[:, 0], w[edges[:, 1], k], len(w)) for k in range(w.shape[1])], 1) / count
            w += (mean - w) * 0.5 * t[:, None]

    def support(self, rest, size=0.55):
        """Hold the bust the way a firm undersuit does: one round form with the
        same fullness and no point at its tip."""
        p, area, normal = self.points, np.zeros(len(self.points)), np.zeros_like(self.points)
        for f in self.faces:
            c = np.cross(p[f[2]] - p[f[0]], p[f[-1]] - p[f[1]]) / 2
            area[f] += np.linalg.norm(c) / len(f)
            normal[f] += c
        normal /= np.maximum(1e-9, np.linalg.norm(normal, axis=1))[:, None]
        new = p.copy()
        for x in (0.78, -0.78):
            far = np.hypot(rest[:, 0] - x, rest[:, 1] - 3.8)
            near = (far < 2.2) & (rest[:, 2] > 0.2) & (area > 0)
            ids = np.nonzero(near & (far < 1.15))[0]
            k = np.exp(-((p[ids][:, None] - p[near][None]) ** 2).sum(2) / (2 * size**2)) * area[near]
            k /= k.sum(1)[:, None]
            # The tip's own normals point every way; use the form around it.
            way = k @ normal[near]
            way /= np.linalg.norm(way, axis=1)[:, None]
            k *= np.maximum(0, way @ normal[near].T)
            soft = k / k.sum(1)[:, None] @ p[near]
            t = np.clip((1.15 - far[ids]) / 0.5, 0, 1)
            t = t * t * (3 - 2 * t)
            # Smoothing shrinks a round form a little; give that back.
            loss = (((p[ids] - soft) * way).sum(1) * t * area[ids]).sum() / (t * area[ids]).sum()
            new[ids] += (soft + way * loss - p[ids]) * t[:, None]
        self.points = new

    @staticmethod
    def owner(name):
        for bone, (_, _, theirs) in BONES.items():
            if name in theirs.split():
                return bone
        stem, side = name[:-2], name[-1]
        for bone, (_, _, theirs) in SIDE.items():
            if stem in theirs.split():
                return f"{bone}_{side}"
        return f"hand_{side}"

    def rest(self, base, points, spread):
        """Hang the arms and stand the legs the way every suit is modelled."""
        bones, weights = base.bones()
        curl = mirror(CURL)
        head = {n: swap(points[base.groups[c]].mean(0)) for n, (_, c) in bones.items()}
        p, out, world, joints = swap(points), np.zeros_like(points), {}, {}
        after = {"upperarm": "lowerarm", "lowerarm": "hand", "thigh": "calf", "calf": "foot"}
        for k, (name, (parent, _)) in enumerate(bones.items()):
            r, at = world[parent] if parent else (np.eye(3), np.zeros(3))
            here = r @ head[name] + at
            stem, side = name[:-2], name[-2:]
            x = 1 if side == "_l" else -1
            if stem in DOWN:
                aim = np.array(DOWN[stem], float)
                if stem in ("upperarm", "lowerarm"):
                    aim[0] += spread * -aim[2]
                r = between(r @ (head[after[stem] + side] - head[name]), aim * (x, 1, 1)) @ r
            elif stem == "foot":
                # Flat on the ground, turned out a little like the boots.
                toe = head["ball" + side] - head[name]
                yaw = np.arctan2(0.13 * x, 2.15) - np.arctan2(toe[0], -toe[1])
                c, s = np.cos(yaw), np.sin(yaw)
                r = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            elif name in curl:
                a = np.radians(curl[name][2])
                r = r @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
            world[name] = r, here - r @ head[name]
            joints[name] = here
            out += weights[:, k : k + 1] * (p @ r.T + world[name][1])
        low = out[base.groups["body"], 2].min() - self.sole / UNIT
        out[:, 2] -= low
        self.reach = {s: np.array(world["hand_" + s][0] @ swap(points[base.groups[f"joint-{s}-finger-3-4"]].mean(0)) + world["hand_" + s][1]) for s in "lr"}
        for s in "lr":
            self.reach[s][2] -= low
            self.reach[s] *= UNIT
        self.crown = out[base.groups["body"], 2].max() * UNIT
        return out * UNIT, {k: (v - (0, 0, low)) * UNIT for k, v in joints.items()}

    def name(self, j):
        """{bone: (parent, head, tail)} with the names every suit uses."""
        at = {"root": np.zeros(3), "hips": j["pelvis"], "spine": j["spine_01"], "chest": j["spine_02"], "neck": j["neck_01"], "head": j["head"]}
        for s in "lr":
            for bone, (_, _, theirs) in SIDE.items():
                at[f"{bone}_{s}"] = j[f"{theirs.split()[0]}_{s}"]
        for k in ("hips", "spine", "chest", "neck", "head"):
            at[k] = at[k] * (0, 1, 1)
        tail = {"root": (0, 0, 2), "hips": at["spine"], "spine": at["chest"], "chest": at["neck"], "neck": at["head"], "head": at["head"] * (0, 1, 0) + (0, 0, self.crown)}
        out = {k: (BONES[k][0], at[k], np.array(tail[k], float)) for k in BONES}
        for s in "lr":
            ends = {"clavicle": at[f"upperarm_{s}"], "upperarm": at[f"forearm_{s}"], "forearm": at[f"hand_{s}"], "hand": self.reach[s], "thigh": at[f"shin_{s}"], "shin": at[f"foot_{s}"], "foot": j[f"ball_{s}"]}
            for bone, (parent, _, _) in SIDE.items():
                out[f"{bone}_{s}"] = (f"{parent}_{s}" if parent in SIDE else parent, at[f"{bone}_{s}"], ends[bone])
        return out

    def part(self, *bones):
        """Faces that move mostly with these bones."""
        order = list(self.bones)
        share = self.weights[:, [order.index(b) for b in bones]].sum(1)
        return [f for f in self.faces if share[f].min() > 0.5]

    def measure(self):
        p = self.points
        trunk = self.part("root", "hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r")
        low = self.bones["thigh_l"][1][2] - 1.0
        top = p[np.unique(np.concatenate(trunk)), 2].max() - 0.15
        levels = np.linspace(low + 0.05, top, 64)
        # Thighs count towards the hips, so a skirt plate clears both.
        hips = trunk + self.part("hips", "thigh_l", "thigh_r")
        rows, mids = [], []
        for z, cut in zip(levels, slices(p, hips, p[:, 2], levels)):
            ring = hull(cut[:, :2])
            y = (ring[:, 1].min() + ring[:, 1].max()) / 2
            rows.append(ring)
            mids.append((0, y))
        mids = np.array(mids, float)
        for _ in range(8):
            q = np.pad(mids, ((1, 1), (0, 0)), "edge")
            mids = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        self.trunk = Tube(levels, mids, eased(np.array([reach(r - m, TURNS) for r, m in zip(rows, mids)])))
        self.limbs = {}
        def tube(cuts, levels, mids):
            """Empty slices, at the ends of a limb, take the next one's shape."""
            rows = [reach(hull(c), TURNS) if len(c) > 5 else None for c in cuts]
            good = [i for i, r in enumerate(rows) if r is not None]
            rows = [r if r is not None else rows[min(good, key=lambda g: abs(g - i))] for i, r in enumerate(rows)]
            return Tube(levels, mids, eased(np.array(rows)))

        for s in "lr":
            for upper, lower in (("upperarm", "forearm"), ("thigh", "shin")):
                for bone in (upper, lower):
                    a, b = self.bones[f"{bone}_{s}"][1:]
                    f = self.part(*(f"{n}_{s}" for n in (upper, lower)))
                    span = (0.22, 1.0) if bone == upper else (0.0, 0.97)
                    d, front, side = self.frame(a, b)
                    v = (p - a) @ d / np.linalg.norm(b - a)
                    levels = np.linspace(*span, 28)
                    flat = np.stack([(p - a) @ side, -(p - a) @ front], 1)
                    self.limbs[f"{bone}_{s}"] = tube(slices(flat, f, v, levels), levels, np.zeros((28, 2)))

    @staticmethod
    def frame(a, b):
        """Down the bone, to its front, and away from the body's middle."""
        d = (b - a) / np.linalg.norm(b - a)
        f = np.array([0, -1.0, 0]) - d * -d[1]
        f /= np.linalg.norm(f)
        side = np.cross(f, d)
        return d, f, side if side[0] * np.sign(a[0]) > 0 else -side

    def gap(self):
        """Least distance between a hanging arm and the trunk."""
        p = self.points[np.unique(np.concatenate(self.part("upperarm_l", "forearm_l", "hand_l")))]
        p = p[(p[:, 2] < self.bones["upperarm_l"][1][2] - 3.2) & (p[:, 2] > self.trunk.levels[0])]
        d = p[:, :2] - self.trunk.centre(p[:, 2])
        return (np.hypot(*d.T) - self.trunk(np.arctan2(d[:, 0], -d[:, 1]), p[:, 2])).min()


def fitted(base, person, clear=0.45):
    """A body whose arms hang just clear of its own sides."""
    for spread in np.arange(0, 0.13, 0.02):
        fit = Fit(base, person, spread)
        if fit.gap() >= clear:
            break
    fit.spread = spread
    return fit

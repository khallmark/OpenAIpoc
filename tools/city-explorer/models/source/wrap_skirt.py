"""The upper class civilian in a teal wrap skirt, which moves like cloth. She
is apart from the others because she depends on the clips as well."""

import numpy as np

from drapery_parts import *
from skirt_parts import Skirt

# Slender under the cloth, so that only the knees and the calves touch it. A
# raised thigh crosses the waistband near the hip, so there it is thinnest,
# and a knee is full enough to rest on the floor.
UNDER = [(0.0, 0.12), (0.16, 0.16), (0.24, 0.32), (0.32, 0.47), (0.44, 0.64), (0.50, 0.80), (0.56, 0.80), (0.65, 0.72), (0.73, 0.70), (0.83, 0.62), *BARE_LEG[10:]]
OVER = 1.1  # Cloth rises no higher than this above the middle of a thigh.
HAND = 0.75  # From the middle of a hand or a wrist to the cloth under it.
GAIN = 4.0  # How fast legs and hands move the cloth.
STIFF = 0.2  # How much of that the cloth beside it takes over.
FLOOR = 0.65  # Height of a chain that lies down, for the folds below it.
CLEAR = 1.0  # From the middle of a leg to the cloth on it.


class Wrap(Skirt):
    """A skirt long enough to lie on the calves as well as on the thighs."""

    def sides(self, legs, away):
        """Which way is out for each chain on each bone. The back of a calf
        looks up when it is kicked behind, so there it turns with the shin.
        In front the cloth goes up over the knee with the thigh."""
        out = []
        behind = np.clip(self.away[:, 1:2] * 2 + 0.5, 0, 1)
        for side, (thigh, shin) in zip(away, (legs[:2], legs[2:])):
            a, b = ((q - p) / np.linalg.norm(q - p) for p, q in (thigh, shin))
            axis = np.cross(a, b)
            turned = side * (a @ b) + np.cross(axis, side) + axis * (side @ axis)[:, None] / max(1 + a @ b, 1e-3)
            out += [side, side + (turned - side) * behind]
        return out

    def stage(self, body, pose):
        """The chains over a raised thigh lie along it, whichever side of the
        waist they start from. Also the lower arms, from the elbow to the
        wrist and to the tips."""
        world, head, arms = {}, {}, []
        for b in ("root", "hips", "spine", "chest", *(f"{n}_{s}" for s in "lr" for n in ("clavicle", "upperarm", "forearm", "hand"))):
            up = body.up[b]
            base = world[up] if up else Matrix.Identity(3)
            head[b] = head[up] + base @ (body.at[b] - body.at[up]) if up else body.at[b].copy()
            if b == "hips":
                head[b] = head[b] + Vector(pose["move"])
            world[b] = base @ pose[b][0]
        for s in "lr":
            wrist = head[f"hand_{s}"]
            arms += [(head[f"forearm_{s}"], wrist), (wrist, wrist + world[f"hand_{s}"] @ Vector((0, 0, -2.3)))]
        goal, legs, hips, away = super().stage(body, pose)
        line = np.diff(self.rest, axis=1) @ hips.T
        long = np.linalg.norm(line, axis=2, keepdims=True)
        bend = np.zeros((len(goal), 3))
        for p, q in legs[::2]:
            way = (q - p) / np.linalg.norm(q - p)
            beside = np.cross(way, (0, 0, 1))
            off = np.abs((goal[:, 0] - p) @ beside) / max(np.linalg.norm(beside), 1e-6)
            bend += np.array([smoothstep(0.15, 0.75, f) * smoothstep(2.6, 1.3, o) for f, o in zip(self.away @ hips.T @ way, off)])[:, None] * way
        k = np.linalg.norm(bend, axis=1, keepdims=True)
        bend /= np.maximum(k, 1)
        line = line / long * (1 - np.minimum(k, 1))[:, None] + bend[:, None]
        goal[:, 1:] = goal[:, :1] + np.cumsum(line * long / np.linalg.norm(line, axis=2, keepdims=True), axis=1)
        return goal, legs, hips, away, np.array([[tuple(p) for p in a] for a in arms])

    def push(self, x, legs, away, above=None, long=0):
        super().push(x, legs, away, above, long)
        for side, (p, q) in zip(self.sides(legs, away)[1::2], legs[1::2]):
            line = q - p
            along = ((x - p) @ line) / (line @ line)
            out = x - p - line * np.clip(along, 0, 1)[..., None]
            n = side - ((side @ line) / (line @ line))[:, None] * line
            n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6))[:, None, :]
            high = (out * n).sum(axis=2, keepdims=True)
            beside = np.linalg.norm(out - n * high, axis=2, keepdims=True)
            # Wide enough to lift the chains on both sides of a calf, but
            # lighter in front, where the wrap would open.
            need = 1.20 * (1 + 0.25 * np.minimum(0, self.away[:, 1]))[:, None, None] * np.sqrt(np.maximum(0, 1 - (beside / 2.3) ** 2))
            if above is not None:
                need = np.minimum(need, ((above - p - line * np.clip(along, 0, 1)[..., None]) * n).sum(axis=2, keepdims=True) + 0.85 * long)
            x += n * np.where((along[..., None] > 0) & (along[..., None] < 1.1), np.maximum(0, need - high), 0)

    def swing(self, body, name, seconds, at):
        """Kneeling, both thighs, the calves and the hands press on the cloth,
        and free cloth finds no rest: there it hangs from the thighs, still.
        Lying down, she would crawl out of free cloth: there the skirt goes
        with the legs all the way, and it comes loose again as she rises."""
        times, poses = super().swing(body, name, seconds, at)
        kneel = {"stand_to_kneel": (0.1, 0.7), "kneel_to_stand": (0.9, 0.3), "fall_kneel": (0.4, 0.1)}.get(name)
        share = (lambda k: smoothstep(*kneel, k)) if kneel else lambda k: float("kneel" in name)
        for i, (time, loose) in enumerate(zip(times, poses)):
            k = time / seconds
            if share(k):
                held = self.turns(*self.stage(body, body.solve(at(k)))[:3:2])
                poses[i] = {b: q.slerp(held[b], share(k)) for b, q in loose.items()}
        times, poses = self.between(body, seconds, at, times, poses, share, 1 if "kneel" in name else 5)
        if "prone" not in name and not name.startswith("crawl"):
            return times, poses
        for i, (time, loose) in enumerate(zip(times, poses)):
            k = time / seconds
            share = smoothstep(0.35, 0.8, k) if name.startswith("kneel_to") else smoothstep(0.65, 0.2, k) if name.startswith("prone_to") else 1.0
            held = self.turns(*self.follow(body, body.solve(at(k))))
            x, _, hips, *_ = self.stage(body, body.solve(at(k)))
            # Halfway between two poses above the floor may lie below it.
            self.lay(x, hips, {b: q.slerp(held[b], share) for b, q in loose.items()})
            poses[i] = self.turns(x, hips)
        return times, poses

    def lay(self, x, hips, pose):
        """Move the joints to where the bones of a pose put them."""
        for c in range(x.shape[0]):
            base = Matrix(hips.tolist())
            for r in range(x.shape[1] - 1):
                base = base @ pose[self.bone(c, r)].to_matrix()
                x[c][r + 1] = x[c][r] + np.array(base @ Vector(self.rest[c][r + 1] - self.rest[c][r]))

    def between(self, body, seconds, at, times, poses, share, turns):
        """Add a pose halfway between each two and test them all: the viewer
        blends the stored ones, and on the way a leg or a hand would come
        through. Each test may settle a fold on another side than the one
        before it, so in between even out the motion."""
        out = [(times[0], poses[0])]
        for t, u, a, b in zip(times, times[1:], poses, poses[1:]):
            out += [((t + u) / 2, {n: q.slerp(b[n], 0.5) for n, q in a.items()}), (u, b)]
        times, poses = zip(*out)
        stages = [self.stage(body, body.solve(at(min(1.0, t / seconds)))) for t in times]
        # The cloth as the hips see it.
        local = []
        for (x, _, hips, *_), pose in zip(stages, poses):
            self.lay(x, hips, pose)
            local.append((x - x[:, :1]) @ hips)
        local = np.array(local)
        cycle = np.abs(stages[0][1] - stages[-1][1]).max() < 1e-3
        for turn in range(turns):
            if cycle:
                local[0] = local[-1] = (local[0] + local[-1]) / 2
                ring = np.concatenate([local[-2:-1], local, local[1:2]])
            else:
                ring = np.concatenate([local[:1], local, local[-1:]])
            local = (ring[:-2] + 2 * ring[1:-1] + ring[2:]) / 4
            for k, (time, (x, legs, hips, away, arms)) in enumerate(zip(times, stages)):
                x[:] = x[:, :1] + local[k] @ hips.T
                self.clear(x, legs, hips, away, arms, share(min(1.0, time / seconds)))
                local[k] = (x - x[:, :1]) @ hips
        return list(times), [self.turns(x, stage[2]) for stage in stages for x in stage[:1]]

    def follow(self, body, pose):
        """The joints of the chains as the hips and the legs carry them."""
        world, head = {}, {}
        for b in ("root", "hips", "thigh_l", "shin_l", "thigh_r", "shin_r"):
            up = body.up[b]
            base = world[up] if up else Matrix.Identity(3)
            head[b] = head[up] + base @ (body.at[b] - body.at[up]) if up else body.at[b].copy()
            if b == "hips":
                head[b] = head[b] + Vector(pose["move"])
            world[b] = base @ pose[b][0]
        x = self.rest.copy()
        for c, chain_ in enumerate(self.rest):
            for r, p in enumerate(map(Vector, chain_)):
                parts = hang(p, 1.0, 1.7) if r else {"hips": 1.0}
                x[c][r] = sum((w * (head[b] + world[b] @ (p - body.at[b])) for b, w in parts.items()), Vector())
        return x, np.array(world["hips"])

    def step(self, state, a, b, air):
        super().step(state, a[:4], b[:4], air)
        self.clear(state[0], *b[1:])

    def clear(self, x, legs, hips, away, arms, kneel=0.0, turns=40):
        """Joints alone let a leg through between them, so test points all
        over the cloth: a leg pushes out those that are inside it, and a hand
        pushes in those that cover it. When she kneels only the thighs push,
        so that the cloth beside them hangs down to the floor. Everything here grows from nothing, so
        that cloth in two poses alike ends up alike."""
        cols, joints = x.shape[:2]
        if not hasattr(self, "sheet"):
            # Each point as shares of the joints, and of the chains.
            self.sheet, self.ring = [], []
            for c in range(cols):
                for s in (0.0, 0.25, 0.5, 0.75):
                    for r in range(joints - 1):
                        for f in (0.25, 0.5, 0.75, 1.0):
                            w, v = np.zeros((cols, joints)), np.zeros(cols)
                            for d, a in ((c, 1 - s), ((c + 1) % cols, s)):
                                v[d] = a
                                w[d, r], w[d, r + 1] = a * (1 - f), a * f
                            self.sheet.append(w.ravel())
                            self.ring.append(v)
            self.sheet, self.ring = np.array(self.sheet), np.array(self.ring)
            self.whole = self.sheet.sum(axis=0)[:, None] + 1e-6
        long = np.linalg.norm(np.diff(self.rest, axis=1), axis=2, keepdims=True)
        up = hips @ np.array([0, 0, 1.0])
        sides = self.sides(legs, away)

        def bone(p, q, side, share=1.0):
            """A bone, the way out from it for each point, and how sure that
            is: a bone end on to the cloth has no side to pass on."""
            line = q - p
            n = self.ring @ side
            n = n - ((n @ line) / (line @ line))[:, None] * line
            size = np.linalg.norm(n, axis=1)
            return p, line, n / np.maximum(size, 1e-6)[:, None], np.clip(size * 4 - 0.6, 0, 1) * share
        # The seat is a bone across the hips, a little below their joints.
        bones = [bone(*(np.array([legs[0][0], legs[2][0]]) - 0.7 * up), self.away @ hips.T, 1 - kneel)]
        for k, (p, q) in enumerate(legs):
            if k % 2:
                # The flesh of a calf lies behind its bone, see leg_set().
                line, back = q - p, sides[k][cols // 2]
                back = back - (back @ line) / (line @ line) * line
                p = p + 0.34 * back / max(np.linalg.norm(back), 1e-6)
            bones.append(bone(p, q, sides[k], 1 - kneel if k % 2 else 1.0))
        hands = []
        grid = np.linspace(0, 1, 9)[:, None]
        for p, q in arms:
            # Out from the nearer thigh is the side of the cloth a hand is on.
            far = np.array([np.linalg.norm((p + (q - p) * grid)[:, None] - (a + (b - a) * grid)[None], axis=2).min() for a, b in legs[::2]])
            left = np.clip(0.5 + far[1] - far[0], 0, 1)
            # A hand on the thigh leaves little room: the two share it.
            hands.append((*bone(p, q, left * sides[0] + (1 - left) * sides[2]), min(HAND, 0.5 * far.min())))

        def reach(p, line, n):
            """Along a bone, out from it, beside it and the distance."""
            at = self.sheet @ x.reshape(-1, 3)
            along = ((at - p) @ line) / (line @ line)
            out = at - p - line * np.clip(along, 0, 1)[:, None]
            high = (out * n).sum(axis=1)
            return along, high, np.linalg.norm(out - n * high[:, None], axis=1), np.linalg.norm(out, axis=1)
        start = x.copy()
        for _ in range(turns):
            move = np.zeros((len(self.sheet), 3))
            room = np.full(len(self.sheet), CLEAR)
            for p, line, n, sure, wide in hands:
                _, high, off, far = reach(p, line, n)
                deep = np.clip(high + np.sqrt(np.maximum(0, wide ** 2 - off ** 2)), 0, 0.6) * (off < wide)
                move -= n * (deep * sure * np.clip(2.5 - high, 0, 1))[:, None]
                room = np.minimum(room, CLEAR + (min(CLEAR, 1.15 * wide) - CLEAR) * np.clip(1.6 - far, 0, 1))
            for p, line, n, sure in bones:
                along, high, off, _ = reach(p, line, n)
                deep = np.clip(np.sqrt(np.maximum(0, room ** 2 - off ** 2)) - high, 0, 1.2) * (off < room)
                move += n * (deep * sure * np.clip(along * 10, 0, 1) * np.clip(10.5 - along * 10, 0, 1))[:, None]
            x += (GAIN * (self.sheet.T @ move) / self.whole).reshape(x.shape)
            # The cloth round a point goes with it.
            by = x - start
            by[:, 0] = 0
            wide = (np.roll(by, 1, axis=0) + np.roll(by, -1, axis=0)) / 2
            x[:] = start + by + STIFF * (wide - by)
            top = np.full((cols, joints), -np.inf)
            for p, q in (legs[0], legs[2]):
                t = np.clip((x - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
                top = np.maximum(top, (p + (q - p) * t[..., None]) @ up)
            x[:, 1:] -= np.maximum(0, x @ up - top - OVER)[:, 1:, None] * up
            for r in range(joints - 1):
                d = x[:, r + 1] - x[:, r]
                x[:, r + 1] = x[:, r] + d * long[:, r] / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)

    def turns(self, x, hips):
        """The floor comes last: a chain that ends below it slopes less."""
        was, x = x, x.copy()
        for r in range(1, x.shape[1]):
            long = np.linalg.norm(self.rest[:, r] - self.rest[:, r - 1], axis=1)
            d = was[:, r] - was[:, r - 1]
            d = d * (long / np.linalg.norm(d, axis=1))[:, None]
            low = np.clip(np.maximum(d[:, 2], FLOOR - x[:, r - 1, 2]), -long, 0.9 * long)
            flat = np.linalg.norm(d[:, :2], axis=1)
            d[:, :2] *= (np.sqrt(long ** 2 - low ** 2) / np.maximum(flat, 1e-6))[:, None]
            d[:, 2] = low
            x[:, r] = x[:, r - 1] + d
        return super().turns(x, hips)


def relax(m, first, centre, reach, turns=8):
    """Smooth out a crease in the vertices from first on, near centre."""
    near = {}
    for f in m.faces:
        if min(f) >= first:
            for a, b in zip(f, (*f[1:], f[0])):
                near.setdefault(a, set()).add(b)
                near.setdefault(b, set()).add(a)
    pull = {i: 0.6 * smoothstep(reach, reach * 0.4, (Vector((abs(m.verts[i].x), *m.verts[i].yz)) - Vector(centre)).length) for i in near}
    for _ in range(turns):
        moved = {i: m.verts[i].lerp(sum((m.verts[j] for j in sorted(near[i])), Vector()) / len(near[i]), k) for i, k in pull.items() if k > 0}
        for i, p in moved.items():
            m.verts[i] = p


def wrap_skirt(name):
    """rw1: teal turban wound to a coil behind, black laced bandeau, bare waist
    and a draped teal wrap skirt, short at the front and long at the back."""
    # Cloth from the waist to the hem, on bones that move like cloth.
    cone = pleats(torso([(3.6, 2.86, 1.62, 0.42), (7.0, 2.84, 1.76, 0.34), (11.0, 2.74, 2.00, 0.25), (12.8, 2.46, 1.84, 0.22), (13.9, 2.20, 1.66, 0.18)]), 0.13, 7, 12.8, 6.0, 0.3)
    skirt = Wrap(cone, (13.4, 10.5, 7.3, 4.6), 1.05)

    def build():
        def draped(n, c):
            # Folds sweep from the knot at the left hip, and across behind.
            d = Tailor(n, c)
            for side, (a, b), rate in (("front", (2.0, 14.6), 21.0), ("back", (-2.6, 15.6), 19.0)):
                u, v = n.math("SUBTRACT", d.x, a), n.math("SUBTRACT", d.z, b)
                t = n.math("ARCTAN2", v, u)
                wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, rate), n.math("MULTIPLY", n.noise(0.35, 1), 5.0)))
                small = n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, rate * 2.7), n.math("MULTIPLY", n.noise(0.5, 1), 6.0)))
                here = d.facing(side)
                d.dark(n.math("MULTIPLY", n.ramp(wave, 0.0, -0.95), here), 0.85)
                d.dark(n.math("MULTIPLY", n.ramp(small, -0.4, -1.0), here), 0.35)
                d.fill(n.math("MULTIPLY", n.ramp(wave, 0.35, 0.9), here), 0x52C4B4, 1.2, 0.30)
                d.fill(n.math("MULTIPLY", n.ramp(wave, 0.88, 1.0), here), 0x6AD0C2, 0.3, 0.20)
            return d.done()

        def wound(n, c):
            # Bands of cloth cross over the brow and circle to the coil behind.
            d = Tailor(n, c)
            v = n.math("SUBTRACT", d.z, 24.3)
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", d.x, d.x), n.math("MULTIPLY", v, v)))
            back = n.ramp(d.y, 0.3, 0.6)
            slope = n.math("ADD", v, n.math("MULTIPLY", d.out, 0.75))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", slope, n.math("SUBTRACT", 1.0, back)), n.math("MULTIPLY", far, back)), 11.0), n.math("MULTIPLY", n.noise(0.8, 2), 2.0)))
            d.dark(n.ramp(wave, -0.1, -0.95), 0.8)
            d.fill(n.ramp(wave, 0.3, 0.95), 0x8AEADA, 2.0, 0.45)
            return d.done()

        def boned(n, c):
            d = Tailor(n, c)
            for a in (0.75, 1.5):
                d.seam([(a, 19.4), (a * 0.92, 17.0)], "front", mirror=True)
                d.seam([(a, 19.4), (a * 0.92, 17.0)], "back", mirror=True)
            for k in (1, -1):
                w = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.8 * k)), pi * 2.3)))
                d.fill(n.math("MULTIPLY", n.ramp(w, 0.22, 0.10), n.ramp(d.out, 0.24, 0.21)), 0xA08868, 1.0)
            return d.done()
        c = kinds(name, "fair", {
            "wrap": ("suit", fabric, 0x3CB4A4, 0x12585A, {"fold": 0.04, "sheen": 0.0, "rough": 0.9, "value": 0.58, "pattern": draped}),
            "knot": ("suit", fabric, 0x3CB4A4, 0x12585A, {"sheen": 0.0, "rough": 0.9, "value": 0.58, "pattern": relief(None, 0.8, 0.25, 1.2, seed=2.5, hang=0.9)}),
            "cap": ("suit", fabric, 0x3CB4A4, 0x12585A, {"sheen": 0.6, "fold": 0.03, "value": 0.68, "crinkle": 0, "pattern": wound}),
            "pearl": ("trim", leather, 0xD8D4CC, 0xFFFFFF, {"rough": 0.2}),
            "trim": ("trim", fabric, 0x8EAEE0, 0x30589A, {"sheen": 0.8}),
            "bandeau": ("dark", fabric, 0x141114, 0x050405, {"sheen": 0.8, "pattern": relief(boned, 0.8, 0.9, 1.3, seed=1.0, hang=0.8)}),
            "arm": ("skin", bare, "fair"),
            "shoes": ("dark", leather, 0x141214, 0x4A4648, {"rough": 0.22}),
        }, lips=0xA04038, eyes=0x3A4A3A, brow="black", value=0.5, crinkle=0.0)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)

        def hem(u):
            f = cos(math.radians(u))
            # A notch at the middle of the front shows the knees.
            return lerp(4.5, 6.6, smoothstep(-0.3, 0.8, f)) + 1.2 * math.exp(-((((u + 188) % 360) - 180) / 17) ** 2)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True, tuck=0.0)
            drape(m, lambda u, z, d=0.0: over(u, z, d + 0.13), lambda u: 19.3 + 0.12 * cos(math.radians(u) * 2), lambda u: 17.2 + 0.25 * cos(math.radians(u)), c["bandeau"], weight=lambda p: trunk_weight(p.z), sides=36, rows=6, thick=0.12)

        def legs(m):
            hips(m, c["skin"], 0.52)
            drape(m, cone, lambda u: 13.75 + 0.2 * cos(math.radians(u)), hem, c["wrap"], weight=skirt.weight, sides=48, rows=16, thick=0.14)
            m.on("l")
            strap(m, cone, [(u, 13.62 + 0.2 * cos(math.radians(u))) for u in range(0, 361, 24)], 0.42, c["knot"], 0.08, 0.12, n=36, ends=False)
            # The end of the wrap falls from a knot at the hip.
            strap(m, cone, [(52, 13.7), (46, 11.5), (40, 9.0), (36, 7.2)], lambda t: 0.45 + 0.75 * t, c["knot"], 0.12, 0.10, weight=skirt.weight, n=12)
            m.ball(cone(52, 13.6, 0.22), (0.30, 0.26, 0.30), c["trim"], sides=10, rings=7)
            for s in "lr":
                leg(m, s, c["skin"], 0.73, UNDER, span=(0.20, 0.95))
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.58), 0.92, 0.985, c["shoes"], weight=f"shin_{s}", sides=14, rows=2, thick=0.10)
                shoe(m, s, c["shoes"], c["shoes"], 2.6, 0.62, 0.66, 0.15, heel=1, ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            edge = lambda u, t: hairline(u, t, 0.70, 0.40, 0.20, 0.05)
            h.hair(m, c["cap"], lambda u, t: lerp(-0.14, 0.17 + 0.10 * smoothstep(0.7, 1.0, t), edge(u, t)), rows=20, sides=30)
            rim = lambda u, w, d=0.0: h.at(u, w, d + 0.22)
            low = lambda u: lerp(0.70, 0.66, smoothstep(35, 70, abs((u + 180) % 360 - 180)))
            drape(m, rim, lambda u: low(u) + 0.045, low, c["trim"], weight="head", arc=(-70, 70), sides=18, rows=3, thick=0.10)
            m.ball(h.at(0, 0.78, 0.26), (0.20, 0.10, 0.22), c["trim"], sides=12, rings=7)
            # The end of the turban winds to a coil behind.
            at = h.at(180, 0.72, 0.16)
            m.tube([(at.x + cos(a) * q, at.y + 0.16 * (1 - q / 0.75), at.z + sin(a) * q) for a, q in ((TAU * 1.9 * i / 20, 0.75 * (1 - i / 21)) for i in range(21))], lambda t: lerp(0.10, 0.20, t), c["knot"], sides=6)
            earrings(m, h, c["pearl"])

        def sleeve(s):
            def make(m):
                first = len(m.verts)
                arm(m, s, c["arm"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                relax(m, first, (3.4, 0.1, 18.0), 1.9)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")}, skirt=skirt)
    build.finish = skirt.write
    return build


USES = ["civilian_parts.py", "drapery_parts.py", "humanoid_clips.py", "humanoid_parts.py", "skirt_parts.py"]
MODELS = {
    "upper-class-female": entry(wrap_skirt("upper-class-female"), ["AGENTTYPE_UPPER_CLASS_FEMALE"], ["the features of the face", "knot of the skirt"]),
}

"""The upper class civilian in a teal wrap skirt, which moves like cloth. She
is apart from the others because she depends on the clips as well."""

import numpy as np

from drapery_parts import *
from skirt_parts import Skirt

# Slender under the cloth, so that only the knees and the calves touch it.
UNDER = [(0.0, 0.50), (0.16, 0.54), (0.32, 0.58), (0.44, 0.56), (0.50, 0.56), (0.56, 0.58), (0.65, 0.66), (0.73, 0.70), (0.83, 0.62), *BARE_LEG[10:]]
FLOOR = 0.65  # Height of a chain that lies down, for the folds below it.


class Wrap(Skirt):
    """A skirt long enough to lie on the calves as well as on the thighs."""

    def push(self, x, legs, away, above=None, long=0):
        super().push(x, legs, away, above, long)
        for side, (p, q) in zip(away, legs[1::2]):
            line = q - p
            along = ((x - p) @ line) / (line @ line)
            out = x - p - line * np.clip(along, 0, 1)[..., None]
            n = side - ((side @ line) / (line @ line))[:, None] * line
            n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6))[:, None, :]
            high = (out * n).sum(axis=2, keepdims=True)
            beside = np.linalg.norm(out - n * high, axis=2, keepdims=True)
            # Wide enough to lift the chains on both sides of a calf, but
            # lighter in front, where the wrap would open.
            need = 1.05 * (1 + 0.5 * np.minimum(0, self.away[:, 1]))[:, None, None] * np.sqrt(np.maximum(0, 1 - (beside / 2.3) ** 2))
            if above is not None:
                need = np.minimum(need, ((above - p - line * np.clip(along, 0, 1)[..., None]) * n).sum(axis=2, keepdims=True) + 0.85 * long)
            x += n * np.where((along[..., None] > 0) & (along[..., None] < 1.1), np.maximum(0, need - high), 0)

    def swing(self, body, name, seconds, at):
        """Lying down, she would crawl out of free cloth: there the skirt goes
        with the legs, and it comes loose again as she rises."""
        times, poses = super().swing(body, name, seconds, at)
        if "prone" not in name and not name.startswith("crawl"):
            return times, poses
        for i, (time, loose) in enumerate(zip(times, poses)):
            k = time / seconds
            share = smoothstep(0.35, 0.8, k) if name.startswith("kneel_to") else smoothstep(0.65, 0.2, k) if name.startswith("prone_to") else 1.0
            held = self.turns(*self.follow(body, body.solve(at(k))))
            poses[i] = {b: q.slerp(held[b], share) for b, q in loose.items()}
        return times, poses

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
    skirt = Wrap(cone, (13.4, 10.5, 7.3, 4.6), 1.15)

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
                d.fill(n.math("MULTIPLY", n.ramp(wave, 0.35, 0.9), here), 0x8AEADA, 2.6, 0.45)
                d.fill(n.math("MULTIPLY", n.ramp(wave, 0.88, 1.0), here), 0xE0FFF8, 0.6, 0.45)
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
            "wrap": ("suit", fabric, 0x3CB4A4, 0x12585A, {"fold": 0.05, "sheen": 0.9, "rough": 0.6, "value": 0.72, "pattern": draped}),
            "knot": ("suit", fabric, 0x3CB4A4, 0x12585A, {"sheen": 0.9, "value": 0.72, "pattern": relief(None, 0.8, 0.8, 1.2, seed=2.5, hang=0.9)}),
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
            hips(m, c["skin"], 0.62)
            drape(m, cone, lambda u: 13.75 + 0.2 * cos(math.radians(u)), hem, c["wrap"], weight=skirt.weight, sides=48, rows=16, thick=0.14)
            m.on("l")
            strap(m, cone, [(u, 13.62 + 0.2 * cos(math.radians(u))) for u in range(0, 361, 24)], 0.42, c["knot"], 0.08, 0.12, n=36, ends=False)
            # The end of the wrap falls from a knot at the hip.
            strap(m, cone, [(52, 13.7), (46, 11.5), (40, 9.0), (36, 7.2)], lambda t: 0.45 + 0.75 * t, c["knot"], 0.12, 0.10, weight=skirt.weight, n=12)
            m.ball(cone(52, 13.6, 0.22), (0.30, 0.26, 0.30), c["trim"], sides=10, rings=7)
            for s in "lr":
                leg(m, s, c["skin"], 0.73, UNDER, span=(0.10, 0.95))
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

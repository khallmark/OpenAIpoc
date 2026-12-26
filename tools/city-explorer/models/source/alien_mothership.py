"""Alien Mothership: a broad limpet, a crown of vein roots and pods under the
belly. Follows the 12UFO-F plate and the city sprites; one hull was fitted to
both outlines. It covers 2 x 2 city tiles and overhangs them as the sprite does."""

from saucer_parts import *

R = "alien-mothership"
USES = ["saucer_parts.py"]
RIM = [37.4, 36.1, 36.2, 36.5, 36.9, 38.4, 40.3, 40.0, 37.6, 35.5, 35.5, 36.6, 37.7, 38.9, 39.9, 39.1]
PROFILE = [(0, 14.4), (0.14, 13.9), (0.26, 12.4), (0.4, 10.1), (0.55, 7.9), (0.7, 5.5), (0.84, 2.9), (0.94, 1.0), (1, 0.0)]
SAG = (-0.9, 0.86, 0.03, 0.84)

# (radius, [(degrees, v), ...]). The first group shows on both plate and sprite.
VEINS = [
    (1.15, [(-70, 0.12), (-70, 0.24), (-76, 0.42), (-82, 0.64), (-87, 0.84), (-90, 0.985)]),
    (1.05, [(4, 0.12), (2, 0.28), (-10, 0.40), (-11, 0.55), (-10, 0.72), (-14, 0.86), (-26, 0.97)]),
    (0.95, [(49, 0.12), (53, 0.40), (39, 0.66), (30, 0.80), (27, 0.97)]),
    (1.05, [(80, 0.12), (82, 0.35), (75, 0.58), (77, 0.79), (82, 0.975)]),
    (0.95, [(180, 0.12), (182, 0.36), (186, 0.60), (192, 0.86), (194, 0.97)]),
    # Branches on the plate.
    (0.60, [(-76, 0.46), (-68, 0.58), (-65, 0.72), (-68, 0.82), (-64, 0.93)]),
    (0.55, [(-73, 0.34), (-65, 0.50), (-58, 0.68), (-48, 0.86), (-50, 0.95)]),
    (0.55, [(-10, 0.42), (-28, 0.48), (-41, 0.55), (-44, 0.68)]),
    (0.40, [(-28, 0.48), (-32, 0.62), (-28, 0.74)]),
    (0.55, [(-10, 0.70), (-7, 0.84), (-8, 0.95)]),
    (0.45, [(-14, 0.86), (-22, 0.88), (-36, 0.90)]),
    (0.55, [(6, 0.24), (9, 0.39), (-1, 0.56), (5, 0.76), (12, 0.92)]),
    (0.45, [(49, 0.33), (27, 0.47), (19, 0.67), (14, 0.78), (17, 0.92)]),
    (0.50, [(30, 0.78), (40, 0.86), (44, 0.96)]),
    (0.55, [(75, 0.56), (57, 0.73), (55, 0.90)]),
    # The far side, where no art shows the detail.
    (0.85, [(125, 0.12), (122, 0.36), (130, 0.58), (124, 0.80), (128, 0.96)]),
    (0.80, [(-130, 0.12), (-128, 0.36), (-136, 0.60), (-130, 0.82), (-133, 0.96)]),
    (0.50, [(130, 0.58), (146, 0.70), (150, 0.90)]),
    (0.50, [(-136, 0.60), (-118, 0.74), (-114, 0.92)]),
    (0.50, [(184, 0.50), (166, 0.66), (168, 0.88)]),
]


def crown(m, hull, mat, dark, damaged=False):
    """Low, lumpy mass where the trunks meet, with three openings."""
    trunks = [-70, 4, 49, 80, 125, 180, -130]
    holes = [(-48, 0.115), (6, 0.125), (98, 0.12)]
    sides, rows = 56, []
    for k in range(12):
        t = k / 11
        row = []
        for i in range(sides):
            d = 360 * i / sides
            near = max(math.exp(-(((d - a + 180) % 360 - 180) / 15) ** 2) for a in trunks)
            v = t * (0.17 + 0.06 * near)
            p = hull(d, v)
            high = 3.5 * (1 - t**2.4) + 0.35 * noise.noise(p * 0.5) - 0.35 * smoothstep(0.8, 1, t)
            for a, w in holes:
                high -= 2.6 * (1 - smoothstep(0.25, 1, (p - hull(a, w)).length / 1.9))
            scorch = 0.0
            if damaged and k > 0:
                arc = abs((d - 66 + 180) % 360 - 180)
                crush = (1 - smoothstep(14, 42, arc)) * smoothstep(0.08, 0.35, t)
                high = lerp(high, 0.18, crush * 0.88)
                scorch = crush
            pt = p + Vector((0, 0, high))
            row.append(m.v(pt, mask=scorch) if k else row[0] if row else m.v(pt, mask=scorch))
        rows.append(row)
    m.grid(rows, mat, wrap=True, flip=True)
    m.grid([rows[-1], [m.v(hull(0, 0) - Vector((0, 0, 4)))] * sides], mat, wrap=True, flip=True)
    for a, w in holes:
        m.ball(hull(a, w) + Vector((0, 0, 0.1)), (1.0, 1.0, 0.35), dark, sides=10, rings=6)


def pod(m, at, r, mat, dark=None, burst=False, neck=0.0):
    """Pitted sac pressed against the belly; burst caves its lower wall inward, neck draws it up to the hull."""
    seed = Vector(at)
    rows = []
    for j in range(13):
        t = pi * j / 12
        row = []
        for i in range(20 if 0 < j < 12 else 1):
            a = i * TAU / 20
            n = Vector((sin(t) * cos(a), sin(t) * sin(a), cos(t)))
            rad = r * (1 + 0.05 * noise.noise(n * 3.2 + seed))
            scorch = 0.0
            if burst and j >= 6:
                cave = smoothstep(6, 10.5, j)
                rim_jag = 0.08 * sin(5 * a + 0.7) * (1 - abs(2 * cave - 1))
                p = seed + Vector((n.x * rad * (1 - 0.18 * cave), n.y * rad * (1 - 0.18 * cave),
                                   n.z * rad * (1 - 1.55 * cave) + r * rim_jag))
                scorch = smoothstep(5.5, 8.0, j)
            else:
                p = seed + n * rad
            p.z += neck * max(0, n.z) ** 2
            row.append(m.v(p, mask=scorch))
        rows.append(row if len(row) > 1 else row * 20)
    if burst and dark:
        m.grid(rows[:8], mat, wrap=True, flip=True)
        m.grid(rows[7:], dark, wrap=True, flip=True)
    else:
        m.grid(rows, mat, wrap=True, flip=True)


# Measured on the plate; how far they sit towards the front is a guess. The last number draws a pod up to the hull.
PODS = (((10.2, -10, -7.8), 5.4, 0), ((-1.3, -10, -9.3), 6.2, 0), ((-13.5, -10, -9.0), 4.2, 2.4), ((-9.3, -11, -12.4), 1.5, 0))


def paints(damaged=False):
    c = COLOURS[R]
    skin, red, bag, dark = f"{R}.hide", f"{R}.vein", f"{R}.pod.gill", f"{R}.gill"

    def scorch_hide(n, col, r):
        w = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.45, 5), 0.5), 0.55)), 0.16, 0.76)
        cracks, _ = crackle(n, 0.26, 0.075, 0.85)
        ring = n.math("MULTIPLY", n.ramp(n.attr(), 0.08, 0.55), cracks)
        bruise = n.mix(n.ramp(n.noise(1.2, 4), 0.35, 0.68), rgb(0x281D0A), rgb(0x2A080C))
        ash = n.mix(n.ramp(n.noise(2.6, 4), 0.40, 0.65), rgb(0x090706), rgb(0x221A15))
        col = n.mix(n.math("MULTIPLY", ring, 0.9), col, rgb(0x0B0605))
        col = n.mix(n.math("MULTIPLY", n.ramp(w, 0.05, 0.55), 0.85), col, bruise)
        col = n.mix(n.ramp(w, 0.42, 0.88), col, ash)
        return col, n.math("ADD", r, n.math("MULTIPLY", w, 0.48))

    hide(skin, c["hide"], relief=lambda n: scales(n, 0.42, 0.21), depth=0.75, rough=0.4, size=2.4,
         after=scorch_hide if damaged else None)
    if damaged:
        def dead_vein(n, col, r):
            k = n.noise(0.65, 4)
            live = n.mix(n.ramp(k, 0.35, 0.65), rgb(0x58090E), rgb(0x961D22))
            clot = n.mix(n.ramp(n.noise(2.2, 4), 0.38, 0.66), rgb(0x0E0506), rgb(0x2B0C0F))
            w = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", k, 0.5), 0.45)), 0.20, 0.72)
            return n.mix(w, live, clot), n.math("ADD", r, n.math("MULTIPLY", w, 0.45)), (k, 0.14)

        material(red, 0x8E1A20, 0.38, 0.0, custom=dead_vein, grime=(0x240804, 0.85), bevel=0, grime_size=0.8)

        def bruised_pod(n, col, r):
            open_ = n.ramp(n.cells(0.95, "DISTANCE_TO_EDGE", spread(n, n.pos, 0.5 / 0.95, 0.95)), 0.10, 0.19)
            base = n.mix(n.ramp(n.noise(0.45, 4), 0.42, 0.66), rgb(0x9E3846), rgb(0xBA6A72))
            base = n.mix(open_, base, rgb(c["pod"][2]))
            w = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 4), 0.5), 0.4)), 0.18, 0.70)
            rot = n.mix(n.ramp(n.noise(2.4, 3), 0.35, 0.65), rgb(0x110507), rgb(0x2E0D12))
            return n.mix(w, base, rot), n.math("ADD", r, n.math("MULTIPLY", w, 0.42)), (n.math("SUBTRACT", 1.0, open_), 0.3)

        material(bag, c["pod"][0], 0.36, 0.0, custom=bruised_pod, grime=(c["pod"][2], 0.8), bevel=0, grime_size=1.0)

        def stained_rib(n, col, r):
            g = n.noise(2.4, 4)
            tip = n.mix(n.ramp(g, 0.35, 0.68), rgb(0xCFC3A8), rgb(0x9A8B6E))
            root = n.mix(n.ramp(g, 0.3, 0.7), rgb(0x1E090B), rgb(0x3D1C14))
            w = n.ramp(n.attr(), 0.25, 0.85)
            return n.mix(w, tip, root), n.math("ADD", r, n.math("MULTIPLY", w, 0.3)), (g, 0.08)

        material(f"{R}.claw", PALE, 0.32, 0.0, custom=stained_rib, bevel=0)
    else:
        worm(red, c["vein"], 2.0)
        web(bag, c["pod"], 0.95)
    hole(dark)


def build(damaged=False):
    paints(damaged)
    skin, red, bag, dark = f"{R}.hide", f"{R}.vein", f"{R}.pod.gill", f"{R}.gill"
    base_hull = limpet(RIM, PROFILE, ripple=0.5, sag=SAG)
    if not damaged:
        m = Mesh(R)
        shell(m, base_hull, skin, 1.3, [(0.90, -1.7), (0.6, -2.7), (0.3, -3.2), (0, -3.3)])
        crown(m, base_hull, red, dark)
        for size, path in VEINS:
            vein(m, base_hull, path, size, red, tip=0.3)
        for at, r, neck in PODS:
            pod(m, at, r, bag, neck=neck)
        finish(m)
        return

    # Reference Z midpoint from the intact hull so damaged geometry never shifts height.
    ref = Mesh("ref")
    shell(ref, base_hull, skin, 1.3, [(0.90, -1.7), (0.6, -2.7), (0.3, -3.2), (0, -3.3)])
    crown(ref, base_hull, red, dark)
    for at, r, neck in PODS:
        pod(ref, at, r, bag, neck=neck)
    rz = [p.z for p in ref.verts]
    mid = Vector((0, 0, (min(rz) + max(rz)) / 2))

    # Asymmetric battle wounds: oblique trenches, radial splits and connected rim tears
    # rather than circular spots. Each entry: (d0, v0, d1, v1, half_width, depth).
    gashes = [
        (52, 0.36, 76, 0.54, 4.8, 2.9),      # starboard oblique blast trench severing two trunks
        (-6, 0.56, -14, 0.80, 3.2, 1.7),     # front-slope radial fracture dent
        (124, 0.46, 138, 0.88, 4.2, 2.5),    # aft-starboard diagonal tear running out to the rim chip
        (-128, 0.54, -150, 0.72, 4.4, 2.0),  # aft-port grazing shell gouge
        (-56, 0.72, -48, 0.94, 4.6, 1.5),    # port-bow rim bite tear channel
    ]
    segments = []
    for d0, v0, d1, v1, hw, dep in gashes:
        a_pt, b_pt = base_hull(d0, v0), base_hull(d1, v1)
        segments.append((a_pt, b_pt - a_pt, hw, dep))

    def gash_hit(q):
        """Return (dent, mask_val, in_core) from asymmetric noisy distance to gashes."""
        dent, mk, core = 0.0, 0.0, False
        warp = 2.1 * noise.noise(q * 0.18 + Vector((1.7, -2.3, 0.5))) + 1.0 * noise.noise(q * 0.42)
        for a_pt, ab, hw, dep in segments:
            t = min(1.0, max(0.0, (q - a_pt).dot(ab) / max(1e-6, ab.length_squared)))
            dist = (q - (a_pt + ab * t)).length + warp * 0.55
            end_taper = sin(pi * (0.08 + 0.84 * t)) ** 0.45
            u = dist / (hw * (0.72 + 0.40 * end_taper))
            if u < 1.55:
                # Irregular scorch halo wider than the physical dent.
                streak = 0.30 * noise.noise(Vector((q.x * 0.25, q.y * 0.25, q.z * 0.6 + 4.0)))
                mk = max(mk, (1 - smoothstep(0.22, 1.45, u - streak)) * (0.45 + 0.55 * end_taper))
            if u < 1.0:
                jag = 0.80 + 0.38 * noise.noise(q * 0.38 + Vector((3.1, -1.7, 0.9)))
                dent += dep * (1 - smoothstep(0.0, 1.0, u)) * jag * end_taper
            if dist < hw * 0.42 * end_taper and dep >= 2.3:
                core = True
        return dent, mk, core

    def bite_factor(degrees, v):
        a1 = abs((degrees - (-52) + 180) % 360 - 180)
        jag1 = 1.0 + 0.24 * sin(math.radians(degrees * 9)) + 0.16 * cos(math.radians(degrees * 15 + 40))
        b1 = (1 - smoothstep(7.5, 20.0, a1)) * smoothstep(0.60, 0.96, v) * 0.165 * jag1
        a2 = abs((degrees - 136 + 180) % 360 - 180)
        jag2 = 1.0 + 0.22 * cos(math.radians(degrees * 11))
        b2 = (1 - smoothstep(5.0, 14.0, a2)) * smoothstep(0.68, 0.97, v) * 0.115 * jag2
        return b1 + b2

    def hull(degrees, v, out=0.0):
        w = v * (1.0 - bite_factor(degrees, v))
        p = base_hull(degrees, w, out)
        dent, _, _ = gash_hit(base_hull(degrees, v))
        p.z -= dent * smoothstep(0.99, 0.85, v)
        return p

    def shell_mask(degrees, v):
        _, mk, _ = gash_hit(base_hull(degrees, v))
        bite_mk = smoothstep(0.02, 0.10, bite_factor(degrees, max(v, 0.85))) * smoothstep(0.55, 0.82, v)
        return max(mk, bite_mk)

    m = Mesh(R)
    # Build shell with raw gill flesh inside the deep breaches and along the bitten rim edges.
    sides, rings, band = 112, 26, 1.3
    turns = [360 * i / sides for i in range(sides)]
    rows = [[m.v(hull(0, 0), mask=shell_mask(0, 0))] * sides]
    for k in range(1, rings + 1):
        v = (k / rings) ** 0.85
        rows.append([m.v(hull(d, v), mask=shell_mask(d, v)) for d in turns])
    rim = [hull(d, 1) for d in turns]
    rim_masks = [shell_mask(d, 1) for d in turns]
    top = len(rows) - 1
    for v, z in [(1.008, -0.3 * band), (1.008, -0.7 * band), (0.985, -band), (0.90, -1.7), (0.6, -2.7), (0.3, -3.2), (0, -3.3)]:
        if v:
            rows.append([m.v((p.x * v, p.y * v, p.z * v * v + z), mask=mk * smoothstep(0.35, 0.92, v)) for p, mk in zip(rim, rim_masks)])
        else:
            rows.append([m.v((0, 0, z), mask=0.0)] * sides)

    # Assign dark gill tissue to faces deep inside the trenches or on the bitten rim wall.
    for r_idx, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            q = (b[i], b[j], a[j], a[i])
            d_mid = 360 * (i + 0.5) / sides
            in_bite_rim = (top <= r_idx < top + 4) and (
                abs((d_mid - (-52) + 180) % 360 - 180) < 13.5 or abs((d_mid - 136 + 180) % 360 - 180) < 8.5
            )
            in_breach = False
            if 2 <= r_idx < top - 1:
                v_mid = ((r_idx + 0.5) / rings) ** 0.85
                _, _, in_breach = gash_hit(base_hull(d_mid, v_mid))
            m.f(q, dark if (in_bite_rim or in_breach) else skin)

    crown(m, hull, red, dark, damaged=True)

    # Sever arterial veins across the starboard trench, port-bow bite and aft-starboard tear.
    damaged_veins = []
    for idx, (size, path) in enumerate(VEINS):
        if idx == 2:  # 49 deg trunk severed above starboard trench, dead remnant below
            damaged_veins.append((size, [(49, 0.12), (52, 0.22), (53, 0.30)], 0.22, True))
            damaged_veins.append((size * 0.72, [(32, 0.74), (29, 0.86), (27, 0.96)], 0.35, True))
        elif idx == 3:  # 80 deg trunk severed into starboard trench
            damaged_veins.append((size, [(80, 0.12), (82, 0.25), (78, 0.36)], 0.20, True))
            damaged_veins.append((size * 0.75, [(77, 0.75), (80, 0.88), (82, 0.97)], 0.35, True))
        elif idx == 6:  # branch into -52 deg rim bite stops short at the tear
            damaged_veins.append((size, [(-73, 0.34), (-65, 0.50), (-58, 0.67)], 0.25, True))
        elif idx == 12:  # branch across 49->17 deg cut by starboard trench
            damaged_veins.append((size, [(19, 0.67), (14, 0.78), (17, 0.92)], 0.35, True))
        elif idx == 14:  # branch at (75, 0.56) obliterated by starboard trench
            continue
        elif idx == 15:  # 125 deg far-side trunk severed by aft-starboard tear
            damaged_veins.append((size, [(125, 0.12), (122, 0.28), (125, 0.38)], 0.22, True))
            damaged_veins.append((size * 0.72, [(126, 0.78), (127, 0.88), (128, 0.96)], 0.35, True))
        elif idx == 17:  # branch out of (130, 0.58) obliterated by aft-starboard tear
            continue
        else:
            damaged_veins.append((size, path, 0.3, False))

    for size, path, tip, cut in damaged_veins:
        pts = [tuple(lerp(p[c], q[c], k / 5) for c in (0, 1)) for p, q in zip(path, path[1:]) for k in range(5)] + [path[-1]]
        for _ in range(2):
            pts = [pts[0]] + [tuple((a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)) for a, b, d in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
        far = [0.0]
        for p, q in zip(pts, pts[1:]):
            far.append(far[-1] + (hull(*q) - hull(*p)).length)
        count = max(3, round(far[-1] / max(0.8, 1.8 * size)))
        step = far[-1] / count
        line, masks = [], []
        for k in range(count + 1):
            i = max(1, next((i for i, x in enumerate(far) if x >= k * step - 1e-6), len(far) - 1))
            t = min(1, (k * step - far[i - 1]) / max(1e-6, far[i] - far[i - 1]))
            d, v = (lerp(pts[i - 1][c], pts[i][c], t) for c in (0, 1))
            sink = -0.35 * size * smoothstep(0.65, 1.0, k / count) if cut else 0.25 * size
            line.append(hull(d, v, sink))
            masks.append(max(shell_mask(d, v), 0.85 * smoothstep(0.55, 1.0, k / count) if cut else 0.0))
        m.tube(line, lambda t: size * lerp(1, tip, t) * (1 + 0.14 * sin(t * count * 1.7)), red, sides=6,
               mask=lambda t: masks[min(len(masks) - 1, round(t * count))])

    # Exposed pale chitinous ribs anchored cleanly inside the rim bite and the two deep trenches.
    bone = f"{R}.claw"
    for d_top, d_bot, rad_w in ((-59, -57, 0.36), (-53, -55, 0.31), (-48, -46, 0.35)):
        top_p = hull(d_top, 0.89, -0.22)
        rim_p = hull(d_bot, 1.0)
        bot_p = Vector((rim_p.x * 0.94, rim_p.y * 0.94, rim_p.z * 0.88 - 1.15))
        mid_p = (top_p + bot_p) * 0.5 + Vector((rim_p.x, rim_p.y, 0)).normalized() * 0.55
        m.tube([top_p, mid_p, bot_p], lambda t, rw=rad_w: rw * (1 - 0.30 * abs(2 * t - 1)), bone, sides=5,
               mask=lambda t: 1 - 0.85 * sin(pi * t))
    for d0, v0, d1, v1, rw in (
        (53, 0.34, 60, 0.44, 0.34),
        (61, 0.40, 70, 0.50, 0.29),
        (69, 0.46, 75, 0.56, 0.32),
        (124, 0.48, 132, 0.56, 0.33),
        (130, 0.62, 138, 0.72, 0.29),
    ):
        a_pt = hull(d0, v0, -0.25)
        b_pt = hull(d1, v1, -0.25)
        c_pt = (a_pt + b_pt) * 0.5 + Vector((0, 0, 0.42))
        m.tube([a_pt, c_pt, b_pt], lambda t, rw=rw: rw * (1 - 0.28 * abs(2 * t - 1)), bone, sides=5,
               mask=lambda t: 1 - 0.85 * sin(pi * t))

    # Belly pods: front-starboard sac burst open inward; port sac scorched; main pod keeps lower bound.
    pod(m, (10.2, -10, -7.8), 5.4, bag, dark=dark, burst=True)
    pod(m, (-1.3, -10, -9.3), 6.2, bag)
    pod(m, (-13.5, -10, -9.0), 4.2, bag, dark=dark, burst=True, neck=2.4)
    pod(m, (-9.3, -11, -12.4), 1.5, bag)

    m.verts = [p - mid for p in m.verts]
    bake([m.object()], 512, occlusion=4)


info = {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_MOTHERSHIP"],
        "inferred": ["belly, the depth of the pods below it and any pods on the far side", "branch veins behind the crown"]}
MODELS = {
    R: (build, info),
    R + ".damaged": (lambda: build(True), {**info, "variantOf": R}),
}

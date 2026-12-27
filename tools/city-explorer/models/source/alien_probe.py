"""Alien Probe: an egg of hide with one long mouth, filled by a perforated net.
Follows the 02UFO-F plate and the city sprites; one egg was fitted to both
outlines. On this hull degrees run round the long axis (0 is the front, 90 is
up) and v runs along it, from the end on the viewer's left (0) to the right (1)."""

from creature_parts import bake_hide
from saucer_parts import *

R = "alien-probe"
USES = ["creature_parts.py", "saucer_parts.py"]
LENGTH, DEPTH, HEIGHT, TAPER, SQUARE, HEADING = 14.23, 6.82, 7.73, -0.05, 1.12, math.radians(-14.3)
# Edge of the mouth, traced on the plate from the left end over the top. The
# last seven points close it underneath, where no art shows it.
MOUTH = [(-40, 0.21), (-25, 0.215), (-12, 0.24), (3, 0.29), (11, 0.34), (16, 0.40), (20, 0.46), (24, 0.52), (25, 0.58), (23, 0.65), (18, 0.71), (11, 0.76), (-2, 0.81), (-31, 0.855),
         (-62, 0.85), (-92, 0.79), (-108, 0.68), (-112, 0.55), (-108, 0.42), (-94, 0.30), (-64, 0.225)]


def place_on(d):
    """Egg point for a direction (left to right, front, up)."""
    x, y, z = d
    s = math.hypot(y, z)
    k = s**SQUARE * (1 - TAPER * x) / max(s, 1e-9)
    x, y, z = LENGTH * x, DEPTH * y * k, HEIGHT * z * k
    return Vector((x * cos(HEADING) - y * sin(HEADING), -(x * sin(HEADING) + y * cos(HEADING)), z))


def direction(degrees, v):
    a, t = math.radians(degrees), pi * v
    return Vector((-cos(t), sin(t) * cos(a), sin(t) * sin(a)))


def egg(degrees, v, out=0.0):
    d = direction(degrees, v)
    p = place_on(d)
    return p + lift(d) * out if out else p


def lift(d):
    """Outward normal at a direction."""
    side = d.orthogonal().normalized()
    up = d.cross(side)
    e = 0.01
    n = (place_on((d + side * e).normalized()) - place_on((d - side * e).normalized())).cross(
        place_on((d + up * e).normalized()) - place_on((d - up * e).normalized())).normalized()
    return n if n.dot(place_on(d)) > 0 else -n


def paints(damaged=False):
    c = COLOURS[R]
    skin, net, crease = f"{R}.hide", f"{R}.net.gill", f"{R}.vein"

    def charred(n, col, r):
        """The left end and the back burn black in long strands."""
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        strands = n.noise(1.0, 4, n.scaled((0.16, 1.1, 1.1)), 0.6)
        lit = n.math("MULTIPLY", n.ramp(x, -14.5, -8.5), n.math("SUBTRACT", 1.0, n.ramp(y, -3.0, 3.5)))
        lit = n.math("ADD", lit, n.math("MULTIPLY", n.ramp(strands, 0.48, 0.70), 0.7), clamp=True)
        col = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, lit), 0.85), col, rgb(c["hide"][0]))
        if not damaged:
            return col, r
        w = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.55, 5), 0.5), 0.55)), 0.16, 0.74)
        cracks, _ = crackle(n, 0.34, 0.065, 0.85)
        frac = n.math("MULTIPLY", n.ramp(n.attr(), 0.08, 0.52), cracks)
        bruise = n.mix(n.ramp(n.noise(1.4, 4), 0.35, 0.68), rgb(0x360C08), rgb(0x24060D))
        soot = n.mix(n.ramp(n.noise(2.8, 4), 0.40, 0.65), rgb(0x080606), rgb(0x1F1512))
        col = n.mix(n.math("MULTIPLY", frac, 0.9), col, rgb(0x0A0404))
        col = n.mix(n.math("MULTIPLY", n.ramp(w, 0.04, 0.52), 0.85), col, bruise)
        col = n.mix(n.ramp(w, 0.40, 0.86), col, soot)
        return col, n.math("ADD", r, n.math("MULTIPLY", w, 0.48))

    def rind(n):
        """Long fibres. The cracks traced below go on over the back as a net."""
        line, h = crackle(n, 0.15, 0.035, 1.0)
        back = n.ramp(n.new("SeparateXYZ", {0: n.pos}).outputs[1], 0.5, 2.5)
        fibres = n.math("ADD", n.math("MULTIPLY", n.noise(1.0, 4, n.scaled((0.2, 1.6, 1.6)), 0.6), 0.6), n.math("MULTIPLY", n.noise(2.2, 5), 0.5))
        line = n.math("MULTIPLY", line, back)
        return line, n.math("SUBTRACT", fibres, line)

    hide(skin, c["hide"], relief=rind, depth=0.22, rough=0.34, size=1.3, after=charred)
    if damaged:
        cord, sheen, pit_col = map(rgb, c["net"])

        def dead_web(n, col, r):
            open_ = n.ramp(n.attr(), 0.30, 0.62)
            live = n.mix(n.ramp(n.noise(0.45, 4), 0.42, 0.66), rgb(0x2D3A6E), rgb(0x524F7A))
            live = n.mix(open_, live, n.mix(0.25, pit_col, sheen))
            x, _, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
            dead_r = n.ramp(n.math("ADD", x, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.5, 4), 0.5), 4.5)), -1.5, 4.2)
            dead_l = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(x, -8.5, -4.5)), n.math("SUBTRACT", 1.0, n.ramp(z, -3.5, 0.5)))
            dead = n.math("MAXIMUM", dead_r, dead_l)
            necrotic = n.mix(open_, n.mix(n.ramp(n.noise(1.6, 4), 0.35, 0.68), rgb(0x16131E), rgb(0x261E2A)), rgb(0x070508))
            col = n.mix(dead, live, necrotic)
            rough_out = n.math("ADD", n.math("SUBTRACT", r, n.math("MULTIPLY", open_, 0.08)), n.math("MULTIPLY", dead, 0.48))
            return col, rough_out, (n.math("SUBTRACT", 1.0, open_), 0.05)

        material(net, c["net"][0], 0.36, 0.0, custom=dead_web, grime=(c["net"][2], 0.8), bevel=0, grime_size=1.0)
        hole(f"{R}.gill")

        def stained_rib(n, col, r):
            g = n.noise(2.6, 4)
            tip = n.mix(n.ramp(g, 0.35, 0.68), rgb(0xD6CBB2), rgb(0x9C8D72))
            root = n.mix(n.ramp(g, 0.3, 0.7), rgb(0x1A080C), rgb(0x381816))
            w = n.ramp(n.attr(), 0.25, 0.85)
            return n.mix(w, tip, root), n.math("ADD", r, n.math("MULTIPLY", w, 0.3)), (g, 0.07)

        material(f"{R}.claw", PALE, 0.32, 0.0, custom=stained_rib, bevel=0)
    else:
        web(net, c["net"])
    worm(crease, c["crease"])


def build(damaged=False):
    paints(damaged)
    skin, net, crease = f"{R}.hide", f"{R}.net.gill", f"{R}.vein"
    m = Mesh(R)
    # Rings spread from the middle of the mouth to its edge, then on round the
    # egg to the far side, so the lip is an edge loop of any shape.
    centre = direction(-43, 0.53)
    e1 = (Vector((1, 0, 0)) - centre * centre.x).normalized()
    e2 = centre.cross(e1)
    edge = sorted((math.atan2(d.dot(e2), d.dot(e1)) % TAU, centre.angle(d)) for d in (direction(*p) for p in MOUTH))
    edge = [(edge[-2][0] - TAU, edge[-2][1]), (edge[-1][0] - TAU, edge[-1][1]), *edge, (edge[0][0] + TAU, edge[0][1]), (edge[1][0] + TAU, edge[1][1])]
    sides, inner, outer = 132, 34, (20 if damaged else 15)

    # Reference Z midpoint and exact bounds from the intact hull so damaged geometry never shifts or protrudes.
    if damaged:
        ref = Mesh("ref")
        ref_steps = [(k / inner, 0) for k in range(inner)] + [(1, 0), (1, 0.012), (1, 0.035)] + [(1, 0.035 + 0.965 * (k / 15) ** 1.15) for k in range(1, 16)]
        for rs, rbeyond in ref_steps:
            for i in range(sides):
                rf = i * TAU / sides
                rlip = curve(edge, rf)[0]
                rt = rlip * rs + (pi - rlip) * rbeyond
                rd = centre * cos(rt) + (e1 * cos(rf) + e2 * sin(rf)) * sin(rt)
                rp = place_on(rd)
                if rbeyond:
                    rout = {0.012: 0.26, 0.035: 0.24}.get(rbeyond, 0.2 * max(0, 1 - rbeyond * 6))
                elif rs == 1:
                    rout = -0.15
                else:
                    rq = Vector((rp.x * 0.42, rp.y * 0.58, rp.z * 0.58))
                    rq += 0.36 * Vector([noise.noise(rq * 1.3 + Vector((9.1 * k, 4.7 * k, 0))) for k in range(3)])
                    rnear = noise.voronoi(rq)[0]
                    rpit = smoothstep(0.07, 0.21, rnear[1] - rnear[0]) * (1 - smoothstep(0.46, 0.66, rnear[0])) * (1 - smoothstep(0.88, 0.96, rs))
                    rout = lerp(-0.1, -0.7, rs**6) - 0.8 * rpit
                ref.v(rp + lift(rd) * rout)
        for rpath in (
            [(42, 0.24), (34, 0.29), (30, 0.31), (20, 0.33), (14, 0.335)],
            [(34, 0.29), (36, 0.325), (28, 0.345)],
            [(39, 0.37), (40, 0.40), (52, 0.42)],
            [(71, 0.41), (50, 0.43), (42, 0.47), (39, 0.50), (30, 0.51), (24, 0.50)],
            [(39, 0.50), (47, 0.54), (48, 0.60), (37, 0.605), (29, 0.57), (30, 0.51)],
            [(47, 0.60), (57, 0.60), (68, 0.565), (79, 0.54)],
            [(46, 0.60), (39, 0.62), (32, 0.67), (23, 0.71)],
            [(40, 0.64), (47, 0.655), (52, 0.67), (60, 0.68)],
        ):
            vein(ref, egg, rpath, 0.24, crease, tip=0.6, sides=5, jag=0.25)
        rz = [p.z for p in ref.verts]
        mid_z = (min(rz) + max(rz)) / 2
        centered_ref = [p - Vector((0, 0, mid_z)) for p in ref.verts]
        ref_lo = Vector((min(p.x for p in centered_ref), min(p.y for p in centered_ref), min(p.z for p in centered_ref)))
        ref_hi = Vector((max(p.x for p in centered_ref), max(p.y for p in centered_ref), max(p.z for p in centered_ref)))

        # Ray angles for the upper-right brow tear and lower-left jaw chip.
        ray_angle = lambda deg, v: math.atan2(direction(deg, v).dot(e2), direction(deg, v).dot(e1)) % TAU
        brow_f, jaw_f = ray_angle(18, 0.62), ray_angle(-96, 0.36)
        ang_dist = lambda a, b: abs((a - b + pi) % TAU - pi)

        # Dorsal-back split line and three round impact craters.
        split_a, split_b = egg(126, 0.37), egg(152, 0.63)
        split_ab = split_b - split_a
        hits = [
            (egg(8, 0.61), 5.3, 1.95),     # upper-right mouth chasm
            (egg(-18, 0.19), 5.0, 1.45),   # crushed front-left snout
            (egg(-138, 0.72), 5.2, 1.50),  # aft-ventral flank crater
        ]

    rows = []
    steps = [(k / inner, 0) for k in range(inner)] + [(1, 0), (1, 0.012), (1, 0.035)] + [(1, 0.035 + 0.965 * (k / outer) ** 1.15) for k in range(1, outer + 1)]
    for s, beyond in steps:
        row = []
        for i in range(sides):
            f = i * TAU / sides
            lip = curve(edge, f)[0]
            lip_scorch = 0.0
            if damaged:
                db, dj = ang_dist(f, brow_f), ang_dist(f, jaw_f)
                jag_b = 1.0 + 0.24 * sin(9 * f + 0.6) + 0.14 * cos(15 * f)
                jag_j = 1.0 + 0.20 * cos(11 * f)
                bite_b = (1 - smoothstep(0.16, 0.50, db)) * 0.24 * jag_b
                bite_j = (1 - smoothstep(0.12, 0.36, dj)) * 0.13 * jag_j
                lip += bite_b + bite_j
                lip_scorch = max(1 - smoothstep(0.18, 0.62, db), 0.8 * (1 - smoothstep(0.14, 0.45, dj)))
            t = lip * s + (pi - lip) * beyond
            d = centre * cos(t) + (e1 * cos(f) + e2 * sin(f)) * sin(t)
            p, pit = place_on(d), 0.0
            if beyond:
                out = {0.012: 0.26, 0.035: 0.24}.get(beyond, 0.2 * max(0, 1 - beyond * 6))
                if damaged and beyond <= 0.05:
                    # Flatten the torn lip slightly where the brow was bitten away.
                    out *= 1 - 0.55 * (1 - smoothstep(0.14, 0.42, ang_dist(f, brow_f)))
            elif s == 1:
                out = -0.15
            else:
                # Bean-shaped pits between the cords of the net.
                q = Vector((p.x * 0.42, p.y * 0.58, p.z * 0.58))
                # noise_vector is seeded from the clock, so take three samples.
                q += 0.36 * Vector([noise.noise(q * 1.3 + Vector((9.1 * k, 4.7 * k, 0))) for k in range(3)])
                near = noise.voronoi(q)[0]
                pit = smoothstep(0.07, 0.21, near[1] - near[0]) * (1 - smoothstep(0.46, 0.66, near[0])) * (1 - smoothstep(0.88, 0.96, s))
                out = lerp(-0.1, -0.7, s**6) - 0.8 * pit

            scorch = 0.0
            if damaged:
                dent = 0.0
                for c_pt, rad, dep in hits:
                    u = (p - c_pt).length / rad
                    if u < 1.25:
                        scorch = max(scorch, 1 - smoothstep(0.28, 1.18, u))
                        if u < 1.0:
                            jag = 0.80 + 0.38 * noise.noise(p * 0.55 + Vector((2.3, -1.1, 0.7)))
                            dent += dep * (1 - smoothstep(0.0, 1.0, u)) * jag
                if beyond > 0.06:
                    proj = min(1.0, max(0.0, (p - split_a).dot(split_ab) / split_ab.length_squared))
                    closest = split_a + split_ab * proj
                    w_dist = (p - closest).length + 0.25 * noise.noise(p * 0.9)
                    taper_end = sin(pi * proj) ** 0.55
                    if w_dist < 3.8:
                        scorch = max(scorch, (1 - smoothstep(0.7, 3.6, w_dist)) * (0.35 + 0.65 * taper_end))
                    if w_dist < 2.2 and taper_end > 0.05:
                        dent += 1.85 * (1 - smoothstep(0.0, 2.1, w_dist)) * taper_end
                out -= dent
                scorch = max(scorch, lip_scorch * (1 - smoothstep(0.0, 0.32, beyond)))

            # Net keeps pit in mask for its holes; hide uses mask for scorch and cracks.
            v_mask = pit if (not beyond and s < 1) else (scorch if damaged else pit)
            row.append(m.v(p + lift(d) * out, mask=v_mask))
        rows.append(row)
    for row, at in ((rows[0], 0), (rows[-1], -1)):
        rows[at] = [row[0]] * sides
    m.grid(rows[: inner + 1], net, wrap=True)
    if damaged:
        dark = f"{R}.gill"
        for a, b in zip(rows[inner:], rows[inner + 1 :]):
            for i in range(sides):
                j = (i + 1) % sides
                q = (a[i], a[j], b[j], b[i])
                mid_pt = (m.verts[a[i]] + m.verts[a[j]] + m.verts[b[j]] + m.verts[b[i]]) * 0.25
                proj = min(1.0, max(0.0, (mid_pt - split_a).dot(split_ab) / split_ab.length_squared))
                in_split = (mid_pt - (split_a + split_ab * proj)).length < 1.15 * sin(pi * proj) ** 0.5
                m.f(q, dark if in_split else skin)
    else:
        m.grid(rows[inner:], skin, wrap=True)

    # Dark creases of the hide, traced on the plate; severed at the brow bite when damaged.
    creases = [
        [(42, 0.24), (34, 0.29), (30, 0.31), (20, 0.33), (14, 0.335)],
        [(34, 0.29), (36, 0.325), (28, 0.345)],
        [(39, 0.37), (40, 0.40), (52, 0.42)],
        [(71, 0.41), (50, 0.43), (42, 0.47), (39, 0.50), (30, 0.51), (24, 0.50)],
        [(39, 0.50), (47, 0.54), (48, 0.60), (37, 0.605), (29, 0.57), (30, 0.51)],
        [(47, 0.60), (57, 0.60), (68, 0.565), (79, 0.54)],
        [(46, 0.60), (39, 0.62)] if damaged else [(46, 0.60), (39, 0.62), (32, 0.67), (23, 0.71)],
        [(40, 0.64), (47, 0.655), (52, 0.67), (60, 0.68)],
    ]
    if damaged:
        creases += [
            [(126, 0.37), (112, 0.31), (98, 0.28)],
            [(152, 0.63), (164, 0.68), (174, 0.71)],
            [(138, 0.49), (118, 0.53), (104, 0.58)],
        ]
    for path in creases:
        vein(m, egg, path, 0.24, crease, tip=0.6, sides=5, jag=0.25)

    if damaged:
        bone = f"{R}.claw"
        # Pale cartilage struts exposed across the upper-right mouth chasm and dorsal split.
        for (d0, v0), (d1, v1), dip, rw in (
            ((26, 0.53), (-12, 0.58), -1.35, 0.23),
            ((30, 0.61), (-6, 0.63), -1.48, 0.19),
            ((24, 0.68), (-9, 0.70), -1.28, 0.21),
            ((122, 0.41), (150, 0.46), -0.95, 0.22),
            ((129, 0.51), (153, 0.50), -1.06, 0.18),
            ((134, 0.56), (158, 0.60), -0.90, 0.21),
        ):
            a_pt, b_pt = egg(d0, v0, -0.65), egg(d1, v1, -0.65)
            d_mid = (direction(d0, v0) + direction(d1, v1)).normalized()
            c_pt = place_on(d_mid) + lift(d_mid) * dip
            m.tube([a_pt, c_pt, b_pt], lambda t, rw=rw: rw * (1 - 0.28 * abs(2 * t - 1)), bone, sides=5,
                   mask=lambda t: 1 - 0.85 * sin(pi * t))
        eps = 0.005
        m.verts = [
            Vector((
                min(ref_hi.x - eps, max(ref_lo.x + eps, p.x)),
                min(ref_hi.y - eps, max(ref_lo.y + eps, p.y)),
                min(ref_hi.z - eps, max(ref_lo.z + eps, p.z - mid_z)),
            ))
            for p in m.verts
        ]
    else:
        z = [p.z for p in m.verts]
        m.verts = [p - Vector((0, 0, (min(z) + max(z)) / 2)) for p in m.verts]
    bake_hide(m.object(), 512 if damaged else 1024, occlusion=4)  # its pits fold over in the kit's unwrap


info = {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_PROBE"],
        "inferred": ["lower edge of the mouth and the underside", "creases on the far side"]}
MODELS = {
    R: (build, info),
    R + ".damaged": (lambda: build(True), {**info, "variantOf": R}),
}

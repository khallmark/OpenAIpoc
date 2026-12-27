"""Scorched alien chambers. The same four tears recur across the living buildings.
The frame has lost most of its walls; the column retains only the central cord.
Heights are measured from the top of the floor slab, two steps into the storey.
"""

from functools import partial

from wreck_parts import Mesh, TAU, UP, bake, cos, material, prop, rand, rgb, sin

USES = ["wreck_parts.py"]
FORMS = {
    "heap": ("39F29", "41F29", "43F29", "44F29"),
    "column": ("39F30", "43F30"),
    "frame": ("43F31", "44F31"),
    "block": ("39F32", "41F32", "43F32", "44F32"),
}


def membrane(n, color, rough):
    # Raised cell walls survive in streaks along the direction of the fibres.
    pos = n.scaled((1, 1, .54))
    edge = n.cells(.52, "DISTANCE_TO_EDGE", pos)
    ridge = n.ramp(edge, .015, .12)
    grain = n.noise(.86, 4, pos, distort=.7)
    shade = n.math("MULTIPLY", ridge, n.ramp(grain, .31, .68))
    return n.mix(shade, color, rgb(0x120D10)), rough, (n.math("ADD", grain, shade), .23)


def build(name, form):
    m = Mesh(name)
    skin, cord, coal = (f"{name}.{slot}" for slot in ("skin", "vein", "dark"))
    material(skin, 0x672E48, .64, custom=membrane)
    material(cord, 0x381D1B, .77, custom=membrane)
    material(coal, 0x1D1516, .95, custom=membrane)
    slim = form == "column"
    whole = form == "block"
    # Height, half width, depth of tears, height variation, exposed surface.
    # The full block has unbroken square rims where adjacent cells meet.
    foot = 8 if slim else 12
    profile = [(-.72, foot, 0 if whole else .22, 0, skin),
               (.8, foot, 0 if whole else .33, .4, skin),
               (2, foot, .12 if whole else .52, .85, cord)]
    if form == "heap":
        profile += [(3.6, 9, .62, .6, cord), (5.5, 8, .67, 1.1, coal),
                    (7, 5, .5, .9, cord), (3.2, 2.1, .25, .6, coal)]
    else:
        waist = 12 if whole else 3.6 if slim else 7.8
        for z, width in ((4, 1.13), (6, .95), (8, 1), (10, .96), (12, 1.1), (14, 1.26)):
            profile.append((z, min(12, waist * width), .29 if whole else .5, .85, cord))
        rim = 8.6 if slim else 12
        profile += [(15.6, rim, .07 if whole else .29, .65, skin),
                    (17, rim, 0 if whole else .2, .53, skin),
                    (18, rim, 0 if whole else .12, 0, skin),
                    (17.8, rim * (.88 if whole else .65), .32, .18, skin),
                    (16.9, rim * (.79 if whole else .38), .5, .62, cord),
                    (13 if whole else 15, rim * (.56 if whole else .28), .38, .7, coal),
                    (12 if whole else 14, 1.6, .3, .48, coal)]

    last = None
    for j, (height, width, tear, ragged, mat) in enumerate(profile):
        row = []
        for i in range(40):
            a = TAU * i / 40
            x, y = cos(a), sin(a)
            # Fold the same scorched grooves down several rings, with a twist.
            groove = .5 + .5 * sin(7*a + .34*j + 1.7*sin(3*a))
            damage = .57 * groove + .43 * rand(13+j, i)
            r = width * (1 - tear * damage) / max(abs(x), abs(y))
            z = height + ragged * (2 * rand(47+j, i) - 1)
            if not whole and form != "heap":
                # Shorten the trunk gradually under the ragged overhang.
                z -= min(1, j/9) * ((1.45 if slim else .33) + 1.15*rand(19, i)**3)
            row.append(m.v((x*r, y*r, z*UP)))
        if last is None:
            m.cap(row, coal, flip=True)
        else:
            for i in range(40):
                k = (i+1) % 40
                finish = mat
                if mat == cord:
                    if i in (1, 2, 6, 7, 12, 15, 22, 23, 31, 33, 36, 37, 39) or rand(55+j, i) < .18:
                        finish = coal
                    elif i in (10, 19, 27, 28, 29, 32) and j < len(profile)-3:
                        finish = skin
                m.f((last[i], last[k], row[k], row[i]), finish)
        last = row
    # The burn ends in a blind pocket, even when seen from straight above.
    pit = m.v((0, 0, (profile[-1][0] - .8)*UP))
    for i, v in enumerate(last):
        m.f((v, last[(i+1) % len(last)], pit), coal)

    # Cords stretched between the torn edges, or snapped off in the loose heap.
    for i in range(12):
        a = TAU * (i+.45) / 12
        x, y = cos(a), sin(a)
        extent = (foot-1.25) / max(abs(x), abs(y))
        if form == "heap":
            high = 10.8 if i == 4 else 8.2 if i in (0, 10) else 3 + 5*rand(29, i)
            path = [(0, .94), (.2, .86), (.42, .56), (.76, .59), (1, .42)]
        else:
            high = 15.4 if slim else 16.7
            path = [(0, .79), (.16, .95), (.31, .76), (.49, .88), (.68, .74), (.85, .92), (1, .64)]
        points = []
        for j, (t, reach) in enumerate(path):
            r = extent * reach
            if slim and 0 < t < 1:
                r *= .53 + .4*t
            if form == "frame" and i in (1, 7):
                r *= .79
            sway = 1.5 * sin(2*i + 1.7*j) * sin(t*3.14)
            points.append((x*r-y*sway, y*r+x*sway, (t*high-.16)*UP))
        m.tube(points, lambda t: .32 + .57*(1-t) + .13*sin(15*t+i),
               (coal, cord, skin)[i % 3], sides=6)
    if whole:
        # Torn lobes protrude from the bottom of the cavity.
        for x, y, z, w, mat in ((-4, 2, 14, 2.4, cord), (1, 1, 13, 3, coal), (4, -4, 14, 1.8, skin)):
            m.ball((x, y, z*UP), (w, 1.3*w, 4.8), mat, sides=8, rings=5)
    bake([m.object()], 512, occlusion=4)


MODELS = {}
for form, tags in FORMS.items():
    name = f"burnt-tissue-{form}"
    MODELS[name] = (partial(build, name, form), prop(*tags))

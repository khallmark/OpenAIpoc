"""An old bathtub, two tiles long and heaped with gray rubble, and the low brown
mound that lies on the same streets. The plates do not say what the mound is,
so it is only a low round cap with a knob on top."""

from wreck_parts import *

USES = ["wreck_parts.py"]


def tub():
    p = "ruined-bathtub"

    def aged(n, c, r):
        k = n.ramp(n.noise(0.14, 2), 0.35, 0.7)
        return n.mix(n.math("MULTIPLY", k, 0.5), c, rgb(0xD0A28B)), n.math("ADD", r, n.math("MULTIPLY", k, 0.15)), None

    enamel = f"{p}.enamel.paint"
    material(enamel, 0xDFC09C, 0.34, 0.0, custom=aged, bevel=0)
    rim = f"{p}.rim.trim"
    material(rim, 0xDDBB98, 0.3, 0.0, custom=aged, bevel=0)
    legs = f"{p}.leg.plate"
    material(legs, 0x9A705A, 0.5, 0.3, bevel=0.1)
    rubble = stone(f"{p}.rubble.dark", 0x5F5856, 0x6E6D66, 0.7, 0.3)
    m = Mesh(p)
    n, base = 36, 2.7

    def edge(t):
        # The ends stand higher; the near side sags on the left.
        sag = smoothstep(-0.2, 0.55, -cos(t)) * smoothstep(0.0, 0.9, sin(t))
        return 9.6 + 0.9 * cos(t) ** 4 - 2.8 * sag

    def ring(f, k, lift=0.0):
        row = []
        for i in range(n):
            t = i * TAU / n
            c, s = (math.copysign(abs(q) ** 0.78, q) for q in (cos(t), sin(t)))
            row.append(m.v((-2 + 21.2 * f * c, -8.6 * f * s, (base + (edge(t) - base) * k + lift) * UP)))
        return row

    outer = [ring(0.62, 0), ring(0.80, 0.07), ring(0.90, 0.28), ring(0.95, 0.6), ring(0.965, 1, -0.7)]
    lip = [outer[-1], ring(1.0, 1, -0.55), ring(1.03, 1, -0.15), ring(1.0, 1, 0.2), ring(0.955, 1, 0.15), ring(0.925, 1, -0.25)]
    inner = [lip[-1], ring(0.88, 0.75), ring(0.80, 0.45), ring(0.72, 0.16), ring(0.56, 0.08)]
    m.grid(outer, enamel, wrap=True, flip=True)
    m.grid(lip, rim, wrap=True, flip=True)
    m.grid(inner, enamel, wrap=True, flip=True)
    m.cap(outer[0], enamel)
    # The rubble hides the floor of the bath until a fight destroys one half.
    m.cap(inner[-1], enamel, flip=True)
    # Rubble fills it to the rim and stands highest over the left end.
    rows, turns = [], 18
    for j, f in enumerate((0.89, 0.72, 0.5, 0.26, 0.0)):
        row = []
        for i in range(turns if f else 1):
            t = i * TAU / turns
            x, y = -2 + 21.4 * f * cos(t), 8.6 * f * sin(t)
            h = edge(t) - 1.7 if j == 0 else 7.6 + 3.6 * math.exp(-((x + 8) / 8) ** 2) * (1 - f * 0.5) + 1.5 * (rand(j + 2, i) - 0.5)
            row.append(m.v((x, -y, h * UP)))
        rows.append(row if f else row * turns)
    m.grid(rows, rubble, wrap=True, smooth=False, flip=True)
    for x, y, r, h, k in ((-10, -1.5, 4.0, 12.6, 1), (-3.5, 0.6, 3.4, 11.4, 2), (4.0, -0.8, 3.4, 9.4, 3), (-15, 2, 2.6, 8.8, 4), (10.5, 1.4, 2.2, 8.4, 5)):
        hull(m, [(x + r * (0.75 + 0.4 * rand(k, i)) * cos(i * TAU / 7), -y + r * (0.75 + 0.4 * rand(k, i)) * sin(i * TAU / 7) * 0.8, 6.4 * UP) for i in range(7)]
             + [(x + r * 0.6 * cos(i * TAU / 5 + k), -y + r * 0.5 * sin(i * TAU / 5 + k), (h - rand(k, i + 9)) * UP) for i in range(5)], rubble)
    # Two thin legs hold the right end. The left end lies on a stone.
    for s in (-1, 1):
        m.tube([(12.6, s * 3.6, 4.6 * UP), (14.0, s * 5.8, 4.5 * UP), (15.2, s * 7.6, 3.4 * UP), (15.7, s * 8.4, 1.6), (15.8, s * 8.6, 0.4)], lambda t: lerp(1.15, 0.85, t), legs, sides=6)
        m.lathe([(0.0, 1.5), (0.5, 1.45), (1.0, 0.9)], legs, axis="z", at=(15.8, s * 8.7, 0), sides=8)
    m.box((-16.5, -4.2, 0), (-8.5, 4.6, 3.1 * UP), rubble, 0.5)
    # Glazed surfaces show the grain of a quick bake.
    bpy.context.scene.cycles.samples = 64
    bake([m.object()], 1024, occlusion=6)


def mound():
    p = "brown-mound"
    rim = stone(f"{p}.rim.trim", 0x5E4229, 0x684B2A, 0.5, 0.2)
    body = stone(f"{p}.body.plate", 0x7E5E2A, 0x70512B, 0.6, 0.2)
    top = stone(f"{p}.top.claw", 0x74583B, 0x654A30, 0.6, 0.3)
    m = Mesh(p)
    m.lathe([(h * UP, r, mat) for r, h, mat in ((11.6, 0, rim), (11.4, 0.35, rim), (10.6, 0.6, rim), (10.2, 0.6, body),
             (8.4, 1.05, body), (6.6, 1.3, body), (6.2, 1.15, top), (5.4, 1.35, top), (4.9, 2.2, top), (3.6, 2.9, top), (1.9, 3.3, top), (0.0, 3.4, top))], rim, axis="z", sides=20, caps=False, flow=1)
    bake([m.object()], 512, occlusion=4)


MODELS = {
    "ruined-bathtub": (tub, prop("28F169", "28F170", inferred=["far side", "the stone under the left end", "what fills it"])),
    "brown-mound": (mound, prop("28F5", inferred=["what it is", "side away from the camera"])),
}

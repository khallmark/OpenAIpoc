"""Shared by the soft, sessile creatures: seams that lie on the skin, and the
rags of hide that fly apart when a sac bursts.

The rest pose holds the rags up and clear of the body, so neither darkens the
other in the bake. Every clip hides them inside it until it bursts."""

from flesh_parts import *


def net(s, scale, wide, warp=1.0):
    """Creases or veins that branch and meet: 1 on the line."""
    n = s.n
    drift = n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": scale * 1.6, "Detail": 3.0}).outputs["Color"], 1: (warp,) * 3}, operation="MULTIPLY").outputs[0]
    bent = n.new("VectorMath", {0: n.pos, 1: drift}, operation="ADD").outputs[0]
    return s.ramp(n.cells(scale, "DISTANCE_TO_EDGE", vector=bent), wide, wide * 0.15)


def seam(f, m, path, r, mat, sides=7, beads=0.2, sink=0.25):
    """A raised vein or scar on Flesh f. path is [(from, toward), ...]: rays
    from inside that find the skin."""
    pts = [f.on(a, b)[0] for a, b in path]
    out = []
    for p in sweep(pts, max(6, 3 * len(pts))):
        q = f.normal(np.array(p)[None])[0]
        for _ in range(3):
            p = p - Vector(q) * float(f.field(np.array(p)[None])[0])
        out.append(p - Vector(q) * (r * sink + 0.03))
    m.tube(out, lambda t: max(0.04, r * sin(pi * min(1, max(0, 0.03 + 0.94 * t))) ** 0.45 * (1 + beads * sin(t * 23))), mat, sides=sides)
    return out


def ride(f, m, start, soft):
    """Give the details added since vertex start the weights of the skin
    under them, so they stay on it when it swells or creeps."""
    for i, w in enumerate(f.weights(np.array([tuple(v) for v in m.verts[start:]]), soft), start):
        m.weights[i] = w


def pit(m, p, q, r, hide, wet, sides=10):
    """A sore: a rolled rim round a wet hole."""
    old, m.xf = m.xf, Matrix.Translation(p) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m.lathe([(-0.5 * r, r * 2.0), (0.05 * r, r * 1.5), (0.30 * r, r * 1.12), (0.1 * r, r * 0.85), (-0.3 * r, r * 0.6)], hide, axis="z", sides=sides, caps=False, flow=1)
    m.lathe([(-0.3 * r, r * 0.61), (-0.5 * r, 0.0)], wet, axis="z", sides=sides, caps=False, flow=1)
    m.xf = old


def apart(a, far):
    """Where the rest pose parks a rag: far is (outward, up)."""
    return Vector((far[0] * cos(math.radians(a)), far[0] * sin(math.radians(a)), far[1]))


def rag_bones(bones, rags, far):
    """rags is [(root, turn in degrees, length, width), ...]; the rest pose
    holds each one far further out."""
    for i, (p, a, long, _) in enumerate(rags):
        x, y, z = Vector(p) + apart(a, far)
        a = math.radians(a)
        bones[f"rag_{i}"] = ("root", (x, y, z), (x + long * cos(a), y + long * sin(a), z))


def rag_mesh(m, rags, far, hide, wet):
    """Torn flaps, thick at the root, with ragged, curling tips."""
    for i, (p, a, long, wide) in enumerate(rags):
        x, y, z = Vector(p) + apart(a, far)
        m.bone = f"rag_{i}"
        a = math.radians(a)
        out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        rows, n = [], 10
        for k in range(n + 1):
            t = k / n
            w = wide * (0.55 + 0.45 * sin(pi * min(1, 0.15 + t))) * (1 - t ** 6) * (1 + 0.17 * sin(k * 2.4 + i * 1.7)) + 0.03
            h = (0.42 * wide * (1 - t) ** 0.7 + 0.10) * (1 + 0.35 * sin(k * 1.9 + i))
            mid = Vector((x, y, z)) + out * long * t + side * wide * 0.55 * sin(t * 3.1 + i * 2.1) + Vector((0, 0, 0.05 * long * t * t * (i % 3) + 0.30 * wide * t * (1 + sin(k * 1.35 + i * 2.3))))
            rows.append([m.v(mid + side * u * w + Vector((0, 0, max(z - p[2] + 0.02 - mid.z, v * h)))) for u, v in ((1, 0.05), (0.62, 0.75), (0, 1.0), (-0.62, 0.75), (-1, 0.05), (0, 0.0))])
        m.grid(rows, hide if i % 4 else wet, wrap=True)
        m.f(rows[0][::-1], hide if i % 4 else wet)


def rag_pose(rags, far, out, lift=0.0, droop=0.0):
    """out runs from 0, hidden, to 1, spread out; lift throws them up and
    droop hangs the tips down, in degrees, until they rest on the ground."""
    k, pose = max(0.002, out), {}
    for i, (p, a, long, _) in enumerate(rags):
        up = lift * (0.6 + 0.4 * sin(i * 2.7))
        rest = math.degrees(math.asin(min(1, max(0, p[2] + up - 0.05) / (long * k))))
        down = min(rest, droop * (1 + 0.35 * sin(i * 2.1)))
        spin = Quaternion((0, 0, 1), math.radians(25 * (1 - out) * (1 if i % 2 else -1)))
        hang = Quaternion((-sin(math.radians(a)), cos(math.radians(a)), 0), math.radians(down))
        pose[f"rag_{i}"] = {"turn": spin @ hang, "size": (k, k, k), "move": tuple(Vector((0, 0, up)) - apart(a, far))}
    return pose

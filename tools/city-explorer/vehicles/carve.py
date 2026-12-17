# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "pillow>=10", "scipy>=1.11", "scikit-image>=0.22"]
# ///
"""Carve each vehicle hull from its city sprite facings and paint it from them.

Every flat-bank sprite constrains the hull from one heading: a point survives
only where it lands inside the silhouette in all eight views. Equip Craft
blueprints add an orthographic plan view for the 13 X-COM craft. Colours come
from the facings that see each vertex; vertices no facing sees (mostly the
underside) are flagged as inferred so the viewer can show them.

Local axes match craft.js: +X starboard, +Y nose, +Z up, one unit = one
sprite pixel along the city's isometric axes.
"""

import argparse
import json
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage import draw, measure

STEP = .5          # voxel edge in sprite pixels
ZS = 1.0           # city z pixels per horizontal voxel unit (verified per vehicle below)


def facing(k):
    """World nose and starboard vectors for flat-bank sprite k (N, NE, E, ... NW)."""
    a = k * np.pi / 4
    return np.array([np.sin(a), -np.cos(a)]), np.array([np.cos(a), np.sin(a)])


# Single-view UFOs are visual hulls of a body of revolution. Saucers spin
# about the vertical axis ("z"); the Probe is an egg along its nose ("y").
AXIS = "z"


def project(points, k, zs):
    if AXIS == "y":
        a = k * np.pi / 4
        c, s = np.cos(a), np.sin(a)
        x, z = points[..., 0] * c - points[..., 2] * s, points[..., 0] * s + points[..., 2] * c
        points = np.stack([x, points[..., 1], z], -1)
        k = 0
    nose, side = facing(k)
    x = points[..., 0] * side[0] + points[..., 1] * nose[0]
    y = points[..., 0] * side[1] + points[..., 1] * nose[1]
    return x - y, (x + y) / 2 - points[..., 2] * zs, x + y + points[..., 2] / zs


def masks(entry, root):
    views = []
    for file in entry["sprites"][: 1 if entry["kind"] == "ufo" else 8]:
        rgba = np.asarray(Image.open(root / file).convert("RGBA"))
        views.append(rgba)
    if entry["kind"] == "ufo":
        # One spinning facing. Treat the saucer as rotationally symmetric.
        views = views * 8
    return views


def plan_mask(entry, root):
    """Filled silhouette of the Equip Craft blueprint (cyan wireframe) in doll pixels."""
    rgb = np.asarray(Image.open(root / entry["equip"]).convert("RGB")).astype(int)
    # The crop starts 16 px left of and above the 256 px paper doll.
    rgb = rgb[16:272, 16:272]
    lines = (rgb[..., 1] > 150) & (rgb[..., 2] > 150) & (rgb[..., 0] < 120)
    lines = ndimage.binary_closing(lines, np.ones((5, 5)))
    filled = ndimage.binary_fill_holes(lines)
    label, n = ndimage.label(filled)
    if not n:
        return None
    sizes = ndimage.sum(filled, label, range(1, n + 1))
    return label == 1 + int(np.argmax(sizes))


def carve(views, zs, anchors, plan=None, radius=60, height=40):
    g = np.arange(-radius, radius, STEP)
    h = np.arange(-height, height, STEP)
    X, Y, Z = np.meshgrid(g, g, h, indexing="ij")
    pts = np.stack([X, Y, Z], -1).astype(np.float32)
    solid = np.ones(X.shape, bool)
    for k, rgba in enumerate(views):
        u, v, _ = project(pts, k, zs)
        cu = np.rint(u + anchors[k][0]).astype(int)
        cv = np.rint(v + anchors[k][1]).astype(int)
        H, W = rgba.shape[:2]
        inside = (cu >= 0) & (cu < W) & (cv >= 0) & (cv < H)
        hit = np.zeros(X.shape, bool)
        hit[inside] = rgba[cv[inside], cu[inside], 3] > 0
        solid &= hit
    if plan is not None:
        mask, scale, centre = plan
        pu = np.rint(centre[0] + X / scale).astype(int)
        pv = np.rint(centre[1] - Y / scale).astype(int)
        inside = (pu >= 0) & (pu < mask.shape[1]) & (pv >= 0) & (pv < mask.shape[0])
        keep = np.zeros(X.shape, bool)
        keep[inside] = mask[pv[inside], pu[inside]]
        solid &= keep
    return solid, (g, h)


def silhouette_fit(solid, grid, views, zs, anchors, pts=None):
    """Mean IoU between each sprite silhouette and the hull's projection, plus centroid error."""
    g, h = grid
    if pts is None:
        idx = np.argwhere(solid)
        if not len(idx):
            return 0, [(0, 0)] * len(views)
        pts = np.stack([g[idx[:, 0]], g[idx[:, 1]], h[idx[:, 2]]], -1)
    score, shifts = [], []
    for k, rgba in enumerate(views):
        u, v, _ = project(pts, k, zs)
        cu = np.rint(u + anchors[k][0]).astype(int)
        cv = np.rint(v + anchors[k][1]).astype(int)
        H, W = rgba.shape[:2]
        ok = (cu >= 0) & (cu < W) & (cv >= 0) & (cv < H)
        shadow = np.zeros((H, W), bool)
        shadow[cv[ok], cu[ok]] = True
        shadow = ndimage.binary_closing(shadow, np.ones((2, 2)))
        mask = rgba[..., 3] > 0
        score.append((shadow & mask).sum() / max(1, (shadow | mask).sum()))
        my, mx = np.argwhere(mask).mean(0)
        sy, sx = np.argwhere(shadow).mean(0) if shadow.any() else (my, mx)
        shifts.append((mx - sx, my - sy))
    return float(np.mean(score)), shifts


def fit(entry, root):
    views = masks(entry, root)
    best = None
    for zs in (1.0, 1.25, 1.5):
        anchors = []
        for rgba in views:
            my, mx = np.argwhere(rgba[..., 3] > 0).mean(0)
            anchors.append([mx, my])
        radius = max(max(v.shape[:2]) for v in views) * .75
        for _ in range(3):
            solid, grid = carve(views, zs, anchors, radius=radius, height=radius * .7)
            score, shifts = silhouette_fit(solid, grid, views, zs, anchors)
            anchors = [[a[0] + .6 * s[0], a[1] + .6 * s[1]] for a, s in zip(anchors, shifts)]
        if best is None or score > best[0]:
            best = (score, zs, anchors, radius)
    return views, best


def paint(verts, normals, views, zs, anchors, solid, grid, own_surface=False):
    """Colour each vertex from the facings that see it; flag the rest."""
    g, h = grid
    if own_surface:
        spts = verts
    else:
        surface = solid & ~ndimage.binary_erosion(solid)
        idx = np.argwhere(surface)
        spts = np.stack([g[idx[:, 0]], g[idx[:, 1]], h[idx[:, 2]]], -1)
    colour = np.zeros((len(verts), 3))
    weight = np.zeros(len(verts))
    best = np.zeros((len(verts), 3))
    best_w = np.zeros(len(verts))
    # Which facings see each vertex. The viewer samples those sprites per pixel.
    visible = np.zeros((len(verts), 8), np.uint8)
    for k, rgba in enumerate(views):
        nose, side = facing(k)
        # Direction from the hull toward the city camera, in local axes.
        world = np.array([1, 1, 1 / zs])
        local = np.array([world[0] * side[0] + world[1] * side[1],
                          world[0] * nose[0] + world[1] * nose[1], world[2]])
        local /= np.linalg.norm(local)
        H, W = rgba.shape[:2]
        su, sv, sd = project(spts, k, zs)
        zbuf = np.full((H, W), -1e9)
        cu = np.rint(su + anchors[k][0]).astype(int)
        cv = np.rint(sv + anchors[k][1]).astype(int)
        ok = (cu >= 0) & (cu < W) & (cv >= 0) & (cv < H)
        np.maximum.at(zbuf, (cv[ok], cu[ok]), sd[ok])
        u, v, d = project(verts, k, zs)
        pu = u + anchors[k][0]
        pv = v + anchors[k][1]
        iu, iv = np.rint(pu).astype(int), np.rint(pv).astype(int)
        ok = (iu >= 0) & (iu < W) & (iv >= 0) & (iv < H)
        seen = np.zeros(len(verts), bool)
        seen[ok] = (d[ok] >= zbuf[iv[ok], iu[ok]] - 1.6) & (rgba[iv[ok], iu[ok], 3] > 0)
        visible[:, k] = seen * 255
        facing_w = np.clip(normals @ local, 0, None) ** 2
        w = np.where(seen, facing_w + 1e-3, 0)
        sample = rgba[iv[seen], iu[seen], :3].astype(float)
        colour[seen] += w[seen, None] * sample
        weight += w
        # Remember the facing that looks at the surface most squarely.
        better = seen & (w > best_w)
        best[better] = rgba[iv[better], iu[better], :3]
        best_w[better] = w[better]
    observed = weight > 0
    colour[observed] /= weight[observed, None]
    # Averaging every facing smears panel lines and decals. Take most of the
    # colour from the squarest view and blend a little to hide seams.
    colour[observed] = .75 * best[observed] + .25 * colour[observed]
    # Unseen surfaces borrow the nearest observed colour, darkened as an underside.
    if observed.any() and (~observed).any():
        tree_src = verts[observed]
        from scipy.spatial import cKDTree
        _, near = cKDTree(tree_src).query(verts[~observed])
        colour[~observed] = colour[observed][near] * .55
    return colour.clip(0, 255).astype(np.uint8), observed, visible


def quad_fit(quads, views, zs, anchors):
    """Mean IoU between each sprite and the body's filled quads, rasterised on the
    viewer's pixel grid. A vertex splat rewards squashing the body, which packs
    its points closer, so it cannot judge a fit."""
    score = []
    for k, rgba in enumerate(views):
        u, v, _ = project(quads, k, zs)
        u, v = u + anchors[k][0], v + anchors[k][1]
        H, W = rgba.shape[:2]
        filled = np.zeros((H, W), bool)
        for qu, qv in zip(u, v):
            filled[draw.polygon(qv, qu, (H, W))] = True
        mask = rgba[..., 3] > 0
        score.append((filled & mask).sum() / max(1, (filled | mask).sum()))
    return float(np.mean(score))


def fit_body(verts, normals, quads, views, zs, anchors):
    """Per-axis scale and lift that best match all eight sprite outlines."""
    centre = (verts.min(0) + verts.max(0)) / 2
    state = np.array([1., 1., 1., 0., 0.])  # sx, sy, sz, y shift, z shift

    def apply(pts, st):
        out = centre + (pts - centre) * st[:3]
        out[..., 1] += st[3]
        out[..., 2] += st[4]
        return out

    def score(st):
        return quad_fit(apply(quads, st), views, zs, anchors)

    best = score(state)
    for step in (.12, .06, .03, .015):
        improved = True
        while improved:
            improved = False
            for i in range(5):
                for sign in (-1, 1):
                    trial = state.copy()
                    trial[i] = trial[i] * (1 + sign * step) if i < 3 else trial[i] + sign * step * 8
                    value = score(trial)
                    if value > best + 1e-4:
                        state, best, improved = trial, value, True
    n = normals / state[:3]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return apply(verts, state), n, best, state


def body_mesh(quads, solid, grid):
    """Triangulate a ground-thread body, scaled per axis to the carved extents."""
    g, h = grid
    idx = np.argwhere(solid)
    lo = np.array([g[idx[:, 0].min()], g[idx[:, 1].min()], h[idx[:, 2].min()]])
    hi = np.array([g[idx[:, 0].max()], g[idx[:, 1].max()], h[idx[:, 2].max()]])
    q = np.array(quads, float)
    blo, bhi = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0)
    q = lo + (q - blo) * (hi - lo) / (bhi - blo)
    centroid = q.reshape(-1, 3).mean(0)
    verts, faces, normals = [], [], []
    for a, b, c, d in q:
        n = np.cross(c - a, d - b)
        if not np.linalg.norm(n):
            continue
        n /= np.linalg.norm(n)
        mid = (a + b + c + d) / 4
        axis = np.array([0, mid[1], centroid[2]])
        out = mid - (axis if abs(mid[0]) > .2 else centroid)
        if n @ out < 0:
            n = -n
        # Subdivide so per-vertex sprite colour keeps detail.
        nu = max(1, int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) / .3)))
        nv = max(1, int(np.ceil(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) / .3)))
        base = len(verts)
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                verts.append((1 - v) * ((1 - u) * a + u * b) + v * ((1 - u) * d + u * c))
                normals.append(n)
        for j in range(nv):
            for i in range(nu):
                k = base + j * (nu + 1) + i
                faces += [[k, k + 1, k + nu + 2], [k, k + nu + 2, k + nu + 1]]
    return np.array(verts), np.array(normals), np.array(faces), q


BODIES = {}


def build(entry, root):
    """Single-view UFOs keep whichever axis of revolution fits the sprite better."""
    global AXIS
    AXIS = "z"
    result = build_once(entry, root)
    if entry["kind"] == "ufo":
        AXIS = "y"
        other = build_once(entry, root)
        if other[-1]["fit"] > result[-1]["fit"] + .01:
            return other
        AXIS = "z"
    return result


def build_once(entry, root):
    global STEP
    # Keep the grid near 200 voxels across so the large UFOs fit in memory.
    STEP = .5
    STEP = max(.5, max(max(v.shape[:2]) for v in masks(entry, root)) * 1.5 / 200)
    views, (score, zs, anchors, radius) = fit(entry, root)
    plan = None
    if entry.get("equip"):
        mask = plan_mask(entry, root)
        if mask is not None:
            # Some blueprints run off the paper doll, so search the scale and
            # fore-aft offset that best overlays the plan on the carved top view.
            solid, grid = carve(views, zs, anchors, radius=radius, height=radius * .7)
            top = solid.any(2)
            g = grid[0]
            cols = np.argwhere(mask.any(0))[:, 0]
            rows = np.argwhere(mask.any(1))[:, 0]
            xs = np.argwhere(top.any(1))[:, 0]
            ys = np.argwhere(top.any(0))[:, 0]
            guess = min((np.ptp(xs) + 1) * STEP / (np.ptp(cols) + 1), (np.ptp(ys) + 1) * STEP / (np.ptp(rows) + 1))
            cx = (cols.min() + cols.max()) / 2
            X, Y = np.meshgrid(g, g, indexing="ij")
            best_plan = None
            for scale in guess * np.linspace(.8, 1.25, 19):
                for cy in np.arange(rows.min() - 40, rows.max() + 40, 2.0):
                    pu = np.rint(cx + X / scale).astype(int)
                    pv = np.rint(cy - Y / scale).astype(int)
                    ok = (pu >= 0) & (pu < 256) & (pv >= 0) & (pv < 256)
                    m = np.zeros_like(top)
                    m[ok] = mask[pv[ok], pu[ok]]
                    iou = (m & top & ok).sum() / max(1, ((m | top) & ok).sum())
                    if best_plan is None or iou > best_plan[0]:
                        best_plan = (iou, scale, cy)
            plan = (mask, best_plan[1], (cx, best_plan[2]))
    solid, grid = carve(views, zs, anchors, None, radius=radius, height=radius * .7)
    score, _ = silhouette_fit(solid, grid, views, zs, anchors)
    carved_plan = False
    if plan is not None:
        # The blueprint only trims the hull when it keeps the sprite outlines.
        # Some plans omit wings or pods the sprites show (the Hawk's do).
        trimmed, _ = carve(views, zs, anchors, plan, radius=radius, height=radius * .7)
        trimmed_score, _ = silhouette_fit(trimmed, grid, views, zs, anchors)
        if trimmed_score >= score - .01:
            solid, score, carved_plan = trimmed, trimmed_score, True
    labels, n = ndimage.label(solid)
    if n > 1:
        sizes = ndimage.sum(solid, labels, range(1, n + 1))
        solid = labels == 1 + int(np.argmax(sizes))
    field = ndimage.gaussian_filter(solid.astype(np.float32), .8)
    verts, faces, normals, _ = measure.marching_cubes(np.pad(field, 1), .5, step_size=1)
    g, h = grid
    verts = (verts - 1) * STEP + np.array([g[0], g[0], h[0]])
    normals = -normals
    source, carved_fit, body_fit, body_scale = "carved", score, None, None
    if entry["key"] in BODIES:
        # The ground missions already model this car in sections. Keep its
        # shape, fit it to the city sprites and paint it from them.
        bv, bn, bf, quads = body_mesh(BODIES[entry["key"]], solid, grid)
        bv, bn, body_fit, body_scale = fit_body(bv, bn, quads, views, zs, anchors)
        # Carving matches the outlines almost by construction, so judge the
        # sectioned body on its own outline match instead of against it.
        if body_fit >= .7:
            verts, normals, faces, score, source = bv, bn, bf, body_fit, "ground body"
    colour, observed, visible = paint(verts, normals, views, zs, anchors, solid, grid, source != "carved")
    if source == "ground body":
        # The city sprites fix only height x zScale. Keep the ground body's own
        # height (closer to the UFOpaedia plate) and fold the fitted height
        # scale into zScale. Every classic-angle pixel stays put; folding after
        # painting keeps each vertex's colour and visibility as painted.
        sz = body_scale[2]
        verts = verts.copy()
        verts[:, 2] /= sz
        normals = normals * np.array([1, 1, sz])
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        zs = zs * sz
    bounds = [verts.min(0).round(2).tolist(), verts.max(0).round(2).tolist()]
    meta = {"fit": round(score, 3), "zScale": float(zs), "source": source, "carvedFit": round(carved_fit, 3), "bodyFit": body_fit and round(body_fit, 3),
            "bodyScale": None if body_scale is None else [round(float(x), 3) for x in body_scale],
            "axis": AXIS, "plan": plan is not None, "planCarved": carved_plan, "step": STEP,
            "anchors": [[round(float(a), 2) for a in k] for k in anchors],
            "plan_scale": float(plan[1]) if plan else None,
            "plan_centre": [float(c) for c in plan[2]] if plan else None,
            "bounds": bounds, "observed": round(float(observed.mean()), 3),
            "vertices": len(verts), "triangles": len(faces)}
    return verts, normals, faces, colour, observed, visible, meta


def pack(verts, normals, faces, colour, observed, visible):
    # int16 positions in 1/64 px, int8 normals, RGB + observed flag, uint16/uint32 indices.
    head = struct.pack("<II", len(verts), len(faces))
    parts = [np.rint(verts * 64).astype("<i2"), np.rint(normals * 127).astype("i1"),
             np.concatenate([colour, observed[:, None].astype(np.uint8) * 255], 1),
             faces.astype("<u4"), visible]
    return zlib.compress(head + b"".join(p.tobytes() for p in parts), 9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="Directory written by vehicles/assemble.py")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--bodies", type=Path, help="JSON from bodies.js (ground-mission car bodies)")
    args = parser.parse_args()
    catalog = json.loads((args.catalog / "catalog.json").read_text())
    if args.bodies:
        BODIES.update(json.loads(args.bodies.read_text()))
    for entry in catalog["vehicles"]:
        if args.only and entry["key"] not in args.only:
            continue
        verts, normals, faces, colour, observed, visible, meta = build(entry, args.catalog)
        (args.catalog / f"hull-{entry['key']}.bin").write_bytes(pack(verts, normals, faces, colour, observed, visible))
        entry["hull"] = {"file": f"hull-{entry['key']}.bin", **meta}
        print(entry["key"], meta)
        # Save after each vehicle so an interrupted run keeps finished hulls.
        (args.catalog / "catalog.json").write_text(json.dumps(catalog, separators=(",", ":")))
    (args.catalog / "catalog.json").write_text(json.dumps(catalog, separators=(",", ":")))

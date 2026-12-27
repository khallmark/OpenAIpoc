"""blender -b --factory-startup --python-exit-code 1 -P tower.py

Local Z-up Toronto GLBs. Dimensions here in metres, converted at the mesh boundary.
Profile: cntower.ca/history, cntower.ca/explore-the-tower, Concrete Construction's
The CN Tower (167 ft triangle, 12 brackets), Puente de Luz photo, 2025-08-25.
Visual references: Dzejsi Models (TurboSquid 1082947) and Ehsan Darvishi
(CGconnect a3fa4cb8) for the broadcast hardware and recessed underside.
The break at 414 m leaves the SkyPod and aerial in the map's fallen wreck.
"""
import json
import random
import struct
import tempfile
from math import cos, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

OUT = Path(__file__).resolve().parents[1] / 'toronto'
STEP = tau / 12
STONE, CUT, IRON, RUST, GLASS, TRIM, RED, VOID = range(8)
RADOME = 8
ROWS = RADOME + 1


def atlas(path):
    # Vertical slipform stains, individual pours, aggregate, rust blooms and reflected sky.
    rng = np.random.default_rng(347)
    n = 192
    y, x = np.mgrid[:n, :n] / n

    def noise(w, h):
        field = rng.standard_normal((h + 1, w + 1))
        i, j = (x*w).astype(int), (y*h).astype(int)
        u, v = x*w-i, y*h-j
        return ((1-v)*((1-u)*field[j, i]+u*field[j, i+1]) +
                v*((1-u)*field[j+1, i]+u*field[j+1, i+1]))

    grain = rng.standard_normal(x.shape)
    wash = noise(32, 3)*12 + noise(180, 8)*6 + noise(7, 4)*16
    grit = grain*11 + noise(85, 65)*10 + noise(18, 18)*9
    seams = (y*16 % 1 < .035)*22 + (x*7 % 1 < .014)*12
    oxide = np.clip((noise(12, 9)+noise(74, 53)*.55+grain*.25)*1.8, 0, 1)
    scar = np.clip((noise(8, 9)+noise(37, 44)*.5+grain*.26-1.25)*4, 0, 1)
    stone = wash*.84+grit-seams-scar*65
    surfaces = [([177, 170, 157], stone), ([122, 111, 95], grit*2+wash*.5),
                ([91, 102, 108], grit+wash*.6), ([163, 78, 41], grit*1.5+wash),
                ([47, 68, 83], 42*y-20+noise(3, 2)*9+18*(y+.4*x > .97)),
                ([202, 201, 193], wash*.45+grit*.46-16*(x*48 % 1 < .14)),
                ([155, 48, 40], wash+grit*.65), ([32, 34, 36], grit*.47)]
    tiles = []
    for k, (rgb, detail) in enumerate(surfaces):
        tile = rgb + detail[..., None]
        if k in (IRON, TRIM, STONE):
            tile += oxide[..., None] * ([8, -23, -40] if k == IRON else [-7, -15, -21])
        tiles.append(np.hstack([tile*f for f in (.49, .69, .86, 1.04)]))
    # Continuous wrap: the thin fabric shouldn't pick up the facets of the collision mesh.
    u = np.arange(4*n)/(4*n)
    v = y[:, :1]
    sky = .56 + .38*np.sin(v*tau/2) - .12*np.cos(v*tau/2)
    light = sky + .13*np.cos(tau*u-2.55)*np.sin(v*tau/2)
    seam = 1 - .13*np.exp(-((u*96 % 1)*9)**2)
    fabric = np.tile(grit*.4+wash*.32, (1, 4))
    tiles.append((light*seam)[..., None]*[207, 206, 200] + fabric[..., None])
    pixels = np.vstack(tiles).clip(0, 255)/255
    image = bpy.data.images.new('CN aggregate and enamel', n*4, n*ROWS, alpha=False)
    image.pixels.foreach_set(np.dstack([pixels, np.ones(pixels.shape[:2])]).astype('f').ravel())
    image.filepath_raw = str(path)
    image.file_format = 'PNG'
    image.save()
    image.pack()
    mat = bpy.data.materials.new('Toronto | slipform and steel')
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    shader = mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(tex.outputs[0], shader.inputs['Base Color'])
    mat.use_backface_culling = False
    return mat


def p(a, r, z, side=0):
    return Vector((r*cos(a)-side*sin(a), r*sin(a)+side*cos(a), z))


class Section:
    def __init__(self, name, *supports):
        self.name = name
        self.supports = supports
        self.vertices = {}
        self.faces = []
        self.uv = []

    def face(self, kind, points, shade=None, wrap=None):
        a, b, c = points[:3]
        normal = (b-a).cross(c-a).normalized()
        if shade is None:
            shade = min(3, max(0, int(2.05 + normal.dot((-1.15, .78, 1.45)))))
        self.faces.append([self.vertices.setdefault(tuple(v/.6), len(self.vertices)) for v in points])
        if wrap is not None:
            self.uv.extend((s, (RADOME+.02+.96*t)/ROWS) for s, t in wrap)
            return
        coords = [(0, 0), (1, 0), (1, 1), (0, 1)]
        # Crop smaller pieces out of the same sheet rather than shrinking the grain.
        w = min(.96, (b-a).length/6)
        h = min(.96, (points[-1]-a).length/18)
        u = .02 + (.96-w)*((a.x*.37+a.y*.29) % 1)
        v = .02 + (.96-h)*((a.z*.13+a.y*.17) % 1)
        self.uv.extend(((shade+u+s*w)/4, (kind+v+t*h)/ROWS) for s, t in coords[:len(points)])

    def bridge(self, lower, upper, kind):
        for i in range(len(lower)):
            self.face(kind, [lower[i-1], lower[i], upper[i], upper[i-1]])

    def cap(self, ring, kind):
        centre = sum(ring, Vector()) / len(ring)
        for i in range(len(ring)):
            self.face(kind, [ring[i-1], ring[i], centre])

    def rod(self, a, b, radius, kind=IRON):
        axis = (b-a).normalized()
        x = axis.orthogonal().normalized()*radius
        y = axis.cross(x)
        ends = [[v+x, v+y, v-x, v-y] for v in (a, b)]
        for v in ends[0] + ends[1]:
            v.z = min(414, max(0, v.z))
        self.bridge(*ends, kind)
        self.face(kind, ends[0][::-1])
        self.face(kind, ends[1])

    def build(self, material):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(list(self.vertices), [], self.faces)
        mesh.uv_layers.new().uv.foreach_set('vector', np.array(self.uv, 'f').ravel())
        mesh.materials.append(material)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)


def split(z, a):
    # Same edge on both halves. The last tear slopes down toward the fallen antenna.
    if z == 0:
        return 0
    if z == 414:
        return 408 + 1.15*sin(13*a) + .74*cos(7*a) - 2.8*cos(a-1.14)
    return z + .85*sin(5*a+z) + .56*cos(11*a-z)


def shaft(low):
    levels = [0, 42, 92, 145, 197, 251, 296, 335, 368, 391, 414]
    support = []
    for k, (lo, hi) in enumerate(zip(levels, levels[1:])):
        name = f'cn_core_{k}' if k < 7 else ['cn_hub', 'cn_mast_lower', 'cn_mast_break'][k-7]
        core = Section(name, *support)
        support = [name]
        sides = 6 if low else 36
        rings = []
        for z in (lo, hi):
            corners = [p(i*tau/6, 6.8-z*.0048, 0) for i in range(7)]
            ring = []
            for i in range(sides):
                j, t = divmod(i*6/sides, 1)
                pt = corners[int(j)].lerp(corners[int(j)+1], t)
                pt.z = split(z, i*tau/sides)
                ring.append(pt)
            rings.append(ring)
        core.bridge(*rings, STONE)
        core.cap(rings[0][::-1], CUT)
        if hi < 414:
            core.cap(rings[1], CUT)
        else:
            rim = [Vector((v.x*.73, v.y*.73, v.z-.34)) for v in rings[1]]
            core.bridge(rings[1], rim, CUT)
            bottom = [Vector((v.x, v.y, 393)) for v in rim]
            core.bridge(rim, bottom, VOID)
            core.cap(bottom, VOID)
            rng = random.Random(414)
            for i, v in enumerate(rim):
                if low and i % 2:
                    continue
                foot = Vector((v.x*1.14, v.y*1.14, v.z-.5))
                elbow = foot + Vector((0, 0, rng.uniform(1, 2)))
                tip = elbow + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.random()*2))
                tip.z = min(tip.z, 414) if i else 414
                core.rod(foot, elbow, .11, RUST)
                core.rod(elbow, tip, .1, RUST)
        # Clad transmitter cabinets and corroded aerial frames stay with their mast section.
        if lo == 368:
            for j in range(3):
                a = tau*j/3 + tau/6
                cabinet = [[p(a, d, z, s) for d, s in
                            [(3, -2.4), (6.3, -2.4), (6.9, -1.8), (6.9, 1.8), (6.3, 2.4), (3, 2.4)]]
                           for z in (371, 376)]
                core.bridge(*cabinet, TRIM)
                core.cap(cabinet[0][::-1], IRON)
                core.cap(cabinet[1], IRON)
                if low:
                    continue
                for z in (373, 373.3, 373.6):
                    core.rod(p(a, 6.94, z, -.7), p(a, 6.94, z, .7), .12, VOID)
                for s in (-1.65, 1.65):
                    core.rod(p(a, 4, 368.5, s), p(a, 6.6, 371, s), .13, RUST)
                for z in (370, 383):
                    core.rod(p(a, 4, z), p(a, 8.3, z), .22)
                    core.rod(p(a, 4, z-2), p(a, 8, z), .12)
                    core.rod(p(a, 7.65, z), p(a, 7.65, z+1.85), .69, TRIM)
        if lo >= 368 and not low:
            for a in (0, tau/3, 2*tau/3):
                for z in (range(379, 390, 3) if lo == 368 else range(393, 403, 3)):
                    for s in (-1.25, 1.25):
                        core.rod(p(a, 4, z, s), p(a, 6.2, z, s), .073, RUST)
                        core.rod(p(a, 6.2, z, s), p(a, 6.2, z+3, s), .074)
                        core.rod(p(a, 6.2, z, s), p(a, 6.2, z+3, -s), .05, RUST)
                    core.rod(p(a, 6.2, z, -1.25), p(a, 6.2, z, 1.25), .076)
        yield core
        if lo >= 335:
            continue
        for j in range(3):
            a = tau*j/3
            rib = Section(f'cn_rib_{j}_{k}', name)
            # Swept buttress with a chamfered nose. A torn strip reveals the steel cage.
            def reach(z):
                return 8.35 + 21.05*(1-z/335)**1.78

            hurt = j == (0, 2, 1, 1, 0, 2, 0)[k]
            mid = lo + (hi-lo)*(.48+.14*sin(5*k))
            slices = [(lo, 0), (hi, 0)]
            if not low:
                slices[1:1] = ([(mid-6, 0), (mid-4, 1.1), (mid, 1.65), (mid+3, .8),
                                (mid+5, 0)] if hurt else [(mid, 0)])
            last = None
            for z, loss in slices:
                r = reach(z)-loss
                w = 3.55-z*.004
                outline = [(4, -4.2), (r-.6, -w), (r, -w+.6), (r, w-.6), (r-.6, w), (4, 4.2)]
                edge = [p(a, d, split(z, a+i*.36), s) for i, (d, s) in enumerate(outline)]
                if loss:
                    for i in range(1, 5):
                        edge[i] += p(a, .31*sin(z+3*i), .54*cos(z*2+i), .36*sin(z+i))
                if last:
                    for i in range(6):
                        kind = CUT if hurt and not low and mid-6 < z <= mid+5 and 2 <= i <= 4 else STONE
                        rib.face(kind, [last[i-1], last[i], edge[i], edge[i-1]])
                else:
                    rib.cap(edge[::-1], CUT)
                last = edge
            rib.cap(last, CUT)
            if hurt and not low:
                for i in range(-4, 5):
                    start = p(a, reach(mid-8)-.26, mid-8, i*.38)
                    end = p(a, reach(mid+7)-.26, mid+7, i*.38)
                    if (i+k) % 4 == 0:
                        rib.rod(start, start.lerp(end, .42)+p(a, .67, .4, .22), .075, RUST)
                        rib.rod(end, start.lerp(end, .68)+p(a, .34, 0, -.15), .075, RUST)
                    else:
                        rib.rod(start, end, .075, RUST)
                for i in range(-4, 5):
                    z = mid+i*.85
                    rib.rod(p(a, reach(z)-.39, z, -1.6), p(a, reach(z)-.39, z, 1.6), .055)
            yield rib
            lift = Section(f'cn_lift_{j}_{k}', name)
            a += tau/6
            def rail(z, s):
                return p(a, 7.2-z*.004, z, s)
            lift.face(GLASS, [rail(lo, -1.64), rail(lo, 1.64), rail(hi, 1.64), rail(hi, -1.64)], 1)
            for s in (-1.64, 1.64):
                lift.face(IRON, [rail(lo, s), p(a, 4, lo, s), p(a, 4, hi, s), rail(hi, s)])
            if not low:
                for s in (-1.6, 0, 1.6):
                    lift.rod(rail(lo, s), rail(hi, s), .115)
                for z in range(lo+1, hi, 2):
                    lift.rod(rail(z, -1.64), rail(z, 1.64), .088, TRIM)
            yield lift


def pod(low):
    for sector in range(12):
        deck = Section(f'cn_deck_{sector:02}', 'cn_hub')
        a = sector*STEP
        count = 2 if low else 8

        # Each closed annular slice has its own exposed radial cut faces.
        def band(kind, profile, torn=False):
            for i in range(count+1):
                angle = a+STEP*i/count
                edge = [p(angle, r, z, .23*sin(z*4+r*7+angle*6)) for r, z in profile]
                if i:
                    for j in range(len(edge)):
                        panel = [previous[j-1], edge[j-1], edge[j], previous[j]]
                        if (torn and 2 <= j <= 11 and 2 <= i <= 6
                                and (i-4)**2 + ((j-7)/2)**2 < 10-sector*.64):
                            if j in (2, 11) or i in (2, 6) or (i+j+sector) % 7 == 0:
                                deck.face(kind, panel[:3] if (i+j) % 2 else panel[1:])
                            deck.rod(previous[j-1], previous[j], .085, RUST)
                        elif kind == RADOME and 2 <= j < len(edge)-1:
                            wrap = [((sector+x/count)/12, (y-1)/(len(edge)-3))
                                    for x, y in [(i-1, j-1), (i, j-1), (i, j), (i-1, j)]]
                            deck.face(kind, panel, wrap=wrap)
                        else:
                            deck.face(kind, panel)
                if i in (0, count):
                    deck.cap(edge if not i else edge[::-1], CUT)
                previous = edge

        band(VOID, [(4, 338), (14, 338), (14, 359), (4, 359)])
        band(IRON, [(13.8, 333.5), (16.6, 333.5), (16.6, 334), (13.8, 334)])
        # Rounded microwave shroud, with a narrow lip and a dark well inside it.
        segments = 5 if low else 12
        arc = [(16+3.9*sin(tau*i/(2*segments)), 337.75-3.85*cos(tau*i/(2*segments)))
               for i in range(segments+1)]
        band(RADOME, [(13.9, 333.9), *arc, (13.9, 341.6)], not low and sector in (3, 8))
        band(IRON, [(14, 341.5), (16.8, 341.5), (20.1, 344.5), (14, 344.5)])
        for z, r, h in [(344.5, 20.6, 1.5), (348, 20.7, 2.05), (353.1, 21.3, 1.65)]:
            band(TRIM, [(13.9, z), (r, z), (r, z+h), (13.9, z+h)])
        band(IRON, [(13.9, 354.75), (19, 354.75), (14.2, 360), (13.9, 360)])
        band(RED, [(4, 360), (14.3, 360), (14.3, 361.4), (4, 361.4)])
        band(TRIM, [(4, 361.4), (14.65, 361.4), (14.65, 365.5), (4, 365.5)])
        for i in range(count):
            t, u = a+STEP*i/count, a+STEP*(i+1)/count
            for row, (z, r, top, end) in enumerate([(346, 20.48, 348, 20.48),
                                                     (350.05, 20.5, 353.1, 21.18)]):
                rng = random.Random(1000*sector+100*row+8*i//count)
                b, c, d, e = p(t, r, z), p(u, r, z), p(u, end, top), p(t, end, top)
                broken = rng.random() < (.85 if sector in (2, 7, 10) else .26)
                shade = rng.choice([1, 2, 3])
                if not broken:
                    deck.face(GLASS, [b, c, d, e], shade)
                elif not low:
                    if rng.random() < .78:
                        shard = c.lerp(d, rng.uniform(.13, .65))
                        deck.face(GLASS, [b, c, shard], shade)
                        deck.rod(b, shard, .028, TRIM)
                    if rng.random() < .65:
                        deck.face(GLASS, [e, e.lerp(b, rng.uniform(.1, .61)),
                                          e.lerp(d, rng.uniform(.25, .94))], 3)
                if not low:
                    deck.rod(b, e, .086)
                    deck.rod(p(t, 15, z), p(t, 15, top), .15, RUST)
            if not low:
                deck.rod(p(t, 16.85, 341.5), p(t, 20.2, 344.5), .28 if i == 0 else .055, STONE)
                for r, z in [(18.05, 342.55), (19.13, 343.51), (21.28, 354.78)]:
                    deck.rod(p(t, r, z), p(u, r, z), .066)
                if i % 2 == 0:
                    deck.rod(p(t, 19, 354.75), p(t, 20.45, 357.2), .085)
                deck.rod(p(t, 20.45, 357.2), p(u, 20.45, 357.2), .09, TRIM)
                deck.rod(p(t, 19.06, 354.75), p(t, 14.25, 360), .045, TRIM)
        angle = a+STEP/2
        deck.rod(p(angle, 6, 332), p(angle, 14.5, 338.5), .64, STONE)
        deck.rod(p(angle, 6, 336.8), p(angle, 14.5, 336.8), .52, IRON)
        if not low:
            deck.rod(p(a, 5, 365.6), p(a, 14.6, 365.6), .14)
            deck.rod(p(a, 14.6, 365.6), p(angle, 14.6, 365.6), .15)
            deck.rod(p(angle, 14.6, 365.6), p(a+STEP, 14.6, 365.6), .15)
            deck.rod(p(angle, 14, 365.5), p(angle, 14, 368+sector%4), .13, IRON)
            if sector in (1, 5, 9):
                for s in (-.65, .65):
                    deck.rod(p(angle, 21.8, 344, s), p(angle, 21.8, 356, s), .1, RUST)
                    deck.rod(p(angle, 19, 345, s), p(angle, 21.8, 345, s), .14)
                for z in range(344, 356):
                    deck.rod(p(angle, 21.8, z, -.65), p(angle, 21.8, z, .65), .085)
        yield deck


def export(low, material):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    graph = {}
    for part in [*shaft(low), *pod(low)]:
        part.build(material)
        graph[part.name] = part.supports
    path = OUT / ('tower-low.glb' if low else 'tower.glb')
    bpy.ops.export_scene.gltf(filepath=str(path), export_yup=False, export_normals=False,
                              export_image_format='AUTO', export_cameras=False)
    # Blender's ID properties cannot reliably round-trip empty string arrays.
    data = path.read_bytes()
    end = 20 + struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:end])
    for node in doc['nodes']:
        node['extras'] = {'supports': graph[node['name']]}
        if node['name'].startswith('cn_core_'):
            node['extras']['strength'] = 3
    chunk = json.dumps(doc, separators=(',', ':')).encode()
    chunk += b' ' * (-len(chunk) % 4)
    size = 20 + len(chunk) + len(data) - end
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, size, len(chunk), b'JSON') + chunk + data[end:])


with tempfile.TemporaryDirectory() as tmp:
    material = atlas(Path(tmp) / 'tower.png')
    export(True, material)
    export(False, material)

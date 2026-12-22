import * as T from "../characters/three.module.min.js";
import { itemModel, emptyModel } from "./equipment.js";

// The carved hulls and their mounts, shared by this viewer and the model
// library's comparison. Axes: +X starboard, +Y nose, +Z up.

const data = (f) => new URL(`data/${f}`, import.meta.url).href;

// The ?lab experiment, for this viewer and the model library. See lab.js.
export const lab = new URLSearchParams(location.search).has("lab") ? await import("../lab.js").catch(() => null) : null;
export const trial = lab?.panel(["undither", "mask"], () => dispatchEvent(new Event("lab")));
if (trial) window.lab = { ...lab, ...trial };

// Paint each pixel from the sprite facing that sees it most squarely, using
// the same projection and anchors as carve.py. Vertex colours only fill in
// where no facing sees the surface. Outputs raw palette colours, unconverted.
export const hullMaterial = () => new T.ShaderMaterial({
  side: T.DoubleSide,
  vertexColors: true,
  uniforms: {
    atlas: { value: null }, atlasSize: { value: new T.Vector2(1, 1) }, cell: { value: 1 },
    anchors: { value: Array.from({ length: 8 }, () => new T.Vector2()) },
    sizes: { value: Array.from({ length: 8 }, () => new T.Vector2()) },
    zs: { value: 1 }, sharp: { value: 40 }, mode: { value: 0 }, lit: { value: 1 }, axisY: { value: false },
    view: { value: new T.Vector3(0, 0, 1) },
  },
  vertexShader: `attribute vec4 vis0, vis1;
    varying vec3 vP, vN, vC;
    varying vec4 vV0, vV1;
    void main() {
      vP = position; vN = normal; vC = color; vV0 = vis0; vV1 = vis1;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
    }`,
  fragmentShader: `uniform sampler2D atlas;
    uniform vec2 atlasSize, anchors[8], sizes[8];
    uniform float cell, zs, sharp, mode, lit;
    uniform vec3 view;
    uniform bool axisY;
    varying vec3 vP, vN, vC;
    varying vec4 vV0, vV1;
    void main() {
      vec3 N = normalize(vN) * (gl_FrontFacing ? 1. : -1.);
      vec3 paint = pow(max(vC, 0.), vec3(1. / 2.2));
      if (mode > 1.5) paint = vec3(.74, .78, .83);
      if (mode < .5) {
        float vis[8];
        vis[0] = vV0.x; vis[1] = vV0.y; vis[2] = vV0.z; vis[3] = vV0.w;
        vis[4] = vV1.x; vis[5] = vV1.y; vis[6] = vV1.z; vis[7] = vV1.w;
        vec3 sum = vec3(0.);
        float sw = 0.;
        for (int k = 0; k < 8; k++) {
          if (vis[k] < .5 || sizes[k].x < 1.) continue;
          float a = float(k) * .78539816;
          vec2 nose = vec2(sin(a), -cos(a)), side = vec2(cos(a), sin(a));
          vec3 q = vP;
          vec3 l = normalize(vec3(side.x + side.y, nose.x + nose.y, 1. / zs));
          if (axisY) {
            // Egg-shaped UFOs: facing k is a turn about the nose (carve.py AXIS "y").
            float c = cos(a), sn = sin(a);
            q = vec3(vP.x * c - vP.z * sn, vP.y, vP.x * sn + vP.z * c);
            nose = vec2(0., -1.); side = vec2(1., 0.);
            l = normalize(vec3(c + sn / zs, -1., -sn + c / zs));
          }
          float x = q.x * side.x + q.y * nose.x, y = q.x * side.y + q.y * nose.y;
          vec2 p = floor(vec2(x - y, .5 * (x + y) - q.z * zs) + anchors[k] + .5);
          if (any(lessThan(p, vec2(0.))) || any(greaterThanEqual(p, sizes[k]))) continue;
          vec4 s = texture2D(atlas, (p + vec2(float(k) * cell, 0.) + .5) / atlasSize);
          if (s.a < .5) continue;
          // View-dependent: the facing nearest the camera dominates, so a
          // classic angle shows its own sprite and orbiting cross-fades.
          // A smooth weight keeps orbiting continuous; a hard "best facing"
          // switch popped halfway between facings.
          float w = (max(0., dot(N, l)) + .05) * exp(sharp * (dot(l, view) - 1.));
          sum += w * s.rgb; sw += w;
        }
        if (sw > 0.) paint = sum / sw;
      }
      float sun = max(0., dot(N, normalize(vec3(-.4, .3, .9))));
      vec3 shade = paint * (lit > .5 ? .62 + .5 * sun + .1 * N.z : 1.);
      gl_FragColor = vec4(shade, 1.);
    }`,
});

// Sprite facings packed side by side, one cell each, in the carve's order.
// Resolves to a commit function, so select() can drop it if the user has
// moved on to another vehicle while the sprites loaded.
export async function spriteAtlas(v, material, image) {
  const files = Array.from({ length: 8 }, (_, k) => v.sprites[v.kind === "ufo" ? 0 : k]);
  const ims = await Promise.all(files.map((f) => new Promise((ok) => {
    const im = image(f);
    if (im.complete && im.naturalWidth) ok(im); else im.addEventListener("load", () => ok(im), { once: true });
  })));
  const cell = Math.max(...ims.map((im) => im.naturalWidth));
  const H = Math.max(...ims.map((im) => im.naturalHeight));
  const pack = (pictures) => {
    const c = document.createElement("canvas");
    c.width = cell * 8; c.height = H;
    const g = c.getContext("2d");
    pictures.forEach((im, k) => g.drawImage(im, k * cell, 0));
    return c;
  };
  const c = pack(ims), tex = new T.CanvasTexture(c);
  tex.magFilter = tex.minFilter = T.NearestFilter;
  tex.generateMipmaps = false;
  tex.flipY = false;
  return () => {
    const u = material.uniforms;
    u.atlas.value?.dispose();
    u.atlas.value = tex;
    if (lab) {
      const twin = lab.twins(tex, (show) => pack(ims.map((im) => lab.undithered(im, show))));
      const choose = () => { u.atlas.value = twin(trial.state); };
      material.userData.retire?.();
      material.userData.retire = () => {
        removeEventListener("lab", choose);
        for (const made of twin.made) made?.dispose();
      };
      addEventListener("lab", choose);
      choose();
    }
    u.atlasSize.value.set(c.width, c.height);
    u.cell.value = cell;
    u.zs.value = v.hull.zScale;
    // Facing directions tilt toward vertical as zScale drops, which brings
    // neighbouring facings closer. Keep their falloff at least as sharp as
    // at zScale 1 so a low-zScale hull doesn't bleed its neighbours' sprites.
    const near = (q) => (Math.SQRT2 + 1 / q ** 2) / (2 + 1 / q ** 2);
    u.sharp.value = Math.max(40, (40 * (1 - near(1))) / (1 - near(v.hull.zScale)));
    u.axisY.value = v.hull.axis === "y";
    ims.forEach((im, k) => {
      u.sizes.value[k].set(im.naturalWidth, im.naturalHeight);
      u.anchors.value[k].fromArray(v.hull.anchors?.[k] ?? [0, 0]);
    });
  };
}

const hulls = new Map();

export async function loadHull(v) {
  if (hulls.has(v.key)) return hulls.get(v.key);
  const res = await fetch(data(v.hull.file));
  const raw = await new Response(res.body.pipeThrough(new DecompressionStream("deflate"))).arrayBuffer();
  const [nv, nf] = new Uint32Array(raw, 0, 2);
  let o = 8;
  const take = (Type, n, bytes) => { const a = new Type(raw.slice(o, o + n * bytes)); o += n * bytes; return a; };
  const pos = take(Int16Array, nv * 3, 2), nor = take(Int8Array, nv * 3, 1), rgba = take(Uint8Array, nv * 4, 1);
  const index = take(Uint32Array, nf * 3, 4);
  // Older catalogs lack the per-facing visibility block; treat every facing as unseen.
  const visible = o < raw.byteLength ? take(Uint8Array, nv * 8, 1) : new Uint8Array(nv * 8);
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.BufferAttribute(Float32Array.from(pos, (x) => x / 64), 3));
  g.setAttribute("normal", new T.BufferAttribute(Float32Array.from(nor, (x) => x / 127), 3));
  const paint = new Float32Array(nv * 3), marked = new Float32Array(nv * 3), c = new T.Color();
  for (let i = 0; i < nv; i++) {
    c.setRGB(rgba[4 * i] / 255, rgba[4 * i + 1] / 255, rgba[4 * i + 2] / 255, T.SRGBColorSpace);
    paint.set([c.r, c.g, c.b], 3 * i);
    if (rgba[4 * i + 3]) marked.set([c.r * 0.35, c.g * 0.35, c.b * 0.35], 3 * i);
    else marked.set([1, 0.1, 0.75], 3 * i);
  }
  g.setIndex(new T.BufferAttribute(index, 1));
  const vis = new T.InterleavedBuffer(visible, 8);
  g.setAttribute("vis0", new T.InterleavedBufferAttribute(vis, 4, 0, true));
  g.setAttribute("vis1", new T.InterleavedBufferAttribute(vis, 4, 4, true));
  g.computeBoundingBox();
  const entry = { geometry: g, paint, marked };
  hulls.set(v.key, entry);
  return entry;
}

// ---- Slot geometry -------------------------------------------------------
// Doll pixels to hull units. Equip Craft craft use the fitted blueprint
// overlay; other vehicles spread their layout across the carved hull.
export function dollMap(v, box) {
  if (v.hull.plan) {
    const s = v.hull.plan_scale, [cx, cy] = v.hull.plan_centre;
    return { cell: 16 * s, at: (px, py) => [(px - cx) * s, (cy - py) * s], measured: true };
  }
  let x0 = 16, y0 = 16, x1 = 0, y1 = 0;
  for (const { rect: [x, y, w, h] } of v.slots) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x + w); y1 = Math.max(y1, y + h); }
  const sx = (box.max.x - box.min.x) * 0.8 / (16 * Math.max(1, x1 - x0));
  const sy = (box.max.y - box.min.y) * 0.8 / (16 * Math.max(1, y1 - y0));
  const s = Math.min(sx, sy), mx = 8 * (x0 + x1), my = 8 * (y0 + y1);
  const ox = (box.min.x + box.max.x) / 2, oy = (box.min.y + box.max.y) / 2;
  return { cell: 16 * s, at: (px, py) => [ox + (px - mx) * s, oy - (py - my) * s], measured: false };
}

const ray = new T.Raycaster();
function surface(hull, x, y, box) {
  const hits = (dir, z) => {
    ray.set(new T.Vector3(x, y, z), new T.Vector3(0, 0, dir));
    return ray.intersectObject(hull)[0]?.point.z;
  };
  return { top: hits(-1, box.max.z + 10), bottom: hits(1, box.min.z - 10) };
}

// Where an item of the given size sits inside a slot, in doll cells.
export function itemRect(slot, item) {
  const [x, y, w, h] = slot.rect, [iw, ih] = item ? item.size : [w, h];
  const off = (a, room) => (a === 0 ? 0 : a === 1 ? (room) / 2 : room);
  return [x + off(slot.align[0], w - iw), y + off(slot.align[1], h - ih), iw, ih];
}

export function placeModel(hull, v, slot, item, map, box) {
  const [rx, ry, w, h] = itemRect(slot, item);
  const [lx, ly] = map.at(16 * (rx + w / 2), 16 * (ry + h / 2));
  const model = item ? itemModel(item, map.cell) : emptyModel(slot, map.cell);
  const s = surface(hull, lx, ly, box), mid = (box.min.z + box.max.z) / 2;
  const inside = s.top !== undefined, iw = w * map.cell, il = h * map.cell;
  const z = inside ? (s.top + s.bottom) / 2 : mid;
  // First hull hit along a horizontal ray from outside toward the slot.
  const cast = (from, dir) => {
    ray.set(from, dir);
    return ray.intersectObject(hull)[0]?.point;
  };
  let x = lx, y = ly, top = z;
  const halfWidth = (box.max.x - box.min.x) / 2, side = Math.sign(lx) || 1;
  if (slot.type === "general" || (slot.type === "weapon" && (v.kind === "ground" || Math.abs(lx) < halfWidth * 0.25))) {
    // Turrets and modules sit on the deck. Modules are flat plates.
    // Ground turrets bring their own ring, so seat them on the deck.
    top = (s.top ?? box.max.z) + (slot.type === "general" ? 0.05 : v.kind === "ground" ? 0 : iw * 0.15);
  } else if (slot.type === "weapon") {
    // Wing and flank weapons hang on the outer skin at the slot's station.
    const hit = cast(new T.Vector3(side * (halfWidth * 4 + 50), ly, z), new T.Vector3(-side, 0, 0));
    if (hit && side * hit.x > side * lx - iw) x = hit.x + side * iw * 0.35;
  } else if (ly > (box.min.y + box.max.y) / 2) {
    // A forward engine bay (Phoenix, Stormdog) shows as an intake on the deck.
    top = (s.top ?? box.max.z) - il * 0.1;
  } else {
    // Engines fill the tail: push the nozzle just behind the aft skin.
    const hit = cast(new T.Vector3(lx, box.min.y - 50, z), new T.Vector3(0, 1, 0));
    if (hit) y = Math.min(ly, hit.y + il * 0.3);
  }
  model.position.set(x, y, top);
  model.userData = { slot, inside };
  return model;
}

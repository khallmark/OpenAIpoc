import * as T from "../characters/three.module.min.js";
import { canon, itemModel, emptyModel } from "./equipment.js";

// Hull meshes are carved from the eight city sprite facings (vehicles/carve.py).
// Mounts come from the Equip Craft slot rectangles. Changing an item rebuilds
// only that slot's model, so the hull and camera stay put.

const $ = (s) => document.querySelector(s);
const data = (f) => new URL(`data/${f}`, import.meta.url).href;
const catalog = await (await fetch(data("catalog.json"))).json();
const items = catalog.items;
const GROUPS = [["ufo", "Alien craft"], ["air", "Aircraft"], ["ground", "Ground vehicles"]];

const canvas = $("#stage");
const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new T.Scene();
scene.add(new T.AmbientLight(0xffffff, 1.1));
const sun = new T.DirectionalLight(0xffffff, 1.6);
sun.position.set(-40, 30, 80);
scene.add(sun);
const fill = new T.DirectionalLight(0xbcd2ff, 0.5);
fill.position.set(50, -60, -20);
scene.add(fill);
const orbitCam = new T.OrthographicCamera(-1, 1, 1, -1, -2000, 2000);
orbitCam.up.set(0, 0, 1);
// The classic camera reproduces the city's sprite projection exactly.
const classicCam = new T.Camera();
classicCam.matrixAutoUpdate = false;
const stand = new T.Group(); // rotates for the sprite facings
scene.add(stand);

let vehicle, hull, mounts, loadout, facing = -1, yaw = -0.75, pitch = 0.55, zoom = 1, showInferred = false, clay = false, bare = false;
// Paint each pixel from the sprite facing that sees it most squarely, using
// the same projection and anchors as carve.py. Vertex colours only fill in
// where no facing sees the surface. Outputs raw palette colours, unconverted.
const hullMat = new T.ShaderMaterial({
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
async function spriteAtlas(v) {
  const files = Array.from({ length: 8 }, (_, k) => v.sprites[v.kind === "ufo" ? 0 : k]);
  const ims = await Promise.all(files.map((f) => new Promise((ok) => {
    const im = image(f);
    if (im.complete && im.naturalWidth) ok(im); else im.addEventListener("load", () => ok(im), { once: true });
  })));
  const cell = Math.max(...ims.map((im) => im.naturalWidth));
  const H = Math.max(...ims.map((im) => im.naturalHeight));
  const c = document.createElement("canvas");
  c.width = cell * 8; c.height = H;
  const g = c.getContext("2d");
  ims.forEach((im, k) => g.drawImage(im, k * cell, 0));
  const tex = new T.CanvasTexture(c);
  tex.magFilter = tex.minFilter = T.NearestFilter;
  tex.generateMipmaps = false;
  tex.flipY = false;
  return () => {
    const u = hullMat.uniforms;
    u.atlas.value?.dispose();
    u.atlas.value = tex;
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

async function loadHull(v) {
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
function dollMap(v, box) {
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
function surface(x, y, box) {
  const hits = (dir, z) => {
    ray.set(new T.Vector3(x, y, z), new T.Vector3(0, 0, dir));
    return ray.intersectObject(hull)[0]?.point.z;
  };
  return { top: hits(-1, box.max.z + 10), bottom: hits(1, box.min.z - 10) };
}

// Where an item of the given size sits inside a slot, in doll cells.
function itemRect(slot, item) {
  const [x, y, w, h] = slot.rect, [iw, ih] = item ? item.size : [w, h];
  const off = (a, room) => (a === 0 ? 0 : a === 1 ? (room) / 2 : room);
  return [x + off(slot.align[0], w - iw), y + off(slot.align[1], h - ih), iw, ih];
}

function placeModel(v, slot, item, map, box) {
  const [rx, ry, w, h] = itemRect(slot, item);
  const [lx, ly] = map.at(16 * (rx + w / 2), 16 * (ry + h / 2));
  const model = item ? itemModel(item, map.cell) : emptyModel(slot, map.cell);
  const s = surface(lx, ly, box), mid = (box.min.z + box.max.z) / 2;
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

// ---- Loadout state -------------------------------------------------------
const fits = (slot, item, v) =>
  item.type === slot.type &&
  (item.usable === "both" || item.usable === (v.kind === "ground" ? "ground" : "air")) &&
  (!slot.whole || (item.size[0] <= slot.rect[2] && item.size[1] <= slot.rect[3]));

function generalCells(v, list) {
  const free = new Map();
  v.slots.forEach((s, i) => { if (s.type === "general") free.set(s.rect[0] + "," + s.rect[1], i); });
  const used = new Set();
  for (const { slot, item } of list) {
    const [x, y] = v.slots[slot].rect, [w, h] = items[item].size;
    for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) used.add(x + i + "," + (y + j));
  }
  return { free, used };
}
function generalSpot(v, list, item, skip) {
  const { free, used } = generalCells(v, list.filter((g) => g !== skip));
  const [w, h] = items[item].size;
  for (const [key, slot] of free) {
    const [x, y] = key.split(",").map(Number);
    let ok = true;
    for (let i = 0; i < w && ok; i++) for (let j = 0; j < h && ok; j++) {
      const k = x + i + "," + (y + j);
      ok = free.has(k) && !used.has(k);
    }
    if (ok) return slot;
  }
  return -1;
}

function defaults(v) {
  return {
    fixed: v.slots.map((s) => (s.type === "general" ? undefined : s.item ?? null)),
    general: v.slots.flatMap((s, i) => (s.type === "general" && s.item != null ? [{ slot: i, item: s.item }] : [])),
  };
}
const saved = new Map();

// Rebuild every equipment model from the current loadout. Cheap: under a few
// hundred primitives, so swaps feel immediate.
function rebuildMounts() {
  if (mounts) stand.remove(mounts);
  mounts = new T.Group();
  const box = hull.geometry.boundingBox, map = dollMap(vehicle, box);
  vehicle.slots.forEach((slot, i) => {
    if (slot.type === "general") return;
    const id = loadout.fixed[i];
    mounts.add(placeModel(vehicle, slot, id == null ? null : items[id], map, box));
  });
  for (const g of loadout.general) mounts.add(placeModel(vehicle, vehicle.slots[g.slot], items[g.item], map, box));
  mounts.visible = !bare;
  stand.add(mounts);
  exportLoadout();
  drawDoll();
  render();
}

// Shared with the city battle (ship weapons thread): fitted weapon ids per
// slot and muzzle points in vehicle axes (+X starboard, +Y nose, +Z up).
function exportLoadout() {
  const weapons = [], hardpoints = [];
  vehicle.slots.forEach((s, i) => {
    if (s.type !== "weapon") return;
    const id = loadout.fixed[i];
    weapons.push(id == null ? null : canon(items[id].name));
  });
  mounts.updateMatrixWorld(true);
  for (const m of mounts.children) {
    if (m.userData.slot.type !== "weapon") continue;
    const pts = [];
    m.traverse((n) => { if (n.name.startsWith("muzzle-")) { const p = new T.Vector3(); n.getWorldPosition(p); stand.worldToLocal(p); pts.push(p.toArray().map((k) => +k.toFixed(2))); } });
    hardpoints.push(pts);
  }
  window.loadouts = { ...(window.loadouts || {}), [vehicle.key]: weapons };
  window.hardpoints = { ...(window.hardpoints || {}), [vehicle.key]: hardpoints };
}

// ---- Panel ---------------------------------------------------------------
const icon = (item) => (item?.icon ? `<img src="${data(item.icon)}" alt="">` : "");
function option(item, selected) {
  return `<option value="${item.id}"${selected ? " selected" : ""}>${item.name} (${item.size.join("×")})</option>`;
}
function slotList() {
  const v = vehicle, editable = v.equippable;
  $("#mode").innerHTML = editable
    ? "Equip Craft layout from the CD. Pick an item or <b>Empty</b>; the model updates immediately."
    : "<b>Fixed configuration.</b> X-COM cannot refit this vehicle, so the CD loadout is shown as it flies.";
  const rows = [];
  v.slots.forEach((s, i) => {
    if (s.type === "general") return;
    const id = loadout.fixed[i];
    const choices = items.filter((it) => it.type !== "empty" && fits(s, it, v));
    rows.push(`<li class="${s.type}"><span>${s.type} ${s.rect[2]}×${s.rect[3]}</span>${icon(items[id])}
      <select data-slot="${i}" ${editable ? "" : "disabled"}>
        <option value="">Empty</option>${choices.map((it) => option(it, it.id === id)).join("")}</select></li>`);
  });
  const gens = items.filter((it) => it.type === "general" && (it.usable === "both" || it.usable === (v.kind === "ground" ? "ground" : "air")));
  const hasGeneral = v.slots.some((s) => s.type === "general");
  loadout.general.forEach((g, k) => {
    rows.push(`<li class="general"><span>module</span>${icon(items[g.item])}
      <select data-general="${k}" ${editable ? "" : "disabled"}><option value="">Remove</option>
      ${gens.map((it) => option(it, it.id === g.item)).join("")}</select></li>`);
  });
  if (hasGeneral && editable) {
    const room = gens.filter((it) => generalSpot(v, loadout.general, it.id) >= 0);
    rows.push(`<li class="general add"><span>add</span><select data-add ${room.length ? "" : "disabled"}>
      <option value="">${room.length ? "Add a module…" : "Module bay full"}</option>${room.map((it) => option(it)).join("")}</select></li>`);
  }
  $("#slots").innerHTML = rows.join("");
}
$("#slots").addEventListener("change", (e) => {
  const el = e.target, value = el.value === "" ? null : +el.value;
  if (el.dataset.slot) loadout.fixed[+el.dataset.slot] = value;
  else if (el.dataset.general) {
    const g = loadout.general[+el.dataset.general];
    if (value == null) loadout.general.splice(+el.dataset.general, 1);
    else {
      const spot = generalSpot(vehicle, loadout.general, value, g);
      if (spot < 0) { $("#status").textContent = `${items[value].name} does not fit there.`; slotList(); return; }
      Object.assign(g, { item: value, slot: spot });
    }
  } else if ("add" in el.dataset && value != null) {
    loadout.general.push({ slot: generalSpot(vehicle, loadout.general, value), item: value });
  }
  slotList();
  rebuildMounts();
});

const doll = document.createElement("canvas");
doll.width = doll.height = 288;
$("#doll").append(doll);
const images = new Map();
const image = (f) => {
  if (!images.has(f)) {
    const img = new Image();
    img.src = data(f);
    img.onload = () => drawDoll();
    images.set(f, img);
  }
  return images.get(f);
};
function drawDoll() {
  const g = doll.getContext("2d"), v = vehicle;
  if (!v || !loadout) return;
  g.imageSmoothingEnabled = false;
  g.fillStyle = "#0a2a48";
  g.fillRect(0, 0, 288, 288);
  if (v.equip) { const im = image(v.equip); if (im.complete) g.drawImage(im, 0, 0); }
  const colour = { weapon: "#ff5040", engine: "#ffe040", general: "#ff50ff" };
  for (const s of v.slots) {
    const [x, y, w, h] = s.rect;
    g.strokeStyle = colour[s.type];
    g.strokeRect(16 + 16 * x + 0.5, 16 + 16 * y + 0.5, 16 * w - 1, 16 * h - 1);
  }
  const draw = (slot, id) => {
    const it = items[id];
    if (!it?.icon) return;
    const im = image(it.icon), [x, y] = itemRect(slot, it);
    if (im.complete) g.drawImage(im, 16 + 16 * x, 16 + 16 * y);
  };
  v.slots.forEach((s, i) => { if (s.type !== "general" && loadout.fixed[i] != null) draw(s, loadout.fixed[i]); });
  for (const gl of loadout.general) draw(v.slots[gl.slot], gl.item);
}

// ---- References ----------------------------------------------------------
let tab = "compare";
for (const b of document.querySelectorAll("[data-ref]")) b.onclick = () => { tab = b.dataset.ref; references(); };
function references() {
  const v = vehicle;
  for (const b of document.querySelectorAll("[data-ref]")) {
    b.setAttribute("aria-selected", b.dataset.ref === tab);
    b.disabled = b.dataset.ref === "equip" && !v.equip;
  }
  if (tab === "equip" && !v.equip) tab = "compare";
  const ref = $("#reference");
  if (tab === "plate") ref.innerHTML = `<img class="plate" src="${data(v.plate)}" alt="UFOpaedia plate">`;
  else if (tab === "equip") ref.innerHTML = `<img class="plate" src="${data(v.equip)}" alt="Equip Craft blueprint">`;
  else {
    const k = Math.max(0, facing);
    const file = v.sprites[v.kind === "ufo" ? 0 : k];
    ref.innerHTML = `<div class="pair"><figure><canvas id="sprite"></canvas><figcaption>Original sprite</figcaption></figure>
      <figure><canvas id="match"></canvas><figcaption>3D, same projection</figcaption></figure></div>`;
    const im = image(file);
    const show = () => { if (document.getElementById("sprite")) matchFrame(k, im); };
    if (im.complete) show(); else im.addEventListener("load", show, { once: true });
  }
  const h = v.hull;
  $("#evidence").innerHTML = `<b>From the references:</b> silhouette in all ${v.kind === "ufo" ? "spinning" : "8"} sprite facings
    (fit ${(h.fit * 100).toFixed(0)}%), colours on ${(h.observed * 100).toFixed(0)}% of the surface${h.plan ? ", plan view from the Equip Craft blueprint" : ""},
    slot layout and default items from the CD. <b>Inferred:</b> ${h.plan ? "" : "mount positions on the hull, "}the underside and other surfaces no sprite shows
    (press Inferred to highlight them), item shapes beyond their Equip Craft icons${v.kind === "ufo" ? ", and rotational symmetry for the saucer" : ""}.`;
}

// ---- Cameras -------------------------------------------------------------
function classicMatrix(zs, scale, w, h, centre) {
  // City sprite projection: u = x - y, v = (x + y)/2 - z*zs with city y = -three y.
  const m = new T.Matrix4().set(
    1, 1, 0, 0,
    -0.5, 0.5, zs, 0,
    -0.001, 0.001, -0.001 / zs, 0,
    0, 0, 0, 1);
  const c = centre.clone().applyMatrix4(m);
  const fit = new T.Matrix4().set(2 * scale / w, 0, 0, -2 * scale * c.x / w, 0, 2 * scale / h, 0, -2 * scale * c.y / h, 0, 0, 1, 0, 0, 0, 0, 1);
  return fit.multiply(m);
}
// Object-space direction toward the classic camera for sprite facing k,
// matching carve.py's projection.
function turn(k) {
  stand.rotation.set(0, 0, 0);
  if (vehicle.hull.axis === "y") stand.rotation.y = (-k * Math.PI) / 4;
  else stand.rotation.z = (-k * Math.PI) / 4;
  stand.updateMatrixWorld(true);
}
function setView(k) {
  const a = (k * Math.PI) / 4, zs = vehicle.hull.zScale;
  if (vehicle.hull.axis === "y") {
    hullMat.uniforms.view.value.set(Math.cos(a) + Math.sin(a) / zs, -1, -Math.sin(a) + Math.cos(a) / zs).normalize();
    return;
  }
  const nose = [Math.sin(a), -Math.cos(a)], side = [Math.cos(a), Math.sin(a)];
  hullMat.uniforms.view.value.set(side[0] + side[1], nose[0] + nose[1], 1 / zs).normalize();
}
function size() {
  const r = canvas.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  return r;
}
function render() {
  if (!hull) return;
  const { width, height } = size();
  const box = new T.Box3().setFromObject(stand), centre = box.getCenter(new T.Vector3());
  const radius = box.getSize(new T.Vector3()).length() / 2 || 1;
  if (facing >= 0) {
    turn(facing);
    const b = new T.Box3().setFromObject(stand), c = b.getCenter(new T.Vector3());
    const px = Math.min(width, height) / (radius * 2.6) * zoom;
    setView(facing);
    classicCam.projectionMatrix.copy(classicMatrix(vehicle.hull.zScale, px, width, height, c));
    classicCam.projectionMatrixInverse.copy(classicCam.projectionMatrix).invert();
    renderer.render(scene, classicCam);
  } else {
    turn(0);
    const a = width / height, r = radius * 1.25 / zoom;
    Object.assign(orbitCam, { left: -r * a, right: r * a, top: r, bottom: -r });
    orbitCam.updateProjectionMatrix();
    orbitCam.position.set(centre.x + Math.cos(pitch) * Math.sin(yaw) * 500, centre.y - Math.cos(pitch) * Math.cos(yaw) * 500, centre.z + Math.sin(pitch) * 500);
    orbitCam.lookAt(centre);
    hullMat.uniforms.view.value.copy(orbitCam.position).sub(centre).normalize();
    renderer.render(scene, orbitCam);
  }
}
// The comparison frame is a separate render at the sprite's own pixel scale.
// Both frames use the sprite's own pixel grid. The hull origin lands on the
// pixel the carve anchored it to, so any offset is a real modelling error.
function matchFrame(k, sprite) {
  if (!hull) return;
  const W = sprite.naturalWidth + 16, H = sprite.naturalHeight + 16, zoomPx = Math.floor(Math.min(156 / W, 136 / H)) || 1;
  const keep = facing;
  turn(k);
  const [ax, ay] = vehicle.hull.anchors?.[k] ?? [W / 2 - 8, H / 2 - 8];
  const m = classicMatrix(vehicle.hull.zScale, 1, W, H, new T.Vector3());
  // carve.py rounds to the nearest pixel, so sprite pixel c spans [c - .5, c + .5);
  // a WebGL pixel spans [c, c + 1). The extra half pixel lines the two grids up.
  m.premultiply(new T.Matrix4().makeTranslation(2 * (ax + 8.5 - W / 2) / W, -2 * (ay + 8.5 - H / 2) / H, 0));
  const rt = new T.WebGLRenderTarget(W, H);
  classicCam.projectionMatrix.copy(m);
  classicCam.projectionMatrixInverse.copy(m).invert();
  hullMat.uniforms.lit.value = 0;
  setView(k);
  renderer.setRenderTarget(rt);
  renderer.setClearColor(0x000000, 0);
  renderer.clear();
  renderer.render(scene, classicCam);
  hullMat.uniforms.lit.value = 1;
  const px = new Uint8Array(W * H * 4);
  renderer.readRenderTargetPixels(rt, 0, 0, W, H, px);
  renderer.setRenderTarget(null);
  rt.dispose();
  const img = new ImageData(W, H);
  for (let y = 0; y < H; y++) img.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  const canvases = {};
  for (const [id, draw] of [["match", (g) => g.putImageData(img, 0, 0)], ["sprite", (g) => g.drawImage(sprite, 8, 8)]]) {
    const el = (canvases[id] = document.getElementById(id));
    el.width = W; el.height = H;
    el.style.width = W * zoomPx + "px"; el.style.height = H * zoomPx + "px";
    draw(el.getContext("2d", { willReadFrequently: true }));
  }
  // Outline agreement between the sprite and the 3D frame, equipment included.
  const a = canvases.sprite.getContext("2d").getImageData(0, 0, W, H).data, b = img.data;
  let both = 0, either = 0, err = 0;
  for (let i = 3; i < a.length; i += 4) {
    const p = a[i] > 0, q = b[i] > 40;
    both += p && q; either += p || q;
    if (p && q) err += Math.abs(a[i - 3] - b[i - 3]) + Math.abs(a[i - 2] - b[i - 2]) + Math.abs(a[i - 1] - b[i - 1]);
  }
  const iou = either ? both / either : 0;
  // Mean absolute colour error (0-255 per channel) where both frames are painted.
  const colourError = both ? err / both / 3 : 0;
  window.outlineMatch = { key: vehicle.key, facing: k, iou: +iou.toFixed(3), colourError: +colourError.toFixed(1) };
  $("#match").title = `Outline match ${(iou * 100).toFixed(0)}%`;
  const cap = $("#match").nextElementSibling;
  if (cap) cap.textContent = `3D, same projection · outline ${(iou * 100).toFixed(0)}% · colour error ${colourError.toFixed(0)}`;
  facing = keep;
  render();
}

function facings() {
  const v = vehicle;
  $("#facings").innerHTML = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"].map((d, k) =>
    `<button data-k="${k}" aria-pressed="${facing === k}" title="Classic city angle, facing ${d}"><img src="${data(v.sprites[v.kind === "ufo" ? 0 : k])}" alt="${d}"></button>`).join("")
    + `<button data-k="-1" aria-pressed="${facing < 0}" title="Free orbit">Orbit</button>`;
}
$("#facings").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  facing = +b.dataset.k;
  facings();
  references();
  render();
});

let drag;
canvas.addEventListener("pointerdown", (e) => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener("pointermove", (e) => {
  if (!drag) return;
  if (facing >= 0) { facing = -1; facings(); }
  yaw -= (e.clientX - drag[0]) * 0.01;
  pitch = Math.max(-1.4, Math.min(1.45, pitch + (e.clientY - drag[1]) * 0.01));
  drag = [e.clientX, e.clientY];
  render();
});
canvas.addEventListener("pointerup", () => (drag = null));
canvas.addEventListener("wheel", (e) => { e.preventDefault(); zoom = Math.max(0.4, Math.min(8, zoom * Math.exp(-e.deltaY * 0.0015))); render(); }, { passive: false });
addEventListener("resize", render);
$("#reset").onclick = () => { yaw = -0.75; pitch = 0.55; zoom = 1; facing = -1; facings(); render(); };
$("#inferred").onclick = () => { showInferred = !showInferred; paintHull(); };
$("#clay").onclick = () => { clay = !clay; paintHull(); };
addEventListener("keydown", (e) => {
  if (e.target.closest("select")) return;
  if (e.key === "i") $("#inferred").click();
  if (e.key === "c") $("#clay").click();
  if (e.key === "r") $("#reset").click();
});
function paintHull() {
  $("#inferred").setAttribute("aria-pressed", showInferred);
  $("#clay").setAttribute("aria-pressed", clay);
  const h = hulls.get(vehicle.key);
  hull.geometry.setAttribute("color", new T.BufferAttribute(showInferred ? h.marked : h.paint, 3));
  // ?paint=vertex keeps the older per-vertex colours for before/after checks.
  hullMat.uniforms.mode.value = showInferred || new URLSearchParams(location.search).get("paint") === "vertex" ? 1 : clay ? 2 : 0;
  render();
}

// ---- Roster --------------------------------------------------------------
$("#roster").innerHTML = GROUPS.map(([kind, title]) => `<h2>${title}</h2><ul>${catalog.vehicles.filter((v) => v.kind === kind).map((v) =>
  `<li><a href="#${v.key}" data-key="${v.key}"><img src="${data(v.sprites[v.kind === "ufo" ? 0 : 1])}" alt="">${v.name}${v.equippable ? ' <i title="Equip Craft">⚙</i>' : ""}</a></li>`).join("")}</ul>`).join("");

let selecting = 0;
async function select(key) {
  const v = catalog.vehicles.find((x) => x.key === key) || catalog.vehicles.find((x) => x.key === "hawk-air-warrior");
  // Load first and commit nothing until both downloads finish. A later
  // click supersedes this one, so a slow response can't bring it back.
  const ticket = ++selecting;
  const [h, commitAtlas] = await Promise.all([loadHull(v), spriteAtlas(v)]);
  if (ticket !== selecting) return;
  if (vehicle) saved.set(vehicle.key, loadout);
  vehicle = v;
  loadout = saved.get(v.key) || defaults(v);
  for (const a of document.querySelectorAll("#roster a")) a.setAttribute("aria-current", a.dataset.key === v.key);
  $("#name").textContent = v.name;
  $("#badge").textContent = v.equippable ? "Equip Craft" : "Fixed loadout";
  $("#badge").className = v.equippable ? "equip" : "fixed";
  commitAtlas();
  if (hull) stand.remove(hull);
  hull = new T.Mesh(h.geometry, hullMat);
  stand.add(hull);
  turn(0);
  paintHull();
  slotList();
  facings();
  rebuildMounts();
  references();
  $("#status").textContent = `${v.footprint.join("×")} city tiles · ${v.passengers} seats · hull ${h.geometry.index.count / 3} triangles`;
  document.title = `${v.name} | X-COM: Apocalypse vehicles`;
}
addEventListener("hashchange", () => select(location.hash.slice(1)));
await select(location.hash.slice(1));
window.vehicleViewer = { select, catalog, get loadout() { return loadout; }, set: (slot, id) => { loadout.fixed[slot] = id; slotList(); rebuildMounts(); },
  // Scripted camera for turntable recordings.
  view: (y, p = pitch, z = zoom) => { yaw = y; pitch = p; zoom = z; facing = -1; facings(); render(); },
  // Hide all equipment, empty pads included, to judge the body alone.
  bare: (on) => { bare = on; mounts.visible = !on; render(); } };

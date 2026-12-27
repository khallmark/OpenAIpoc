// node validate.mjs [id ...]
// Checks every GLB in glb/ against spec.json. No dependencies: the same rules
// must hold for three.js now and for a small C++ loader later.
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
export const SPEC = JSON.parse(readFileSync(join(HERE, "spec.json")));
const STATUS = ["blockout", "pilot", "finished"];
const FITS = ["weapon", "engine", "general"];
const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const WIDTH = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

export function parse(buffer) {
  const b = Buffer.from(buffer);
  if (b.length < 20 || b.readUInt32LE(0) !== 0x46546c67) throw Error("not a GLB");
  if (b.readUInt32LE(4) !== 2) throw Error("not glTF 2");
  if (b.readUInt32LE(8) !== b.length) throw Error("GLB length does not match the file");
  const size = b.readUInt32LE(12);
  if (b.readUInt32LE(16) !== 0x4e4f534a) throw Error("first chunk is not JSON");
  const json = JSON.parse(b.subarray(20, 20 + size).toString());
  const at = 20 + size;
  if (b.readUInt32LE(at + 4) !== 0x004e4942) throw Error("second chunk is not BIN");
  return { json, bin: b.subarray(at + 8, at + 8 + b.readUInt32LE(at)) };
}

export function pack({ json, bin }) {
  const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4, fill)]);
  const j = pad(Buffer.from(JSON.stringify(json)), 32), d = pad(bin, 0);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  [0x46546c67, 2, 28 + j.length + d.length, j.length, 0x4e4f534a].forEach((v, i) => head.writeUInt32LE(v, i * 4));
  mid.writeUInt32LE(d.length, 0);
  mid.writeUInt32LE(0x004e4942, 4);
  return Buffer.concat([head, j, mid, d]);
}

export function read({ json, bin }, index) {
  const a = json.accessors[index], view = json.bufferViews[a.bufferView];
  if (a.sparse || !view) throw Error(`accessor ${index} is sparse or empty`);
  const Type = TYPES[a.componentType], n = WIDTH[a.type], step = view.byteStride ?? n * Type.BYTES_PER_ELEMENT;
  const start = (view.byteOffset ?? 0) + (a.byteOffset ?? 0);
  if (start + step * (a.count - 1) + n * Type.BYTES_PER_ELEMENT > Math.min(bin.length, (view.byteOffset ?? 0) + view.byteLength)) throw Error(`accessor ${index} runs past its buffer`);
  const out = new Float64Array(a.count * n), scale = a.normalized ? { 5121: 255, 5123: 65535, 5120: 127, 5122: 32767 }[a.componentType] : 1;
  const size = Type.BYTES_PER_ELEMENT, data = new DataView(bin.buffer, bin.byteOffset, bin.length);
  const get = { 5120: "getInt8", 5121: "getUint8", 5122: "getInt16", 5123: "getUint16", 5125: "getUint32", 5126: "getFloat32" }[a.componentType];
  for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) out[i * n + k] = data[get](start + i * step + k * size, true) / scale;
  return { data: out, n, count: a.count };
}

// Column-major 4 x 4, as glTF stores them.
const IDENTITY = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const multiply = (a, b) => IDENTITY.map((_, i) => [0, 1, 2, 3].reduce((s, k) => s + a[k * 4 + (i % 4)] * b[(i >> 2) * 4 + k], 0));
const local = (n) => {
  if (n.matrix) return n.matrix;
  const [x, y, z, w] = n.rotation ?? [0, 0, 0, 1], s = n.scale ?? [1, 1, 1], t = n.translation ?? [0, 0, 0];
  return [(1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y + z * w) * s[0], 2 * (x * z - y * w) * s[0], 0,
    2 * (x * y - z * w) * s[1], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z + x * w) * s[1], 0,
    2 * (x * z + y * w) * s[2], 2 * (y * z - x * w) * s[2], (1 - 2 * (x * x + y * y)) * s[2], 0, ...t, 1];
};
const apply = (m, [x, y, z]) => [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
const minus = (a, b) => a.map((v, i) => v - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);

function jpeg(b) {
  if (b.readUInt16BE(0) !== 0xffd8) return null;
  for (let i = 2; i + 9 < b.length;) {
    const m = b[i + 1];
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + b.readUInt16BE(i + 2);
  }
  return null;
}

/** World matrices, named nodes and rest pose. */
export function scene(json) {
  const world = [], names = new Map(), parent = new Map();
  const walk = (i, m, p) => {
    world[i] = multiply(m, local(json.nodes[i]));
    names.set(json.nodes[i].name, i);
    parent.set(i, p);
    for (const c of json.nodes[i].children ?? []) walk(c, world[i], i);
  };
  for (const r of json.scenes[json.scene ?? 0].nodes) walk(r, IDENTITY, null);
  return { world, names, parent };
}

/** What the full model is, whatever its levels: its sources and its buffer. levels.py has the same. */
export function identity(buffer) {
  const { json, bin } = parse(buffer), { digest, levels } = json.scenes[0].extras.openapoc;
  return createHash("sha256").update(digest).update(bin.subarray(0, levels?.bytes ?? json.buffers[0].byteLength)).digest("hex");
}

export function digest(sources, root = HERE) {
  const names = [SPEC.format, ...Object.keys(SPEC.slots).sort(), ...Object.keys(SPEC.rigs).sort().flatMap((r) => SPEC.rigs[r])];
  const h = createHash("sha256").update(names.join("\n"));
  for (const f of [...new Set(sources)].sort()) {
    // A path is from this folder, as for the bodies in humans/; a bare name is in source/.
    const file = readFileSync(join(root, f.includes("/") ? "" : "source", f));
    h.update(f + "\0").update(f.endsWith(".glb") ? identity(file) : file.toString().replaceAll("\r\n", "\n")).update("\0");
  }
  return h.digest("hex");
}

const rest = (want, json, { world, names, parent }) =>
  Object.fromEntries(want.filter((b) => names.has(b)).map((b) => [b, [...world[names.get(b)], b === want[0] ? null : json.nodes[parent.get(names.get(b))]?.name]]));

/** The materials whose pictures a suit in glb/ lends to its copies for one body. */
const lent = (suit) => new Set(parse(readFileSync(join(HERE, "glb", `${suit}.glb`))).json.materials.map((m) => m.name.slice(suit.length + 1)));

/** Returns { errors, info }. */
export function check(buffer, id, { stale = true } = {}) {
  const errors = [], bad = (ok, text) => { if (!ok) errors.push(text); return ok; };
  let file;
  try { file = parse(buffer); } catch (e) { return { errors: [e.message], info: null }; }
  const { json, bin } = file;
  const info = json.scenes?.[json.scene ?? 0]?.extras?.openapoc;
  if (!bad(info, "no scene extras.openapoc")) return { errors, info: null };
  try {
    inspect();
  } catch (e) {
    errors.push(`unreadable: ${e.message}`);
  }
  return { errors, info };

  function isCloth(bone) {
    return new RegExp(SPEC.cloth[info.rig]?.bones ?? "^$").test(bone);
  }

  function inspect() {
    const budget = SPEC.budgets[info.kind];
    bad(info.format === SPEC.format, `format ${info.format}, expected ${SPEC.format}`);
    bad(info.id === id, `id ${info.id} does not match the file name ${id}`);
    bad(STATUS.includes(info.status), `unknown status ${info.status}`);
    bad(SPEC.spaces[info.space], `unknown space ${info.space}`);
    if (stale) bad(info.digest === digest(info.sources), "stale: rebuild from the current source");
    if (info.kind === "clips") return motion();
    const every = json.nodes;
    if (!bad([...scene(json).names.values()].every((i) => i < (info.levels?.own.nodes ?? Infinity)), "a level is part of the scene and would be drawn twice")) return;
    json.nodes = every.slice(0, info.levels?.own.nodes); // All but levels() looks at the full model.
    if (!bad(budget, `unknown kind ${info.kind}`)) return;
    bad(info.kind !== "agent" || SPEC.rigs[info.rig], "an agent must use a shared rig from spec.json");
    bad(id.endsWith(".damaged") === Boolean(info.variantOf) && (!info.variantOf || id === `${info.variantOf}.damaged`), "a damaged variant is named <base>.damaged and sets variantOf");
    bad(info.kind !== "pod" || FITS.includes(info.fits), `unknown mount kind ${info.fits}`);
    for (const f of Object.values(info.slots ?? {})) bad(FITS.includes(f), `unknown mount kind ${f}`);
    bad(info.covers?.length || (info.body && info.wears), "covers no game data entry");
    for (const s of info.hidden ?? []) bad(info.slots?.[s], `hidden mount ${s} is not in slots`);
    bad(json.buffers.length === 1 && !json.buffers[0].uri, "must have exactly one embedded buffer");
    for (const e of [...(json.extensionsUsed ?? []), ...(json.extensionsRequired ?? [])]) bad(SPEC.extensions.includes(e), `extension ${e} is not allowed`);

    // Materials and textures.
    const sizes = (json.images ?? []).map((im) => {
      bad(im.mimeType === "image/jpeg" && im.bufferView !== undefined, `image ${im.name} must be an embedded JPEG`);
      const v = json.bufferViews[im.bufferView];
      return jpeg(bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength));
    });
    sizes.forEach((s, i) => bad(s && s[0] === s[1] && s[0] <= budget.texture && Number.isInteger(Math.log2(s[0])), `image ${i} is ${s?.join(" x ")}, limit ${budget.texture} square`));
    const materials = json.materials ?? [], slots = materials.map((m) => m.name.split(".").at(-1));
    materials.forEach((m, i) => {
      const slot = slots[i], p = m.pbrMetallicRoughness ?? {}, say = `material ${m.name}: `;
      bad(SPEC.slots[slot], `${say}unknown slot ${slot}`);
      bad(m.name.startsWith(`${info.variantOf ?? id}.`), `${say}must be named <model>.<slot>`);
      bad(slot !== "clay" || info.status === "blockout", `${say}clay is for blockouts only`);
      bad(!m.doubleSided, `${say}must be single sided`);
      bad((m.alphaMode ?? "OPAQUE") === (slot === "glass" ? "BLEND" : "OPAQUE"), `${say}only glass blends`);
      if (slot === "glow") return bad(m.emissiveFactor?.some((v) => v > 0) && !p.baseColorTexture, `${say}glow must emit and have no texture`);
      const stem = m.name.slice(id.length + 1);
      if (info.wears && stem !== "cloth.suit") return bad(!p.baseColorTexture && lent(info.wears).has(stem), `${say}must borrow the pictures of ${info.wears}`);
      bad(p.baseColorTexture && p.metallicRoughnessTexture && m.normalTexture && m.occlusionTexture, `${say}needs colour, roughness, metal, normal and occlusion maps`);
      bad(m.occlusionTexture?.index === p.metallicRoughnessTexture?.index, `${say}occlusion must share the roughness texture`);
    });

    // Geometry.
    const want = SPEC.rigs[info.rig];
    const { world, names, parent } = scene(json);
    bad(names.size === json.nodes.length, "node names must be unique");
    for (const n of json.nodes) bad(n.name && !/[\s.[\]:/]/.test(n.name), `node name ${n.name} would be changed by three.js`);
    let drawn = 0;
    let volume = 0, against = 0, faces = 0, low = Infinity;
    const edges = new Map(); // welded by position, so split corners still meet
    const solid = []; // signed volume of each triangle
    const meshes = new Map();
    json.nodes.forEach((node, index) => {
      if (node.mesh === undefined) return;
      const m = world[index], first = !meshes.has(node.mesh);
      meshes.set(node.mesh, true);
      const det = dot(m.slice(0, 3), cross(m.slice(4, 7), m.slice(8, 11)));
      bad(Math.abs(det - 1) < 1e-3, `node ${node.name} is scaled or mirrored`);
      for (const p of json.meshes[node.mesh].primitives) {
        const say = `mesh ${json.meshes[node.mesh].name}: `;
        bad(materials[p.material], `${say}no material`);
        bad((p.mode ?? 4) === 4 && p.indices !== undefined, `${say}must be indexed triangles`);
        const at = read(file, p.attributes.POSITION), index_ = read(file, p.indices).data;
        drawn += index_.length / 3;
        const point = Array.from({ length: at.count }, (_, i) => apply(m, at.data.subarray(i * 3, i * 3 + 3)));
        for (const q of point) low = Math.min(low, q[1]);
        const normal = p.attributes.NORMAL !== undefined && read(file, p.attributes.NORMAL).data;
        bad(normal, `${say}no normals`);
        if (first) {
          bad(at.data.every(Number.isFinite), `${say}position is not finite`);
          bad(index_.every((i) => i < at.count), `${say}index out of range`);
          bad(slots[p.material] === "glow" || p.attributes.TEXCOORD_0 !== undefined, `${say}no texture coordinates`);
          if (p.attributes.TEXCOORD_0 !== undefined) bad(read(file, p.attributes.TEXCOORD_0).data.every((v) => v >= -1e-4 && v <= 1.0001), `${say}texture coordinates leave the atlas`);
          if (node.skin !== undefined) {
            const w = read(file, p.attributes.WEIGHTS_0), j = read(file, p.attributes.JOINTS_0).data, joints = json.skins[node.skin].joints.length;
            let ok = true;
            for (let i = 0; i < w.count; i++) ok &&= Math.abs(w.data[i * 4] + w.data[i * 4 + 1] + w.data[i * 4 + 2] + w.data[i * 4 + 3] - 1) < 0.01;
            bad(ok, `${say}skin weights do not add up to 1`);
            bad(j.every((v) => v < joints) && p.attributes.JOINTS_1 === undefined, `${say}at most four influences from the skeleton`);
          }
        }
        const key = first && point.map((q) => q.map((v) => Math.round(v * 1e4)).join());
        for (let i = 0; i + 2 < index_.length; i += 3) {
          const [a, b, c] = [0, 1, 2].map((k) => point[index_[i + k]]);
          if (!a || !b || !c) continue;
          if (first) for (let k = 0; k < 3; k++) {
            const u = `${index}|${key[index_[i + k]]}`, v = `${index}|${key[index_[i + ((k + 1) % 3)]]}`;
            if (u === v) continue;
            const e = u < v ? `${u}#${v}` : `${v}#${u}`, n = edges.get(e) ?? [0, 0, []];
            n[u < v ? 0 : 1]++;
            n[2].push([solid.length, u < v ? 1 : -1]);
            edges.set(e, n);
          }
          const face = cross(minus(b, a), minus(c, a));
          volume += dot(a, face) / 6;
          if (first) solid.push(dot(a, face) / 6);
          if (!normal || Math.hypot(...face) < 1e-9) continue;
          faces++;
          const mean = [0, 1, 2].map((k) => normal[index_[i] * 3 + k] + normal[index_[i + 1] * 3 + k] + normal[index_[i + 2] * 3 + k]);
          const turned = minus(apply(m, mean), apply(m, [0, 0, 0]));
          if (dot(face, turned) < 0) against++;
        }
      }
    });
    bad(drawn > 0, "no geometry");
    bad(drawn <= budget.triangles, `${drawn} triangles, limit ${budget.triangles}`);
    const torn = [...edges].filter(([, [f, b]]) => f + b === 2 && f !== b);
    bad(torn.length === 0, `${torn.length} edges join faces that point opposite ways, near ${torn[0]?.[0].split("#")[0].split("|")[1].split(",").map((v) => (v / 1e4).toFixed(2)).join(" ")}`);
    // Every closed part must enclose space. Triangles belong together when just
    // the two of them share an edge, so parts that only touch stay apart. An
    // open sheet has no inside and can only be judged by eye. A deliberate
    // cavity inside a closed part is not allowed.
    const group = Int32Array.from(solid, (_, i) => i);
    const root = (i) => { while (group[i] !== i) i = group[i] = group[group[i]]; return i; };
    for (const [, , t] of edges.values()) if (t.length === 2) group[root(t[0][0])] = root(t[1][0]);
    const open = new Set(), sums = new Map();
    for (const [, , t] of edges.values()) {
      // A part is closed only if its own triangles pair up along every edge.
      const balance = new Map();
      for (const [i, way] of t) balance.set(root(i), (balance.get(root(i)) ?? 0) + way);
      for (const [k, v] of balance) if (v) open.add(k);
    }
    solid.forEach((v, i) => sums.set(root(i), (sums.get(root(i)) ?? 0) + v));
    const inverted = [...sums].filter(([k, v]) => !open.has(k) && v < -1e-6).length;
    bad(inverted === 0, `${inverted} closed parts are inside out`);
    bad(volume > 0, "inside out: faces point inwards");
    bad(against / Math.max(1, faces) < 0.005, `${against} of ${faces} faces disagree with their normals`);

    // Sockets, slots and axes.
    const at = (name) => (names.has(name) ? world[names.get(name)].slice(12, 15) : null);
    // A weapon that one hand holds in the game may leave out the point for the other.
    const sockets = [...SPEC.sockets[info.kind].filter((s) => s !== "support" || info.hands !== 1), ...Object.keys(info.slots ?? {})];
    for (const s of sockets) {
      if (!bad(names.has(s), `no socket ${s}`)) continue;
      const m = world[names.get(s)];
      bad(json.nodes[names.get(s)].mesh === undefined, `socket ${s} has a mesh`);
      bad([0, 4, 8].every((c) => Math.abs(Math.hypot(...m.slice(c, c + 3)) - 1) < 1e-3) && dot(m.slice(0, 3), cross(m.slice(4, 7), m.slice(8, 11))) > 0, `socket ${s} is scaled or mirrored`);
    }
    for (const n of Object.keys(info.slots ?? {})) bad(/^slot_\d\d$/.test(n), `slot ${n} must be named slot_00`);
    if (info.kind === "weapon" && at("grip") && at("muzzle")) bad(at("muzzle")[2] - at("grip")[2] > 1, "muzzle must lie ahead of the grip, along +Z");
    if (info.space === "ground" && ["agent", "alien"].includes(info.kind)) bad(low > -0.5 && low < 0.5, `lowest point is ${low.toFixed(2)}; feet belong at 0`);

    // Rig, parts and clips.
    const clips = (json.animations ?? []).map((a) => a.name);
    bad(!info.rig || info.rig === "own" || want, `unknown rig ${info.rig}`);
    if (want) {
      const joints = json.skins?.[0]?.joints.map((j) => json.nodes[j].name) ?? [];
      bad(json.skins?.length === 1, "parts must share one skeleton");
      for (const b of want) bad(joints.includes(b), `no bone ${b}`);
      const cloth = joints.filter(isCloth);
      for (const b of joints) bad(want.includes(b) || isCloth(b), `unexpected bone ${b}`);
      bad(cloth.length <= SPEC.cloth[info.rig].limit, `${cloth.length} cloth bones, limit ${SPEC.cloth[info.rig].limit}`);
      for (const b of cloth) {
        const up = json.nodes[parent.get(names.get(b))]?.name;
        bad(up === "hips" || isCloth(up), `cloth bone ${b} hangs from ${up}`);
      }
      for (const p of SPEC.parts) bad(json.nodes[names.get(p)]?.skin !== undefined || json.nodes[names.get(p)]?.children?.some((c) => json.nodes[c].skin !== undefined), `no skinned part ${p}`);
      // Only cloth may bring clips, and it may only turn its own bones. A body
      // unlike a human's names the shared bones that it turns in its own way.
      const replaced = info.turns ?? [];
      for (const b of replaced) bad(want.includes(b), `turns ${b}, which is not in the rig`);
      bad(!clips.length || cloth.length || replaced.length, `clips belong in ${SPEC.clipFiles[info.rig]}`);
      const seconds = {};
      for (const a of json.animations ?? []) {
        bad(SPEC.clips[info.rig].includes(a.name), `cloth moves in ${a.name}, which is not a shared clip`);
        seconds[a.name] = 0;
        for (const c of a.channels) {
          const bone = json.nodes[c.target.node].name, { input, output } = a.samplers[c.sampler], times = read(file, input).data, turns = read(file, output);
          bad((isCloth(bone) || replaced.includes(bone)) && c.target.path === "rotation", `clip ${a.name} may only turn cloth, not move ${bone}`);
          bad(turns.count === times.length && turns.data.every(Number.isFinite), `clip ${a.name} has a broken track for ${bone}`);
          seconds[a.name] = Math.max(seconds[a.name], times.at(-1));
        }
      }
      info.seconds = seconds;
      if (at("hand_l") && at("hand_r")) bad(at("hand_l")[0] > 0 && at("hand_r")[0] < 0, "the left hand belongs at +X");
    }
    info.triangles = drawn;
    info.steps = [drawn, ...(bad(info.levels, "no levels of detail; run tiers.py") ? levels(every) : [])];
    info.steps.forEach((n, k) => bad(!k || n < info.steps[k - 1], `level ${k} has ${n} triangles, the one before ${info.steps[k - 1]}`));
    info.clips = clips;
    info.rest = want && rest(want, json, scene(json));
    info.socketsAt = Object.fromEntries(sockets.filter((s) => names.has(s)).map((s) => [s, world[names.get(s)]]));
  }

  // The simpler levels that tiers.py put in; see levels.py. Returns their triangles.
  function levels(nodes) {
    const { errors: strays, only, own, bytes, bin: hash } = info.levels, { meshes, accessors } = json;
    bad(createHash("sha256").update(bin.subarray(0, bytes)).digest("hex") === hash, "stale levels of detail; run tiers.py");
    if (!strays.length) bad(SPEC.fullOnly[id], `only full detail, because ${only}. If that is right, list it under fullOnly in spec.json`);
    else bad(!SPEC.fullOnly[id], "has levels of detail, but fullOnly in spec.json lists it");
    bad(strays.every((e, k) => e > (strays[k - 1] ?? 0)), `the errors of the levels must rise: ${strays.join(", ")}`);
    const steps = strays.map(() => 0), used = new Set();
    const count = (mesh) => mesh.primitives.reduce((n, p) => n + accessors[p.indices].count / 3, 0);
    nodes.slice(0, own.nodes).forEach((node) => {
      if (node.mesh === undefined) return;
      const full = meshes[node.mesh], ids = node.extensions?.MSFT_lod?.ids;
      if (!ids) return steps.forEach((_, k) => { steps[k] += count(full); });
      if (!bad(ids.length === strays.length, `${node.name} has ${ids.length} levels of ${strays.length}`)) return;
      ids.forEach((at, k) => {
        const say = `level ${k + 1} of ${node.name}`, less = nodes[at], mesh = meshes[less?.mesh];
        if (!bad(at >= own.nodes && mesh && !used.has(at), `${say} is not a node of its own`)) return;
        used.add(at);
        bad(less.skin === node.skin && !far(local(less), local(node)), `${say} is not placed like the full model`);
        for (const p of mesh.primitives) {
          const from = full.primitives.find((q) => q.attributes.POSITION === p.attributes.POSITION);
          if (!bad(from && from.material === p.material && JSON.stringify(from.attributes) === JSON.stringify(p.attributes), `${say} does not share the vertices and material of the full model`)) continue;
          const corners = accessors[p.attributes.POSITION].count, { data } = read(file, p.indices);
          bad(data.length % 3 === 0 && data.every((v) => v < corners), `${say} uses a vertex past its ${corners}`);
        }
        steps[k] += count(mesh);
      });
    });
    bad(used.size === nodes.length - own.nodes, "a node belongs to no level and no scene");
    return steps;
  }

  // The clips of a shared rig: bones and animations, nothing to draw.
  function motion() {
    const want = SPEC.rigs[info.rig];
    if (!bad(want && clipFile(info) === id, `${id} is not the clip file of a shared rig`)) return;
    bad(!json.meshes?.length && !json.materials?.length && !json.images?.length, "a clip file holds no geometry");
    const at = scene(json);
    for (const b of want) bad(at.names.has(b), `no bone ${b}`);
    info.clips = (json.animations ?? []).map((a) => a.name);
    info.seconds = Object.fromEntries((json.animations ?? []).map((a) => [a.name, Math.max(...a.samplers.map((s) => read(file, s.input).data.at(-1)))]));
    for (const c of SPEC.clips[info.rig]) bad(info.clips.includes(c), `no clip ${c}`);
    for (const a of json.animations ?? []) for (const c of a.channels) {
      const bone = json.nodes[c.target.node].name, { input, output } = a.samplers[c.sampler];
      bad(want.includes(bone), `clip ${a.name} moves ${bone}, which is not in the rig`);
      for (const s of [input, output]) bad(read(file, s).data.every(Number.isFinite), `clip ${a.name} has a value that is not a number`);
      // Blender also writes the channels that never change. They must equal the rest pose.
      if (c.target.path === "rotation" || (c.target.path === "translation" && ["root", "hips"].includes(bone))) continue;
      const still = json.nodes[c.target.node][c.target.path] ?? (c.target.path === "scale" ? [1, 1, 1] : [0, 0, 0]);
      bad(read(file, output).data.every((v, i) => Math.abs(v - still[i % 3]) < 1e-3), `clip ${a.name} may only turn ${bone}`);
    }
    info.rest = rest(want, json, at);
  }
}

/** The file with the clips of a model: its own body's, or those of its rig. */
const clipFile = (m) => (m?.body ? `${m.body}.clips` : SPEC.clipFiles[m?.rig]);
const far = (a, b) => a.length !== b.length || a.some((v, i) => (typeof v === "number" ? Math.abs(v - b[i]) > 1e-3 : v !== b[i]));

/** Rules that need more than one file. models: Map of id to info. */
export function together(models) {
  const errors = [];
  const reference = {}, held = {};
  for (const [id, m] of models) {
    if (m?.rest) {
      const first = (reference[m.body ?? m.rig] ??= { id, rest: m.rest });
      for (const b of Object.keys(first.rest)) if (!m.rest[b] || far(first.rest[b], m.rest[b])) errors.push(`${id}: bone ${b} rests differently from ${first.id}, so parts cannot be swapped`);
    }
    // A weapon must not leave the hand when the same body changes suits.
    if (m?.wears) {
      const first = (held[m.body] ??= { id, at: m.socketsAt });
      for (const [s, at] of Object.entries(first.at)) if (!m.socketsAt[s] || far(at, m.socketsAt[s])) errors.push(`${id}: socket ${s} is not where ${first.id} has it`);
    }
    // Cloth that ends before or after its clip would jump when the clip repeats.
    const clips = m?.kind !== "clips" && models.get(clipFile(m))?.seconds;
    if (clips) for (const [c, t] of Object.entries(m.seconds ?? {})) if (Math.abs(t - clips[c]) > 1e-3) errors.push(`${id}: cloth of ${c} lasts ${t.toFixed(2)} s, the clip ${clips[c]?.toFixed(2)} s`);
    if (m?.variantOf) {
      const base = models.get(m.variantOf);
      if (!base) errors.push(`${id}: no base model ${m.variantOf}`);
      else {
        for (const s of Object.keys(base.socketsAt ?? {})) if (!m.socketsAt?.[s] || far(base.socketsAt[s], m.socketsAt[s])) errors.push(`${id}: socket ${s} moved from ${m.variantOf}`);
        // A viewer swaps the hulls and keeps the equipment, so what one hides the other must hide.
        const inside = (info) => [...(info.hidden ?? [])].sort().join();
        if (inside(base) !== inside(m)) errors.push(`${id}: mounts inside the hull differ from ${m.variantOf}`);
      }
    }
  }
  return errors;
}

/** tiers.py must have built every model since it last changed. */
export function current(script = readFileSync(join(HERE, "tiers.py"), "utf8")) {
  return SPEC.tiers === createHash("sha256").update(script.replaceAll("\r\n", "\n")).digest("hex") ? [] : ["levels of detail: tiers.py changed; run it again"];
}

export function all(folder = join(HERE, "glb"), wanted = []) {
  const models = new Map(), errors = [];
  for (const f of existsSync(folder) ? readdirSync(folder).filter((f) => f.endsWith(".glb")).sort() : []) {
    const id = f.slice(0, -4), r = check(readFileSync(join(folder, f)), id);
    models.set(id, r.info);
    errors.push(...r.errors.map((e) => `${id}: ${e}`));
  }
  for (const f of new Set([...models.values()].map(clipFile))) if (f && !models.has(f)) errors.push(`no clip file ${f}`);
  errors.push(...together(models));
  for (const w of wanted) if (!models.has(w)) errors.push(`${w}: no such model`);
  return { models, errors };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const shown = process.argv.slice(2), { models, errors } = all(), fitted = all(join(HERE, "humans", "glb"));
  for (const [id, m] of fitted.models) models.set(id, m);
  errors.push(...fitted.errors, ...current(), ...shown.filter((id) => !models.has(id)).map((id) => `${id}: no such model`));
  for (const [id, m] of models) if (m && (!shown.length || shown.includes(id))) console.log(`${id.padEnd(30)} ${m.kind.padEnd(7)} ${m.status.padEnd(9)} ${m.kind === "clips" ? `${String(m.clips?.length).padStart(6)} clips` : `${String(m.triangles ?? "?").padStart(6)} triangles${m.steps?.length > 1 ? `, then ${m.steps.slice(1).join(", ")}` : ", full detail only"}`}`);
  if (!models.size) errors.push("no models found");
  for (const e of errors) console.error(e);
  console.log(errors.length ? `${errors.length} problems` : `${models.size} models valid`);
  process.exitCode = errors.length ? 1 : 0;
}

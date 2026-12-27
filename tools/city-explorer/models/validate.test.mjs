// node --test validate.test.mjs
// Most cases break a good model on purpose and expect the matching error.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { all, check, current, identity, pack, parse, read, scene, together } from "./validate.mjs";

const file = (id) => readFileSync(new URL(`${id.includes(".") && !id.endsWith(".damaged") ? "humans/" : ""}glb/${id}.glb`, import.meta.url));
const broken = (id, change, name = id) => {
  const f = parse(file(id));
  f.bin = Buffer.from(f.bin);
  change(f.json, f.bin, f);
  return check(pack(f), name, { stale: false }).errors.join("\n");
};
const info = (json) => json.scenes[0].extras.openapoc;
const node = (json, name) => json.nodes.find((n) => n.name === name);

test("every committed model is valid and current", () => {
  const { models, errors } = all();
  assert.deepEqual(errors, []);
  assert.ok(models.size >= 15);
});

test("every suit cut to a body is valid and current", () => {
  const { models, errors } = all(fileURLToPath(new URL("humans/glb/", import.meta.url)));
  assert.deepEqual(errors, []);
  assert.equal(models.size, 40);
});

test("every historical Ground weapon has a drawable comparison", async () => {
  const { weapons } = await import("../ground/battle.js");
  const { json } = parse(readFileSync(new URL("legacy-weapons.glb", import.meta.url)));
  for (const { icon } of Object.values(weapons)) {
    const group = node(json, `item${icon}`);
    assert.ok(group?.children.some((i) => json.meshes[json.nodes[i].mesh]?.primitives.length), `item${icon}`);
  }
});

test("every historical City craft has a drawable comparison", () => {
  const { json } = parse(readFileSync(new URL("legacy-craft.glb", import.meta.url)));
  for (const name of ["scout", "valk", "hawk", "bike"]) assert.ok("_FINISH" in json.meshes[node(json, name).mesh].primitives[0].attributes, name);
});

test("the effect shapes are complete", () => {
  const { json } = parse(readFileSync(new URL("effects.glb", import.meta.url)));
  // Flat, except the jet, which leaves the origin along -Z, and the round ones.
  const boxes = { flame: [[-1, 1], [-0.866, 0.866], [-1, 0]], flash: [[-1, 1], [-1, 1], [-1, 1]], ring: [[-1, 1], [0, 0], [-1, 1]], shield: [[-1, 1], [-1, 1], [-1, 1]] };
  assert.deepEqual(json.nodes.map((n) => n.name).sort(), Object.keys(boxes));
  for (const n of json.nodes) {
    assert.deepEqual(Object.keys(n).sort(), ["mesh", "name"], `${n.name} is moved or has parts`);
    const [{ attributes, indices }, ...more] = json.meshes[n.mesh].primitives, { min, max } = json.accessors[attributes.POSITION];
    assert.ok(!more.length && indices >= 0 && "NORMAL" in attributes && "TEXCOORD_0" in attributes, n.name);
    boxes[n.name].forEach(([low, high], k) => assert.ok(Math.abs(min[k] - low) < 0.005 && Math.abs(max[k] - high) < 0.005, `${n.name}: ${min} to ${max}`));
  }
});

test("packing and parsing keep a model valid", () => assert.equal(broken("lancer-7000", () => {}), ""));

test("tiers.py has built every model since it changed", () => {
  assert.deepEqual(current(), []);
  assert.match(current("other").join(), /tiers\.py changed/);
});

// The simpler levels inside one model, broken on purpose.
const first = (j) => j.nodes.find((n) => n.extensions?.MSFT_lod), step = (j, k) => j.nodes[first(j).extensions.MSFT_lod.ids[k]];
for (const [title, change, expected] of [
  ["a model without levels", (j) => { j.nodes.length = info(j).levels.own.nodes; delete info(j).levels; }, /no levels of detail; run/],
  ["a full model that changed after its levels", (j, bin) => { bin[8] ^= 1; }, /stale levels/],
  ["a silent fall back to full detail", (j) => { Object.assign(info(j).levels, { errors: [], only: "reasons" }); }, /only full detail, because reasons/],
  ["a vertex that does not exist", (j, bin) => { const a = j.accessors[j.meshes[step(j, 0).mesh].primitives[0].indices]; bin.writeUInt16LE(65535, j.bufferViews[a.bufferView].byteOffset + a.byteOffset); }, /uses a vertex past/],
  ["a level that is not simpler", (j) => { step(j, 1).mesh = step(j, 0).mesh; }, /level 2 has/],
  ["a level with paint of its own", (j) => { j.meshes[step(j, 0).mesh].primitives[0].material = 1 - j.meshes[step(j, 0).mesh].primitives[0].material; }, /does not share the vertices and material/],
  ["a level in the scene", (j) => { j.scenes[0].nodes.push(first(j).extensions.MSFT_lod.ids[0]); }, /would be drawn twice/],
  ["a level that nothing uses", (j) => { first(j).extensions.MSFT_lod.ids.pop(); }, /belongs to no level/],
]) test(`levels of detail: ${title}`, () => assert.match(broken("lancer-7000", change), expected));

const cases = [
  ["a wrong file name", "lancer-7000", () => {}, /does not match the file name/, "other"],
  ["an unknown slot", "lancer-7000", (j) => { j.materials[0].name = "lancer-7000.shiny"; }, /unknown slot shiny/],
  ["clay in a pilot", "lancer-7000", (j) => { j.materials[0].name = "lancer-7000.clay"; }, /clay is for blockouts/],
  ["double sided material", "lancer-7000", (j) => { j.materials[0].doubleSided = true; }, /single sided/],
  ["a fitted suit whose pictures nobody lends", "heavy-man.megapol", (j) => { j.materials.find((m) => !m.name.endsWith("cloth.suit") && !m.name.endsWith("glow")).name = "heavy-man.megapol.other.plate"; }, /must borrow the pictures of megapol/],
  ["a missing normal map", "lancer-7000", (j) => { delete j.materials.find((m) => m.name.endsWith("plate")).normalTexture; }, /needs colour/],
  ["a forbidden extension", "lancer-7000", (j) => { j.extensionsUsed = ["KHR_draco_mesh_compression"]; }, /not allowed/],
  ["an external buffer", "lancer-7000", (j) => { j.buffers[0].uri = "x.bin"; }, /embedded buffer/],
  ["too many triangles", "megapol", (j) => { info(j).kind = "pod"; }, /triangles, limit/],
  ["a large texture", "megapol", (j) => { info(j).kind = "pod"; }, /1024 x 1024, limit 512/],
  ["no game entry", "m4000", (j) => { info(j).covers = []; }, /covers no game data/],
  ["a missing socket", "m4000", (j) => { node(j, "muzzle").name = "barrel"; }, /no socket muzzle/],
  ["a weapon for both hands without a point for the left", "m4000", (j) => { node(j, "support").name = "rest"; }, /no socket support/],
  ["a weapon that points backwards", "m4000", (j) => { node(j, "muzzle").translation[2] *= -1; }, /along \+Z/],
  ["a missing craft slot", "valkyrie-interceptor", (j) => { node(j, "slot_01").name = "slot_09"; }, /no socket slot_01/],
  ["a mirrored node", "sd-elite", (j) => { node(j, "booster_l").scale = [-1, 1, 1]; }, /scaled or mirrored/],
  ["a missing bone", "megapol", (j) => { node(j, "forearm_l").name = "elbow_l"; }, /no bone forearm_l/],
  ["a missing part", "megapol", (j) => { node(j, "helmet").name = "hat"; }, /no skinned part helmet/],
  ["a missing clip", "humanoid-clips", (j) => { j.animations.find((a) => a.name === "kneel").name = "sit"; }, /no clip kneel/],
  ["a suit with clips of its own", "megapol", (j) => { j.animations = [{ name: "idle", channels: [], samplers: [] }]; }, /clips belong in humanoid-clips/],
  ["cloth that moves a leg", "civilian-female-2", (j) => { const w = j.animations.find((a) => a.name === "walk"); w.channels[0].target.node = j.nodes.findIndex((n) => n.name === "thigh_l"); }, /may only turn cloth, not move thigh_l/],
  ["cloth that hangs from an arm", "civilian-female-2", (j) => { node(j, "hips").name = "x"; node(j, "hand_l").name = "hips"; node(j, "x").name = "hand_l"; }, /cloth bone skirt_00_0 hangs from hand_l/],
  ["a body that turns a bone it does not name", "skeletoid", (j) => { info(j).turns = ["neck"]; }, /not move head/],
  ["cloth for a clip nobody plays", "civilian-female-2", (j) => { j.animations[0].name = "waltz"; }, /waltz, which is not a shared clip/],
  ["a clip that stretches a bone", "humanoid-clips", (j) => { j.nodes.find((n) => n.name === "forearm_l").translation[1] += 1; }, /may only turn/],
  ["swapped hands", "megapol", (j) => { const l = node(j, "hand_l"), r = node(j, "hand_r"); l.name = "hand_r"; r.name = "hand_l"; }, /left hand belongs/],
  ["a name three.js would change", "sd-turbo", (j) => { node(j, "flame").name = "flame.001"; }, /would be changed/],
  ["an old format", "lancer-7000", (j) => { info(j).format = 0; }, /format 0, expected/],
  ["an unknown status", "lancer-7000", (j) => { info(j).status = "done"; }, /unknown status/],
  ["an unknown space", "lancer-7000", (j) => { info(j).space = "sea"; }, /unknown space/],
  ["an unknown kind", "lancer-7000", (j) => { info(j).kind = "boat"; }, /unknown kind/],
  ["missing extras", "lancer-7000", (j) => { delete j.scenes[0].extras; }, /no scene extras/],
  ["an agent without a rig", "megapol", (j) => { delete info(j).rig; }, /must use a shared rig/],
  ["an agent with its own rig", "megapol", (j) => { info(j).rig = "own"; }, /must use a shared rig/],
  ["an unknown rig", "megapol", (j) => { info(j).rig = "dog"; }, /unknown rig dog/],
  ["an extra bone", "megapol", (j) => { node(j, "neck").name = "collar"; }, /unexpected bone collar/],
  ["two skeletons", "megapol", (j) => { j.skins.push(j.skins[0]); }, /share one skeleton/],
  ["feet off the ground", "megapol", (j) => { node(j, "rig").translation = [0, 3, 0]; }, /feet belong at 0/],
  ["a damaged file with no base", "valkyrie-interceptor.damaged", (j) => { delete info(j).variantOf; }, /sets variantOf/],
  ["a base that claims to be a variant", "valkyrie-interceptor", (j) => { info(j).variantOf = "x"; }, /sets variantOf/],
  ["a misspelt mount kind on equipment", "lancer-7000", (j) => { info(j).fits = "wepon"; }, /unknown mount kind wepon/],
  ["a misspelt mount kind on a craft", "valkyrie-interceptor", (j) => { info(j).slots.slot_00 = "wepon"; }, /unknown mount kind wepon/],
  ["a badly named slot", "valkyrie-interceptor", (j) => { info(j).slots.nose = "weapon"; }, /must be named slot_00/],
  ["a hidden mount that does not exist", "valkyrie-interceptor", (j) => { info(j).hidden = ["slot_09"]; }, /hidden mount slot_09/],
  ["a scaled socket", "lancer-7000", (j) => { node(j, "mount").scale = [2, 2, 2]; }, /socket mount is scaled/],
  ["a mirrored socket", "lancer-7000", (j) => { node(j, "mount").scale = [-1, 1, 1]; }, /socket mount is scaled or mirrored/],
  ["a socket with a mesh", "lancer-7000", (j) => { node(j, "mount").mesh = 0; }, /socket mount has a mesh/],
  ["repeated node names", "lancer-7000", (j) => { node(j, "muzzle").name = "mount"; }, /must be unique/],
  ["a space in a node name", "sd-turbo", (j) => { node(j, "flame").name = "the flame"; }, /would be changed/],
  ["another model's material", "lancer-7000", (j) => { j.materials[0].name = "megapol.plate"; }, /must be named <model>/],
  ["a face without a material", "lancer-7000", (j) => { delete j.meshes[0].primitives[0].material; }, /no material/],
  ["see-through metal", "lancer-7000", (j) => { j.materials[0].alphaMode = "BLEND"; }, /only glass blends/],
  ["a dark glow", "sd-turbo", (j) => { delete j.materials.find((m) => m.name.endsWith("glow")).emissiveFactor; }, /glow must emit/],
  ["a separate occlusion texture", "lancer-7000", (j) => { j.materials.find((m) => m.name.endsWith("plate")).occlusionTexture.index = j.materials.find((m) => m.name.endsWith("plate")).normalTexture.index; }, /occlusion must share/],
  ["a PNG texture", "lancer-7000", (j) => { j.images[0].mimeType = "image/png"; }, /embedded JPEG/],
  ["missing normals", "lancer-7000", (j) => { delete j.meshes[0].primitives[0].attributes.NORMAL; }, /no normals/],
  ["missing texture coordinates", "lancer-7000", (j) => { delete j.meshes[0].primitives.find((p) => !j.materials[p.material].name.endsWith("glow")).attributes.TEXCOORD_0; }, /no texture coordinates/],
  ["lines instead of triangles", "lancer-7000", (j) => { j.meshes[0].primitives[0].mode = 1; }, /indexed triangles/],
  ["a truncated accessor", "lancer-7000", (j) => { j.accessors[0].count += 100000; }, /runs past its buffer/],
];
for (const [title, id, change, expected, name] of cases) test(`rejects ${title}`, () => assert.match(broken(id, change, name), expected));

const rewind = (j, bin, count) => {
  // Swap two corners of the first triangles of the first mesh.
  const p = j.meshes[node(j, "alien-scout").mesh].primitives[0], a = j.accessors[p.indices], v = j.bufferViews[a.bufferView];
  const size = a.componentType === 5125 ? 4 : 2, at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  for (let i = 0; i < Math.min(count, a.count / 3); i++) {
    const t = at + i * 3 * size, keep = Buffer.from(bin.subarray(t, t + size));
    bin.copy(bin, t, t + size, t + 2 * size);
    keep.copy(bin, t + size);
  }
};
test("rejects one inside-out face", () => assert.match(broken("alien-scout", (j, b) => rewind(j, b, 1)), /point opposite ways/));
test("rejects an inside-out hull", () => assert.match(broken("alien-scout", (j, b) => rewind(j, b, Infinity)), /disagree with their normals/));

const poke = (id, find, value) => broken(id, (j, bin) => {
  const p = j.meshes[node(j, id === "megapol" ? "body" : id)?.mesh ?? 0].primitives[0], a = j.accessors[find(p)], v = j.bufferViews[a.bufferView];
  const at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  if (a.componentType === 5126) bin.writeFloatLE(value, at); else if (a.componentType === 5123) bin.writeUInt16LE(value, at); else bin.writeUInt32LE(value, at);
});
test("rejects a position that is not a number", () => assert.match(poke("lancer-7000", (p) => p.attributes.POSITION, NaN), /not finite/));
test("rejects an index past the last vertex", () => assert.match(poke("lancer-7000", (p) => p.indices, 65000), /index out of range/));
test("rejects texture coordinates outside the atlas", () => assert.match(poke("lancer-7000", (p) => p.attributes.TEXCOORD_0, 3), /leave the atlas/));
test("rejects skin weights that do not add up", () => assert.match(poke("megapol", (p) => p.attributes.WEIGHTS_0, 7), /do not add up to 1/));

// Turn whole parts round together with their normals, so that winding and
// normals still agree. choose(part) picks the parts to turn.
const inside = (id, choose) => broken(id, (j, bin, f) => {
  for (const mesh of j.meshes) for (const p of mesh.primitives) {
    const at = read(f, p.attributes.POSITION).data, idx = read(f, p.indices).data, up = new Map();
    const key = (i) => [0, 1, 2].map((k) => Math.round(at[i * 3 + k] * 1e4)).join(), root = (k) => { while (up.get(k) !== k) k = up.get(k); return k; };
    for (const i of idx) up.set(key(i), up.get(key(i)) ?? key(i));
    for (let i = 0; i < idx.length; i += 3) for (const k of [1, 2]) if (root(key(idx[i])) !== root(key(idx[i + k]))) up.set(root(key(idx[i])), root(key(idx[i + k])));
    const turned = choose([...new Set([...up.keys()].map(root))]);
    const a = j.accessors[p.indices], v = j.bufferViews[a.bufferView], size = a.componentType === 5125 ? 4 : 2, start = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
    for (let i = 0; i < idx.length; i += 3) if (turned.has(root(key(idx[i])))) {
      const t = start + i * size, keep = Buffer.from(bin.subarray(t, t + size));
      bin.copy(bin, t, t + size, t + 2 * size);
      keep.copy(bin, t + size);
    }
    const n = j.accessors[p.attributes.NORMAL], nv = j.bufferViews[n.bufferView], from = (nv.byteOffset ?? 0) + (n.byteOffset ?? 0);
    for (let i = 0; i < n.count; i++) if (up.has(key(i)) && turned.has(root(key(i)))) for (let k = 0; k < 3; k++) bin.writeFloatLE(-bin.readFloatLE(from + (i * 3 + k) * 4), from + (i * 3 + k) * 4);
  }
});
test("rejects parts turned inside out with matching normals", () => {
  let done = false;
  const errors = inside("light-weapons-control", (parts) => { if (done) return new Set(); done = true; return new Set(parts.slice(0, 1)); });
  assert.match(errors, /^1 closed parts are inside out/);
});
// Two boxes in one mesh; the second, small one is inside out.
const boxes = (at, size = 1) => {
  const position = [], index = [];
  for (const [o, s, turn] of [[[0, 0, 0], 4, false], [at, size, true]]) {
    const n = position.length / 3;
    for (let i = 0; i < 8; i++) position.push(o[0] + s * (i & 1), o[1] + s * ((i >> 1) & 1), o[2] + s * (i >> 2));
    for (const [a, b, c, d] of [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]]) for (const t of [[a, b, c], [a, c, d]]) index.push(...(turn ? t.reverse() : t).map((i) => i + n));
  }
  const bin = Buffer.concat([Buffer.from(Float32Array.from(position).buffer), Buffer.from(Uint32Array.from(index).buffer)]), split = position.length * 4;
  const json = { asset: { version: "2.0" }, scene: 0, scenes: [{ nodes: [0], extras: { openapoc: { kind: "pod" } } }], nodes: [{ name: "x", mesh: 0 }], materials: [{ name: "x.glow", emissiveFactor: [1, 1, 1] }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 }, indices: 1, material: 0 }] }], buffers: [{ byteLength: bin.length }],
    bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: split }, { buffer: 0, byteOffset: split, byteLength: index.length * 4 }],
    accessors: [{ bufferView: 0, componentType: 5126, type: "VEC3", count: position.length / 3 }, { bufferView: 1, componentType: 5125, type: "SCALAR", count: index.length }] };
  return check(pack({ json, bin }), "x", { stale: false }).errors.join("\n");
};
for (const [title, at, size] of [["apart", [9, 9, 9]], ["sharing a corner", [4, 4, 4]], ["sharing part of an edge", [4, 4, 0]], ["of equal size sharing a whole edge", [4, 4, 0], 4]])
  test(`finds an inside-out box ${title}`, () => assert.match(boxes(at, size), /^1 closed parts are inside out/m));

test("rejects a whole model turned inside out", () => assert.match(inside("light-weapons-control", (parts) => new Set(parts)), /inside out: faces point inwards/));
test("rejects a model whose source changed", () => {
  const f = parse(file("lancer-7000"));
  info(f.json).digest = "0";
  assert.match(check(pack(f), "lancer-7000").errors.join(), /stale: rebuild/);
});
test("rejects files that are not GLB", () => {
  assert.match(check(Buffer.from("no"), "x").errors.join(), /not a GLB/);
  assert.match(check(file("lancer-7000").subarray(0, 5000), "lancer-7000").errors.join(), /length does not match/);
});

test("axes: +Z is forward, +X is the left side, +Y is up", () => {
  // The two Queenspawn ends differ, so a flipped axis cannot pass.
  const f = parse(file("queenspawn")), mesh = f.json.meshes[node(f.json, "queenspawn").mesh];
  let front = -Infinity, back = Infinity;
  for (const p of mesh.primitives) {
    const { data } = read(f, p.attributes.POSITION);
    for (let i = 2; i < data.length; i += 3) { front = Math.max(front, data[i]); back = Math.min(back, data[i]); }
  }
  assert.ok(front > 30 && back < -30 && back > -36, `${back} to ${front}`);
  const m4000 = check(file("m4000"), "m4000").info.socketsAt;
  assert.ok(m4000.muzzle[14] > 9 && m4000.support[13] < 0);
  const hands = check(file("megapol"), "megapol").info.socketsAt;
  assert.ok(hands.grip_l[12] > 3 && hands.grip_r[12] < -3 && hands.overhead[13] > 26);
});

test("suits must share one rest pose", () => {
  const a = check(file("megapol"), "megapol").info, b = check(file("xcom-agent"), "xcom-agent").info;
  assert.deepEqual(together(new Map([["a", a], ["b", b]])), []);
  b.rest.forearm_l[13] += 0.1;
  assert.match(together(new Map([["a", a], ["b", b]])).join(), /forearm_l rests differently/);
});

test("one body holds a weapon in the same place in every suit", () => {
  const read_ = (id) => check(file(id), id, { stale: false }).info, a = read_("heavy-man.megapol"), b = read_("heavy-man.xcom-disruptor"), pair = new Map([["a", a], ["b", b]]);
  assert.deepEqual(together(pair), []);
  b.socketsAt.grip_r[13] += 1;
  assert.match(together(pair).join(), /socket grip_r is not where a has it/);
});

// Known joints that go deeper into the floor than FLOOR, in units, by clip. They
// may not get worse. Lower or drop a value when its model gets better.
const FLOOR = 0.5;
const DEEPER = {
  megapol: { knee_r: [[/^(kneel_to_prone|prone_to_kneel)/, 0.52]] },
};
/** The knees and elbows of these models that rest too deep or too high, each model in the clips it plays. */
const floating = (ids, clipsOf, deeper = DEEPER, higher = {}) => {
  const clips = parse(file(clipsOf)), bones = scene(clips.json).names, wrong = [];
  const tracks = (f, name) => {
    const a = f.json.animations?.find((a) => a.name === name);
    return (a?.channels ?? []).map((c) => {
      const { input, output } = a.samplers[c.sampler], bone = f.json.nodes[c.target.node].name;
      return { node: bones.get(bone), path: c.target.path, times: read(f, input).data, ...read(f, output) };
    }).filter((t) => t.node !== undefined); // without cloth
  };
  // The height row of each bone's matrix in every frame. These models share one
  // rest pose, and their tracks have a key for each frame, or one if they rest.
  const play = (all) => Array.from({ length: Math.round(Math.max(...all.map((t) => t.times.at(-1))) * 24) + 1 }, (_, frame) => {
    const nodes = clips.json.nodes.map((n) => ({ ...n }));
    for (const { node, path, times, data, n } of all) {
      const i = Math.max(0, times.findLastIndex((t) => t < (frame + 0.5) / 24));
      nodes[node][path] = data.subarray(i * n, i * n + n);
    }
    return scene({ ...clips.json, nodes }).world.map((m) => [m[1], m[5], m[9], m[13]]);
  });
  const shared = new Map(clips.json.animations.filter((a) => /kneel|prone|crawl|fall|get_up/.test(a.name)).map(({ name }) => {
    const base = tracks(clips, name);
    return [name, { base, frames: play(base) }];
  }));
  for (const id of ids) {
    const f = parse(file(id)), { json } = f;
    if (info(json).rig !== "humanoid" || info(json).kind === "clips") continue;
    const skin = json.skins[0], bind = read(f, skin.inverseBindMatrices).data;
    const joints = skin.joints.map((j) => json.nodes[j].name), skins = { knee_l: new Map(), knee_r: new Map(), elbow_l: new Map(), elbow_r: new Map() };
    for (const p of json.nodes.filter((n) => n.skin !== undefined).flatMap((n) => json.meshes[n.mesh].primitives)) {
      const [at, joint, weight] = ["POSITION", "JOINTS_0", "WEIGHTS_0"].map((k) => read(f, p.attributes[k]).data);
      for (let i = 0; i < at.length / 3; i++) {
        const w = weight.subarray(i * 4, i * 4 + 4), j = joint.subarray(i * 4, i * 4 + 4), [, limb, side] = joints[j[w.indexOf(Math.max(...w))]].match(/^(thigh|shin|upperarm|forearm)_([lr])$/) ?? [];
        if (limb) skins[`${limb.endsWith("arm") ? "elbow" : "knee"}_${side}`].set(at.subarray(i * 3, i * 3 + 3).join(), { at: at.subarray(i * 3, i * 3 + 3), j, w });
      }
    }
    for (const [name, { base, frames }] of shared) {
      const own = [name, name.replace(/_(one|two)_handed$/, "")].map((n) => tracks(f, n)).find((t) => t.length);
      const rows = (own ? play([...base, ...own]) : frames).map((world) => joints.map((bone, i) => {
        const row = world[bones.get(bone)];
        return row && [0, 1, 2, 3].map((c) => row[0] * bind[i * 16 + c * 4] + row[1] * bind[i * 16 + c * 4 + 1] + row[2] * bind[i * 16 + c * 4 + 2] + row[3] * bind[i * 16 + c * 4 + 3]);
      }));
      for (const [part, points] of Object.entries(skins)) {
        const low = rows.map((row) => {
          let least = Infinity;
          for (const { at, j, w } of points.values()) {
            let y = 0;
            for (let k = 0; k < 4; k++) if (w[k]) { const r = row[j[k]]; y += w[k] * (r[0] * at[0] + r[1] * at[1] + r[2] * at[2] + r[3]); }
            if (y < least) least = y;
          }
          return least;
        });
        const deep = -Math.min(...low), allowed = (by) => by[id]?.[part]?.find(([clip]) => clip.test(name))?.[1] ?? FLOOR, limit = allowed(deeper);
        if (deep > limit) wrong.push(`${id} ${name}: ${part} is ${deep.toFixed(2)} in the floor, limit ${limit}`);
        // The joints that carry the body also have to reach the floor.
        const rests = part === "knee_l" ? /^((aim|fire)_)?kneel(_(one|two)_handed)?$/ : part.startsWith("elbow") ? /^((aim|fire)_)?prone(_(one|two)_handed)?$/ : null;
        const high = Math.max(...low), most = allowed(higher);
        if (rests?.test(name) && high > most) wrong.push(`${id} ${name}: ${part} is ${high.toFixed(2)} above the floor, limit ${most}`);
      }
    }
  }
  return wrong;
};
const listed = (folder) => readdirSync(new URL(folder, import.meta.url)).filter((n) => n.endsWith(".glb")).map((n) => n.slice(0, -4));
test("kneeling knees and prone elbows rest on the floor", () => assert.deepEqual(floating(listed("glb"), "humanoid-clips"), []));
// The same for suits cut to a body: Megapol's knee trim, and Marsec's left elbow.
const FITTED_DEEPER = {
  "civilian-female-2.megapol": { knee_l: [[/^(kneel_to_prone|prone_to_kneel)/, 0.52]] },
  "older-man.megapol": { knee_l: [[/prone/, 0.53]], knee_r: [[/_prone$/, 0.52]] },
  "older-woman.megapol": { knee_l: [[/^(kneel_to_prone|prone_to_kneel)/, 0.51]] },
  "strong-woman.megapol": { knee_r: [[/^(kneel_to_prone|prone_to_kneel)/, 0.53]] },
};
const FITTED_HIGHER = {
  "civilian-female-1.marsec": { elbow_l: [[/^(aim|fire)_prone$/, 0.57]] },
  "civilian-female-2.marsec": { elbow_l: [[/^aim_prone$/, 0.54]] },
  "older-woman.marsec": { elbow_l: [[/^aim_prone$/, 0.55]] },
};
for (const clips of listed("humans/glb").filter((id) => id.endsWith(".clips"))) {
  const body = clips.slice(0, -6);
  test(`knees and elbows of the ${body} rest on the floor`, () => assert.deepEqual(floating(listed("humans/glb").filter((id) => id.startsWith(`${body}.`)), clips, FITTED_DEEPER, FITTED_HIGHER), []));
}

// The same stance ends one clip and starts the next, so nobody may jump between them.
const JOINS = ["", "_one_handed", "_two_handed"].flatMap((h) => [["idle", "stand_to_kneel"], ["stand_to_kneel", "kneel"], ["kneel", "kneel_to_prone"], ["kneel_to_prone", "prone"]].map((pair) => pair.map((n) => n + h)));
JOINS.push(["raise", "aim"], ["raise_kneel", "aim_kneel"], ["aim_kneel", "fire_kneel"], ["kneel", "fall_kneel"], ["idle", "fall"], ["get_up", "idle"]);
for (const id of ["humanoid-clips", ...listed("humans/glb").filter((n) => n.endsWith(".clips"))]) test(`the clips of ${id} meet`, () => {
  const f = parse(file(id)), { json } = f;
  const joints = (name, last) => {
    const nodes = json.nodes.map((n) => ({ ...n })), { channels, samplers } = json.animations.find((a) => a.name === name);
    for (const { sampler, target } of channels) {
      const { data, n } = read(f, samplers[sampler].output);
      nodes[target.node][target.path] = last ? data.slice(-n) : data.slice(0, n);
    }
    return scene({ ...json, nodes }).world.map((m) => [m[12], m[13], m[14]]);
  };
  const apart = JOINS.map(([a, b]) => {
    const [p, q] = [joints(a, true), joints(b, false)], most = Math.max(...p.map((at, i) => Math.hypot(...at.map((v, k) => v - q[i][k]))));
    return most > 0.05 && `${a} ends ${most.toFixed(2)} from where ${b} starts`;
  });
  assert.deepEqual(apart.filter(Boolean), []);
});

test("the page offers every body that has files", () => {
  const [, bodies] = readFileSync(new URL("index.html", import.meta.url), "utf8").match(/^const BODIES = \{(.*)\};$/m);
  assert.deepEqual([...bodies.matchAll(/"([^"]+)":/g)].map(([, id]) => `${id}.clips`).sort(), listed("humans/glb").filter((id) => id.endsWith(".clips")).sort());
});

/** stage.js, which is written for a page. Read its files from disk and skip the pictures. */
async function openStage(t) {
  const three = new URL("../characters/three.module.min.js", import.meta.url).href, web = fetch;
  const hooks = registerHooks({ resolve: (name, context, next) => next(name === "three" ? three : name, context) });
  const page = { self: globalThis, createImageBitmap: async () => ({}), fetch: async (url) => (String(url).startsWith("blob:") ? web(url) : new Response(readFileSync(new URL(url, import.meta.url)))) };
  const before = Object.keys(page).map((name) => [name, Object.getOwnPropertyDescriptor(globalThis, name)]);
  t.after(() => {
    hooks.deregister();
    for (const [name, own] of before) own ? Object.defineProperty(globalThis, name, own) : delete globalThis[name];
  });
  Object.assign(globalThis, page);
  return import("./stage.js");
}

test("all selectable models play seven looping dances and restore their pose", async (t) => {
  const { load, T, pose: stance, attach } = await openStage(t);
  const { dances } = await import("./dances.js");
  const { shelves } = await import("../ground/props/enhanced/index.js");
  const rows = JSON.parse(readFileSync(new URL("checklist.json", import.meta.url)));
  const roster = new Set([...rows.flatMap((r) => r.looks ?? [r.model]), ...shelves.flatMap(([, ids]) => ids)].filter(Boolean));
  const damaged = [...roster].filter((id) => rows.some((r) => r.model === id && r.damaged)).map((id) => `${id}.damaged`);
  const fitted = listed("humans/glb").filter((id) => !id.endsWith(".clips"));
  t.diagnostic(`Entries: ${roster.size}, damaged variants: ${damaged.length}, fitted suits: ${fitted.length}`);
  for (const id of [...roster, ...damaged, ...fitted]) {
    const model = await load(id, fitted.includes(id) ? "humans/glb/" : "glb/");
    const { root, info } = model, mixer = new T.AnimationMixer(root);
    if (info.rig === "humanoid") {
      attach(model, "grip_r", await load("m4000"), "grip");
      stance(model, "walk", 0.36, "aim");
    }
    const clips = await dances(model);
    assert.deepEqual(clips.map((c) => c.name).sort(), ["breakbeat", "power", "robot", "salute", "shuffle", "swing", "victory"], id);
    for (const clip of clips) {
      const label = `${id} ${clip.name}`;
      assert.equal(clip.duration, ["power", "breakbeat"].includes(clip.name) ? 6 : 2, label);
      const nodes = new Set(clip.tracks.map((track) => {
        const name = track.name.split(".")[0], node = name ? root.getObjectByName(name) : root;
        assert.ok(node, `${label}: ${name}`);
        const n = track.getValueSize();
        assert.deepEqual(track.values.slice(0, n), track.values.slice(-n), `${label}: ${track.name}`);
        return node;
      }));
      const pose = () => [...nodes].flatMap((o) => [...o.position, ...o.quaternion, ...o.scale]);
      const rest = pose();
      mixer.clipAction(clip).play();
      mixer.setTime(0);
      const start = pose();
      mixer.setTime(0.25);
      assert.ok(pose().some((v, i) => Math.abs(v - start[i]) > 0.01), label);
      if (info.rig === "humanoid") {
        const feet = ["foot_l", "foot_r"].map((n) => root.getObjectByName(n));
        mixer.setTime(0);
        const planted = feet.map((o) => o.getWorldPosition(new T.Vector3()));
        const position = (name) => root.getObjectByName(name).getWorldPosition(new T.Vector3());
        let freeze;
        for (let i = 1; i < clip.duration * 24; i++) {
          mixer.setTime(i / 24);
          if (clip.name === "power") {
            if (i >= 66 && i <= 90) {
              const head = position("head");
              assert.ok(Math.hypot(head.x, head.z) < 0.01 && position("hips").y > head.y, `${label}: headspin ${i}`);
            }
            if (i >= 104 && i <= 124) {
              const palm = position("hand_l");
              assert.ok(Math.hypot(palm.x, palm.z) < 0.01 && Math.abs(palm.y) < 1.5 &&
                position("head").y > palm.y && position("hips").y > position("head").y, `${label}: palm ${palm.toArray()}`);
              freeze ??= pose();
              assert.ok(pose().every((v, k) => Math.abs(v - freeze[k]) < 1e-5), `${label}: handstand ${i}`);
            }
          } else {
            const drift = feet.map((o, k) => o.getWorldPosition(new T.Vector3()).distanceTo(planted[k]));
            const kicking = clip.name === "shuffle" || clip.name === "breakbeat";
            assert.ok((kicking ? Math.min(...drift) : Math.max(...drift)) < 0.01, `${label}: frame ${i}, drift ${drift}`);
          }
          const hand = root.getObjectByName("grip_r"), gun = hand.getObjectByName("grip");
          assert.ok(hand.getWorldPosition(new T.Vector3()).distanceTo(gun.getWorldPosition(new T.Vector3())) < 0.001, label);
        }
      }
      mixer.stopAllAction();
      assert.deepEqual(pose(), rest, label);
    }
  }
});

test("a viewer loads the levels of every model", async (t) => {
  const { load } = await openStage(t);
  for (const folder of ["glb/", "humans/glb/"]) for (const [id, { kind, steps }] of all(fileURLToPath(new URL(folder, import.meta.url))).models) {
    if (kind === "clips") continue;
    const { root } = await load(id, folder), drawn = steps.map(() => 0);
    root.traverse((o) => { if (o.isMesh) drawn.forEach((_, k) => { drawn[k] += (o.geometry.levels?.[k] ?? o.geometry).index.count / 3; }); });
    assert.deepEqual(drawn, steps, id);
  }
});

test("the left elbows of the Disruptor and Marsec stay out of the floor with every weapon", async (t) => {
  const { T, DEEP, load, attach, pose, wear } = await openStage(t), wrong = [], p = new T.Vector3(), q = new T.Vector3();
  const weapons = listed("glb").filter((id) => ["grip", "support"].every((s) => node(parse(file(id)).json, s)));
  assert.ok(weapons.length >= 18);
  const suits = ["glb/", "humans/glb/"].flatMap((folder) => listed(folder).filter((id) => /^(.+\.)?(xcom-disruptor|marsec)$/.test(id)).map((id) => [id, folder]));
  assert.equal(suits.length, 22);
  // The same arms on another suit, which does not have the Disruptor's own arm turns.
  for (const suit of ["xcom-disruptor", "marsec"]) suits.push(["megapol", "glb/", suit], ["average-man.megapol", "humans/glb/", `average-man.${suit}`]);
  for (const [wearer, folder, donor] of suits) {
    const model = await load(wearer, folder), id = donor ? `${wearer} in the arm of ${donor}` : wearer, arm = [];
    if (donor) wear(model, await load(donor, folder), "left_arm");
    model.root.getObjectByName("left_arm").traverse((o) => { if (o.isMesh) arm.push(o); });
    // The point of hard skin that reaches furthest past the elbow, which steady() should find.
    model.root.updateMatrixWorld(true);
    const [shoulder, elbow, wrist] = ["upperarm_l", "forearm_l", "hand_l"].map((n) => model.root.getObjectByName(n).getWorldPosition(new T.Vector3()));
    const past = { upperarm_l: elbow.clone().sub(shoulder).normalize(), forearm_l: elbow.clone().sub(wrist).normalize() }, tip = { reach: 0 };
    for (const mesh of arm) for (let i = 0; i < mesh.geometry.attributes.position.count; i++) {
      const { skinIndex, skinWeight } = mesh.geometry.attributes, along = past[mesh.skeleton.bones[skinIndex.getX(i)].name];
      const reach = along && skinWeight.getX(i) > 0.99 ? mesh.localToWorld(mesh.getVertexPosition(i, p)).sub(elbow).dot(along) : 0;
      if (reach > tip.reach) Object.assign(tip, { reach, mesh, i });
    }
    if (tip.reach < 0.7) wrong.push(`${id}: the edge past the elbow reaches ${tip.reach.toFixed(2)}, which steady() may not lift`);
    for (const name of weapons) {
      const weapon = await load(name), held = attach(model, "grip_r", weapon, "grip");
      for (const clip of ["prone_two_handed", "raise_prone", "aim_prone", "fire_prone", "lower_prone", "crawl_two_handed"]) {
        let low = 0, deep = 0, gap = 0;
        for (const time of [0, 0.25, 0.5, 0.75]) {
          pose(model, clip, time);
          model.root.updateMatrixWorld(true);
          for (const mesh of arm) for (let i = 0; i < mesh.geometry.attributes.position.count; i++) low = Math.min(low, mesh.localToWorld(mesh.getVertexPosition(i, p)).y);
          if (tip.mesh) deep = Math.max(deep, -tip.mesh.localToWorld(tip.mesh.getVertexPosition(tip.i, p)).y);
          gap = Math.max(gap, model.root.getObjectByName("grip_l").getWorldPosition(p).distanceTo(weapon.root.getObjectByName("support").getWorldPosition(q)));
        }
        if (-low > FLOOR) wrong.push(`${id} ${clip} with ${name}: ${(-low).toFixed(2)} in the floor, limit ${FLOOR}`);
        if (deep > DEEP + 0.001) wrong.push(`${id} ${clip} with ${name}: the edge past the elbow is ${deep.toFixed(3)} in the floor, limit ${DEEP}`);
        if (gap > 0.01) wrong.push(`${id} ${clip} with ${name}: the left hand is ${gap.toFixed(2)} from the weapon`);
      }
      held.removeFromParent();
    }
  }
  assert.deepEqual(wrong, []);
});

test("cloth lasts as long as its clip", () => {
  const read_ = (id) => check(file(id), id, { stale: false }).info, dress = read_("civilian-female-2"), clips = read_("humanoid-clips");
  assert.deepEqual(together(new Map([["humanoid-clips", clips], ["civilian-female-2", dress]])), []);
  dress.seconds.walk *= 2;
  assert.match(together(new Map([["humanoid-clips", clips], ["civilian-female-2", dress]])).join(), /cloth of walk lasts/);
});

test("a damaged variant keeps the sockets and the hidden mounts of its base", () => {
  const read_ = (id) => check(file(id), id).info, both = (change) => {
    const b = read_("valkyrie-interceptor.damaged");
    change(b);
    return together(new Map([["valkyrie-interceptor", read_("valkyrie-interceptor")], ["b", b]])).join();
  };
  assert.equal(both(() => {}), "");
  assert.match(both((b) => { b.socketsAt.slot_00[12] += 1; }), /slot_00 moved/);
  // The fire of an engine inside the hull leaves by this point.
  assert.match(both((b) => { b.socketsAt.exhaust[14] += 1; }), /exhaust moved/);
  // The game swaps to this hull below half health; the engine must stay inside it.
  assert.match(both((b) => { delete b.hidden; }), /mounts inside the hull differ/);
  assert.match(both((b) => { b.hidden = ["slot_00"]; }), /mounts inside the hull differ/);
});

test("repeated modules share one mesh", () => {
  const { json } = parse(file("heavy-weapons-control"));
  assert.equal(new Set(["module", "module_2", "module_3"].map((n) => node(json, n).mesh)).size, 1);
});

test("every model has a picture of its current file", () => {
  const taken = JSON.parse(readFileSync(new URL("shots/shots.json", import.meta.url)));
  for (const [id, m] of all().models) if (m.kind !== "clips") {
    assert.equal(taken[id], identity(file(id)).slice(0, 16), `${id}: run shots.py`);
    assert.ok(existsSync(new URL(`shots/${id}.webp`, import.meta.url)), `${id}: run shots.py`);
  }
});

test("the page lists every prop", async () => {
  const { shelves } = await import("../ground/props/enhanced/index.js"), shown = new Set(shelves.flatMap(([, ids]) => ids)), { models } = all();
  assert.deepEqual([...models].filter(([id, m]) => m.kind === "prop" && !shown.has(id)).map(([id]) => id), []);
  assert.deepEqual([...shown].filter((id) => !models.has(id)), []);
});

test("every planter box stands as in its sprite", async () => {
  // The angle on the tile at which the foot of each box fits its sprite. A square looks the same after a quarter turn.
  const stands = { "06F177": 54, "30F113": 54, "06F182": 54, "30F119": 54, "06F179": 62, "30F116": 72 };
  const { default: families } = await import("../ground/props/plants.js"), { default: planters } = await import("../ground/props/enhanced/planters.js");
  const { readModel } = await import("../ground/library.js"), { tags } = families.find((f) => f.name === planters.name);
  assert.deepEqual(Object.keys(planters.models).sort(), Object.keys(tags).sort());
  for (const [tag, id] of Object.entries(planters.models)) {
    const glb = file(id), { faces } = readModel(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length));
    const points = faces.flatMap((f) => f.corners.map((c) => c.at)), floor = Math.min(...points.map((p) => p[2]));
    // The four posts reach the floor. Their outer corners are the farthest points there.
    const foot = points.filter((p) => p[2] < floor + 0.01).map(([x, y]) => [Math.hypot(x, y), Math.atan2(y, x) * 180 / Math.PI]);
    const reach = Math.max(...foot.map(([far]) => far)), corners = foot.filter(([far]) => far > reach - 0.02);
    for (const [, angle] of corners) {
      const off = (((angle - 45 + tags[tag].yaw - (stands[tag] ?? 0)) % 90) + 135) % 90 - 45;
      assert.ok(Math.abs(off) < 1, `${tag} ${id}: the box stands ${off.toFixed(1)} degrees off`);
    }
  }
});

test("the checklist agrees with the models", () => {
  const rows = JSON.parse(readFileSync(new URL("checklist.json", import.meta.url))), { models } = all();
  for (const [id, m] of models) if (!m.variantOf && !["clips", "prop"].includes(m.kind)) for (const key of m.covers) {
    const row = rows.find((r) => r.key === key);
    const looks = row?.looks ?? [row?.model];
    assert.ok(looks.includes(id), `${key}: run checklist.py again`);
    assert.ok(looks.length > 1 || row.state === m.status, `${key}: run checklist.py again`);
  }
  for (const r of rows) {
    for (const id of r.looks ?? [r.model ?? "megapol"]) assert.ok(models.has(id), r.key);
    assert.equal(Boolean(r.damaged), models.has(`${r.model}.damaged`), r.key);
  }
});

// What this measures: each engine the game allows in a drawn engine mount is
// put there, and every edge of the engine that passes through a face of the
// hull is counted when nothing of the hull lies between that crossing and an
// eye straight to the left, right, above or below. So it finds a hull that
// cuts through an engine in plain sight, as the Valkyrie's tail did.
// It does not prove that an engine is covered: one that touches no face of the
// hull, one that only a hull edge enters, and a cut that shows only from a
// slanted view all pass. A count is of crossings, not of holes or pixels.
// A mount in `hidden` is never fitted here, because no viewer draws its item;
// ground/units.test.mjs and the validator's rule for variants keep that so.
// Listed: mounts whose fitted engine is meant to stand in the open.
const CRADLE = { slot_00: { "SD Special": "rides in an open cradle on the roof, with a ring and a pipe through it" } };
const OPEN_MOUNTS = { "space-liner": CRADLE, "space-liner.damaged": CRADLE };
test("no hull cuts through an engine in a drawn mount where it shows from the side, above or below", () => {
  const kit = JSON.parse(readFileSync(new URL("../vehicles/loadouts.json", import.meta.url)));
  const named = new Map(JSON.parse(readFileSync(new URL("checklist.json", import.meta.url))).map((r) => [r.name, r.model]));
  const minus = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const move = (m, [x, y, z]) => [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
  // Sockets only turn and move, so the way back is the transpose.
  const back = (m, p) => { const d = minus(p, m.slice(12, 15)); return [0, 4, 8].map((c) => dot(m.slice(c, c + 3), d)); };
  const open = (id) => {
    const f = parse(file(id)), s = scene(f.json), faces = [];
    f.json.nodes.forEach((n, k) => {
      // The flame is light, not metal.
      if (n.mesh === undefined || !s.world[k] || /^flame/.test(n.name)) return;
      for (const p of f.json.meshes[n.mesh].primitives) {
        const at = read(f, p.attributes.POSITION).data, corners = read(f, p.indices).data, point = (i) => move(s.world[k], at.subarray(i * 3, i * 3 + 3));
        for (let i = 0; i < corners.length; i += 3) faces.push([point(corners[i]), point(corners[i + 1]), point(corners[i + 2])]);
      }
    });
    return { info: info(f.json), faces, socket: (name) => s.world[s.names.get(name)] };
  };
  /** Where the segment from o to e passes through a face, from 0 to 1, or -1. */
  const pierce = (o, e, [a, b, c]) => {
    const d = minus(e, o), e1 = minus(b, a), e2 = minus(c, a), p = cross(d, e2), det = dot(e1, p);
    if (Math.abs(det) < 1e-12) return -1;
    const s = minus(o, a), u = dot(s, p) / det, q = cross(s, e1), v = dot(d, q) / det, t = dot(e2, q) / det;
    return u >= 0 && v >= 0 && u + v <= 1 && t > 0 && t < 1 ? t : -1;
  };
  /** The faces of a hull by the cells of half a unit that they touch. */
  const sort = (faces) => {
    const cells = new Map(), cell = (v) => Math.floor(v * 2), span = (lo, hi, each) => {
      for (let x = cell(lo[0]); x <= cell(hi[0]); x++) for (let y = cell(lo[1]); y <= cell(hi[1]); y++) for (let z = cell(lo[2]); z <= cell(hi[2]); z++) each(`${x},${y},${z}`);
    };
    const box = (points) => [0, 1].map((top) => [0, 1, 2].map((k) => Math[top ? "max" : "min"](...points.map((p) => p[k]))));
    faces.forEach((f) => span(...box(f), (key) => cells.get(key)?.push(f) ?? cells.set(key, [f])));
    return (o, e) => { const near = new Set(); span(...box([o, e]), (key) => cells.get(key)?.forEach((f) => near.add(f))); return [...near]; };
  };
  const shown = [];
  // The damaged hull is drawn in the game below half health, with the same equipment.
  const hulls = Object.entries(kit.vehicles).flatMap(([name, craft]) => [named.get(name), `${named.get(name)}.damaged`].filter((id) => id && existsSync(new URL(`glb/${id}.glb`, import.meta.url))).map((id) => [id === named.get(name) ? name : `damaged ${name}`, craft, id]));
  assert.ok(hulls.some(([, , id]) => id.endsWith(".damaged")));
  for (const [name, craft, id] of hulls) {
    const hull = open(id);
    const mounts = craft.slots.map(([type, , , w, h, fitted], i) => ({ type, w, h, fitted, slot: `slot_${String(i).padStart(2, "0")}` }))
      .filter((m) => m.type === "engine" && hull?.info.slots?.[m.slot] && !hull.info.hidden?.includes(m.slot));
    if (!mounts.length) continue;
    const near = sort(hull.faces), size = Math.max(...hull.faces.flat(2).map(Math.abs)) * 3;
    for (const { slot, w, h, fitted } of mounts) {
      // Only X-COM's craft can be refitted. The others keep what they were built with.
      const fits = craft.refit ? Object.keys(kit.items).filter((n) => { const [type, where, iw, ih] = kit.items[n]; return type === "engine" && where !== (craft.ground ? "air" : "ground") && iw <= w && ih <= h; }) : [fitted];
      for (const item of fits) {
        if (OPEN_MOUNTS[id]?.[slot]?.[item]) continue;
        const engine = open(named.get(item)), to = (p) => move(hull.socket(slot), back(engine.socket("mount"), p));
        let cuts = 0;
        for (const face of engine.faces.map((f) => f.map(to))) for (let k = 0; k < 3; k++) {
          const o = face[k], e = face[(k + 1) % 3];
          for (const f of near(o, e)) {
            const t = pierce(o, e, f);
            if (t < 0) continue;
            const at = o.map((v, i) => v + (e[i] - v) * t);
            // Library axes: Z runs along the craft, so these four look across it.
            if ([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]].some((d) => { const from = at.map((v, i) => v + d[i] * 0.02), far = at.map((v, i) => v + d[i] * size); return near(from, far).every((g) => pierce(from, far, g) < 0); })) cuts++;
          }
        }
        if (cuts) shown.push(`${item} in the ${name}: the hull cuts it in ${cuts} places that show`);
      }
    }
  }
  assert.deepEqual(shown, []);
});

/** The triangles of a model's full level in its own axes, without glass. */
const solid = (id) => {
  const f = parse(file(id)), s = scene(f.json), faces = [];
  const move = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
  f.json.nodes.forEach((n, k) => {
    if (n.mesh === undefined || !s.world[k]) return;
    for (const p of f.json.meshes[n.mesh].primitives) {
      if (f.json.materials[p.material].alphaMode === "BLEND") continue;
      const at = read(f, p.attributes.POSITION).data, corners = read(f, p.indices).data, point = (i) => move(s.world[k], at[i * 3], at[i * 3 + 1], at[i * 3 + 2]);
      for (let i = 0; i < corners.length; i += 3) faces.push([point(corners[i]), point(corners[i + 1]), point(corners[i + 2])]);
    }
  });
  return faces;
};
/** Square units of faces seen from behind by an eye far away at this yaw and
 *  pitch in degrees, where no face seen from the front lies before them. The
 *  model is drawn at `fine` samples to a unit; a back within `thin` units of a
 *  front is the other side of a plate, not a hole. */
const insideSeen = (faces, yaw, pitch, fine = 16, thin = 0.03) => {
  const turn = yaw * Math.PI / 180, tilt = pitch * Math.PI / 180, cy = Math.cos(turn), sy = Math.sin(turn), cp = Math.cos(tilt), sp = Math.sin(tilt), eye = [sy * cp, sp, cy * cp], right = [cy, 0, -sy], up = [-sy * sp, cp, -cy * sp];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], flat = faces.map((t) => t.map((p) => [dot(p, right) * fine, dot(p, up) * fine, dot(p, eye)]));
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const t of flat) for (const [x, y] of t) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  x0 = Math.floor(x0) - 1; y0 = Math.floor(y0) - 1;
  const w = Math.ceil(x1) - x0 + 2, h = Math.ceil(y1) - y0 + 2, front = new Float32Array(w * h).fill(-Infinity), back = new Float32Array(w * h).fill(-Infinity);
  for (const [a, b, c] of flat) {
    // Counter-clockwise towards the eye is the outside of a face.
    const area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]), near = area > 0 ? front : back;
    if (Math.abs(area) < 1e-9) continue;
    const span = (k, low, size) => [Math.max(0, Math.ceil(Math.min(a[k], b[k], c[k]) - low - 0.5)), Math.min(size - 1, Math.floor(Math.max(a[k], b[k], c[k]) - low - 0.5))];
    const [xa, xb] = span(0, x0, w), [ya, yb] = span(1, y0, h);
    for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) {
      const px = x + x0 + 0.5, py = y + y0 + 0.5;
      const u = ((b[0] - px) * (c[1] - py) - (c[0] - px) * (b[1] - py)) / area, v = ((c[0] - px) * (a[1] - py) - (a[0] - px) * (c[1] - py)) / area;
      if (u < 0 || v < 0 || u + v > 1) continue;
      const depth = u * a[2] + v * b[2] + (1 - u - v) * c[2];
      if (depth > near[y * w + x]) near[y * w + x] = depth;
    }
  }
  let shown = 0;
  for (let i = 0; i < w * h; i++) if (back[i] > front[i] + thin) shown++;
  return shown / (fine * fine);
};

// A hull is one skin, drawn from outside only. Where it is left open, the web
// viewers show a hole and the game, which draws both sides, the unlit inside.
// Each hull is looked at with no equipment, from above, below and eight sides
// at five heights. The limit is in square units of one view: a closed hull
// leaves under 0.04 where two skins pass through each other.
const HOLE = 0.05;
const LOOKS = [[0, 89], [0, -89], ...[60, 30, 0, -25, -60].flatMap((pitch) => [0, 45, 90, 135, 180, 225, 270, 315].map((yaw) => [yaw, pitch]))];
// Hulls that still show this much of their inside in their worst view, measured
// when the Hawk, the Griffon and the civilian car were closed (25.09, 2.13 and
// 0.08 before). None may get worse, and one that is closed must leave this list.
const UNSEALED = {
  "space-liner": 0.2, "space-liner.damaged": 0.2, "valkyrie-interceptor": 0.14, "valkyrie-interceptor.damaged": 0.14,
  "alien-battleship.damaged": 0.14, stormdog: 0.1,
};
test("an empty hull does not show its inside", () => {
  const open = [];
  for (const [id, { kind }] of all().models) {
    if (!["craft", "ufo"].includes(kind)) continue;
    const faces = solid(id), worst = LOOKS.map(([yaw, pitch]) => [insideSeen(faces, yaw, pitch), yaw, pitch]).sort((a, b) => b[0] - a[0])[0];
    const limit = UNSEALED[id] ?? HOLE;
    if (worst[0] > limit) open.push(`${id}: ${worst[0].toFixed(2)} square units of its inside show from yaw ${worst[1]}, pitch ${worst[2]}; limit ${limit}`);
    else if (id in UNSEALED && worst[0] <= HOLE) open.push(`${id}: closed now, take it out of UNSEALED`);
  }
  assert.deepEqual(open, []);
});

test("a weapon that says one hand holds it may leave out the point for the other", () => {
  assert.equal(broken("m4000", (j) => { node(j, "support").name = "rest"; info(j).hands = 1; }), "");
  assert.match(broken("m4000", (j) => { node(j, "muzzle").name = "barrel"; info(j).hands = 1; }), /no socket muzzle/);
});

// The checklist carries the game's own count of hands for each item.
test("a model has a point for the left hand when the game holds it in both, and only then if it says so", () => {
  const rows = JSON.parse(readFileSync(new URL("checklist.json", import.meta.url))), wrong = [];
  for (const [id, m] of all().models) {
    const mine = rows.filter((r) => r.model === id);
    if (m.space !== "ground" || !["weapon", "item"].includes(m.kind) || !mine.length) continue;
    const both = mine.some((r) => r.hands === 2), has = Boolean(node(parse(file(id)).json, "support"));
    if (both && !has) wrong.push(`${id}: held in both hands, but has no support point`);
    if (m.hands !== undefined && m.hands !== (both ? 2 : 1)) wrong.push(`${id}: says ${m.hands} hands, the game ${both ? 2 : 1}`);
    if (m.hands === 1 && has) wrong.push(`${id}: says one hand, but has a support point`);
  }
  assert.deepEqual(wrong, []);
});

// steady() sends the left hand to the support point of the weapon in every clip
// that uses both hands. A point that the arm cannot reach cleanly throws the
// elbow from one side to the other between two frames. Largest turn of the left
// upper arm in one frame at 60 a second; a hand reaching for a rifle turns it
// 16 degrees at most.
test("no weapon throws the left elbow about from one frame to the next", async (t) => {
  const { T, load, attach, play, steady } = await openStage(t), jumps = [];
  const weapons = listed("glb").filter((id) => { const json = parse(file(id)).json; return json.scenes[0].extras.openapoc.space === "ground" && node(json, "grip") && (node(json, "support") || node(json, "muzzle")); });
  assert.ok(weapons.length >= 19 && weapons.includes("mind-bender") && weapons.includes("forceweb"));
  for (const suit of ["xcom-disruptor", "marsec", "megapol"]) {
    const model = await load(suit), at = (name) => model.root.getObjectByName(name).getWorldPosition(new T.Vector3());
    for (const name of weapons) {
      const held = attach(model, "grip_r", await load(name), "grip");
      for (const { name: clip } of model.clips) {
        const duration = play(model, clip), frames = Math.max(2, Math.round(duration * 60));
        if (!model.twoHanded) continue;
        let last, worst = 0, where = 0;
        for (let i = 0; i <= frames; i++) {
          model.mixer.setTime((i / frames) * duration * 0.99999);
          steady(model);
          model.root.updateMatrixWorld(true);
          const arm = at("forearm_l").sub(at("upperarm_l")).normalize(), turn = last ? T.MathUtils.radToDeg(arm.angleTo(last)) : 0;
          if (turn > worst) [worst, where] = [turn, i];
          last = arm;
        }
        if (worst > 25) jumps.push(`${suit} ${clip} with ${name}: the left upper arm turns ${worst.toFixed(0)} degrees at frame ${where} of ${frames}`);
      }
      held.removeFromParent();
    }
  }
  assert.deepEqual(jumps, []);
});

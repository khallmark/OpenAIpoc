// node --test validate.test.mjs
// Each rule is proved by breaking a good model and expecting that one error.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { all, check, pack, parse, read, SPEC, together } from "./validate.mjs";

const file = (id) => readFileSync(new URL(`glb/${id}.glb`, import.meta.url));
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

test("packing and parsing keep a model valid", () => assert.equal(broken("lancer-7000", () => {}), ""));

const cases = [
  ["a wrong file name", "lancer-7000", () => {}, /does not match the file name/, "other"],
  ["an unknown slot", "lancer-7000", (j) => { j.materials[0].name = "lancer-7000.shiny"; }, /unknown slot shiny/],
  ["clay in a pilot", "lancer-7000", (j) => { j.materials[0].name = "lancer-7000.clay"; }, /clay is for blockouts/],
  ["double sided material", "lancer-7000", (j) => { j.materials[0].doubleSided = true; }, /single sided/],
  ["a missing normal map", "lancer-7000", (j) => { delete j.materials.find((m) => m.name.endsWith("plate")).normalTexture; }, /needs colour/],
  ["a forbidden extension", "lancer-7000", (j) => { j.extensionsUsed = ["KHR_draco_mesh_compression"]; }, /not allowed/],
  ["an external buffer", "lancer-7000", (j) => { j.buffers[0].uri = "x.bin"; }, /embedded buffer/],
  ["too many triangles", "megapol", (j) => { info(j).kind = "pod"; }, /triangles, limit/],
  ["a large texture", "megapol", (j) => { info(j).kind = "pod"; }, /1024 x 1024, limit 512/],
  ["no game entry", "m4000", (j) => { info(j).covers = []; }, /covers no game data/],
  ["a missing socket", "m4000", (j) => { node(j, "muzzle").name = "barrel"; }, /no socket muzzle/],
  ["a weapon that points backwards", "m4000", (j) => { node(j, "muzzle").translation[2] *= -1; }, /along \+Z/],
  ["a missing craft slot", "valkyrie-interceptor", (j) => { node(j, "slot_01").name = "slot_09"; }, /no socket slot_01/],
  ["a mirrored node", "sd-elite", (j) => { node(j, "booster_l").scale = [-1, 1, 1]; }, /scaled or mirrored/],
  ["a missing bone", "megapol", (j) => { node(j, "forearm_l").name = "elbow_l"; }, /no bone forearm_l/],
  ["a missing part", "megapol", (j) => { node(j, "helmet").name = "hat"; }, /no skinned part helmet/],
  ["a missing clip", "megapol", (j) => { j.animations.find((a) => a.name === "kneel").name = "sit"; }, /no clip kneel/],
  ["swapped hands", "megapol", (j) => { const l = node(j, "hand_l"), r = node(j, "hand_r"); l.name = "hand_r"; r.name = "hand_l"; }, /left hand belongs/],
  ["a name three.js would change", "sd-turbo", (j) => { node(j, "flame").name = "flame.001"; }, /would be changed/],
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

test("a damaged variant keeps the sockets of its base", () => {
  const a = check(file("valkyrie-interceptor"), "valkyrie-interceptor").info, b = check(file("valkyrie-interceptor.damaged"), "valkyrie-interceptor.damaged").info;
  b.socketsAt.slot_00[12] += 1;
  assert.match(together(new Map([["valkyrie-interceptor", a], ["b", b]])).join(), /slot_00 moved/);
});

test("repeated modules share one mesh", () => {
  const { json } = parse(file("heavy-weapons-control"));
  assert.equal(new Set(["module", "module_2", "module_3"].map((n) => node(json, n).mesh)).size, 1);
});

test("the checklist agrees with the models", () => {
  const rows = JSON.parse(readFileSync(new URL("checklist.json", import.meta.url))), { models } = all();
  for (const [id, m] of models) if (!m.variantOf) for (const key of m.covers) {
    const row = rows.find((r) => r.key === key);
    assert.equal(row?.model, id, `${key}: run checklist.py again`);
    assert.equal(row.state, m.status, `${key}: run checklist.py again`);
  }
  for (const r of rows) assert.ok(!r.model || models.has(r.model), r.key);
  assert.ok(Object.keys(SPEC.budgets).length);
});

// One scene used by the preview page and by the capture tool, so what is
// checked against the sprites is exactly the exported GLB.
import * as T from "three";
import { GLTFLoader } from "./vendor/GLTFLoader.js";
import { RoomEnvironment } from "./vendor/RoomEnvironment.js";
import { choose } from "./tiers.js";

export { T };
const loader = new GLTFLoader();
const files = new Map(), sharedClips = new Map();
// People share one skeleton, so their clips live in one file.
const spec = fetch(new URL("spec.json", import.meta.url)).then((r) => r.json());

/** How strongly lit windows (`*.window.glow`) shine, from full day (0) to full
 *  night (1). Other lamps burn at all hours. */
export const windowLight = (night) => 0.05 + 0.95 * night;

export function createStage(canvas) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.toneMapping = T.NeutralToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene();
  const pmrem = new T.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.55;
  // The sprites are lit from the upper left, slightly in front.
  const key = new T.DirectionalLight(0xfff4e6, 2.6);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.normalBias = 0.05;
  const rim = new T.DirectionalLight(0xa9c4ff, 0.7);
  scene.add(key, key.target, rim, rim.target);
  const pivot = new T.Group();
  scene.add(pivot);

  function light(center, radius, yaw = 0) {
    const at = (x, y, z) => new T.Vector3(x, y, z).applyAxisAngle(new T.Vector3(0, 1, 0), yaw).multiplyScalar(radius).add(center);
    key.position.copy(at(-1.6, 2.2, 1.7));
    rim.position.copy(at(1.5, 1.2, -1.8));
    key.target.position.copy(center);
    rim.target.position.copy(center);
    Object.assign(key.shadow.camera, { left: -radius * 1.2, right: radius * 1.2, top: radius * 1.2, bottom: -radius * 1.2, near: 0.1, far: radius * 6 });
    key.shadow.camera.updateProjectionMatrix();
  }
  const [keys, rims] = [[0xfff4e6, 0x9db8f0], [0xa9c4ff, 0x6f8fd0]].map(([a, b]) => [a, b].map((c) => new T.Color(c)));
  /** Dim the scene from day (0) to night (1) and light the windows. */
  function hour(night) {
    const mix = (day, dark) => day + (dark - day) * night;
    scene.environmentIntensity = mix(0.55, 0.24);
    key.intensity = mix(2.6, 0.9);
    key.color.lerpColors(...keys, night);
    rim.intensity = mix(0.7, 0.5);
    rim.color.lerpColors(...rims, night);
    pivot.traverse((o) => { if (o.material?.userData.window) o.material.emissiveIntensity = o.material.userData.window * windowLight(night); });
  }
  return { renderer, scene, pivot, light, hour };
}

export { open as openGLB };
async function open(id, base) {
  // Keep the files, not the decoded textures: each caller changes its copy.
  const url = `${base}${id}.glb`;
  if (!files.has(url)) files.set(url, fetch(url).then((r) => { if (!r.ok) throw Error(`${id}: ${r.status}`); return r.arrayBuffer(); }));
  const buffer = await files.get(url).catch((error) => { files.delete(url); throw error; });
  return loader.parseAsync(buffer, base);
}

/** A suit cut to one body has only its new undersuit's pictures. The others
 *  are those of the suit it was cut from, so ten bodies do not store them ten times. */
async function lend(scene, suit, base) {
  const own = new Map(), stem = (name, id) => name.slice(id.length + 1);
  (await open(suit, base)).scene.traverse((o) => { if (o.isMesh) own.set(stem(o.material.name, suit), o.material); });
  scene.traverse((o) => {
    const from = o.isMesh && !o.material.map && own.get(stem(o.material.name, scene.userData.openapoc.id));
    if (from?.map) o.material = Object.assign(from.clone(), { name: o.material.name });
  });
}

export async function load(id, base = "glb/") {
  const gltf = await open(id, base), info = gltf.scene.userData.openapoc;
  if (info.wears) await lend(gltf.scene, info.wears, base.replace("humans/glb/", "glb/"));
  // A person with a body of their own also has clips solved for it.
  const shared = info.body ? `${info.body}.clips` : (await spec).clipFiles[info.rig];
  // Earlier versions in first/ play the clips of today, which are only in glb/.
  if (shared && !sharedClips.has(shared)) sharedClips.set(shared, open(shared, base.replace("first/", "glb/")).then((g) => g.animations));
  let clips = shared ? await sharedClips.get(shared).catch((error) => { sharedClips.delete(shared); throw error; }) : gltf.animations;
  // A skirt brings its own motion for each shared clip. With a weapon in hand
  // it moves as without one. A body unlike a human's replaces a few turns.
  if (shared && gltf.animations.length) {
    const cloth = new Map(gltf.animations.map((a) => [a.name, a.tracks]));
    clips = clips.map((c) => {
      const own = cloth.get(c.name) ?? cloth.get(c.name.replace(/_(one|two)_handed$/, "")) ?? [], names = new Set(own.map((t) => t.name));
      return new T.AnimationClip(c.name, c.duration, [...c.tracks.filter((t) => !names.has(t.name)), ...own]);
    });
  }
  gltf.scene.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = o.receiveShadow = !o.material.transparent;
      o.frustumCulled = false;
      const m = o.material;
      if (m.name.endsWith(".window.glow") && !m.userData.window) {
        m.userData.window = m.emissiveIntensity;
        m.emissiveIntensity *= windowLight(0);
      }
    }
  });
  await simpler(gltf, info);
  const mixer = new T.AnimationMixer(gltf.scene);
  return { id, root: gltf.scene, clips, mixer, info, upper: new Set((await spec).upper[info.rig]) };
}

const skinned = (node) => (node.isSkinnedMesh ? [node] : node.children.filter((c) => c.isSkinnedMesh));

// The simpler levels inside the file; see levels.py. Each has fewer triangles
// over the vertices of the full model, so only their indices are read here.
async function simpler({ scene, parser }, { id, levels }) {
  // An earlier version in first/ has none and is always drawn in full.
  if (!levels?.errors.length) return;
  const { nodes, meshes } = parser.json, found = [];
  // three.js renames a node that is called like its scene, so go by the file's
  // own numbers. A node of several materials holds one mesh for each.
  scene.traverse((o) => {
    const own = parser.associations.get(o) ?? {};
    if (own.nodes === undefined) return;
    for (const mesh of own.primitives === undefined ? o.children : [o]) {
      const part = parser.associations.get(mesh);
      if (part?.primitives !== undefined && (mesh === o || part.nodes === undefined)) found.push([mesh, nodes[own.nodes], part.primitives]);
    }
  });
  // The parts of one file change level together, so they share its errors.
  const errors = [0, ...levels.errors];
  await Promise.all(found.map(async ([mesh, node, k]) => {
    const { POSITION } = meshes[node.mesh].primitives[k].attributes, ids = node.extensions?.MSFT_lod.ids;
    const steps = await Promise.all((ids ?? levels.errors).map(async (step) => {
      if (!ids) return mesh.geometry; // A node without levels never changes.
      const less = new T.BufferGeometry(), part = meshes[nodes[step].mesh].primitives.find((p) => p.attributes.POSITION === POSITION);
      Object.assign(less.attributes, mesh.geometry.attributes);
      // A level may not need a material at all.
      return less.setIndex(part ? await parser.getDependency("accessor", part.indices) : []);
    }));
    if (steps.length !== levels.errors.length) throw Error(`${id}: ${node.name} has ${steps.length} levels of ${levels.errors.length}`);
    mesh.geometry.levels = Object.assign([mesh.geometry, ...steps], { errors });
  }));
}

/** Show another level of detail: 0 is the closest. */
export function detail(root, level) {
  root.traverse((o) => { const all = o.geometry?.levels; if (all) (o.geometry = all[Math.min(level, all.length - 1)]).levels = all; });
}

/** Show what a view needs at this many device pixels per unit; see tiers.js. */
export function adapt(root, scale) {
  root.traverse((o) => {
    const all = o.geometry?.levels;
    if (!all?.errors) return;
    const level = (o.userData.level = choose(all.errors, scale, o.userData.level));
    o.geometry = all[Math.min(level, all.length - 1)];
    o.geometry.levels = all;
  });
}

/** Free a model's GPU memory once nothing shows it. */
export function release(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    for (const g of o.geometry.levels ?? [o.geometry]) g.dispose();
    for (const v of [...Object.values(o.material), ...(o.material.userData.twin?.made ?? [])]) if (v?.isTexture) { v.dispose(); v.source.data?.close?.(); }
    o.material.dispose();
  });
}

/** Start a clip. `over` names a second clip for the body above the hips, such
 *  as aiming while the legs run. Returns the first clip's duration. */
export function play(model, name, over) {
  model.mixer.stopAllAction();
  model.twoHanded = /two_handed|^(aim|fire|raise|lower)(?!.*one_handed)/.test(over || name);
  const find = (n) => T.AnimationClip.findByName(model.clips, n);
  const cut = (clip, high) => new T.AnimationClip(`${clip.name}|${high ? "upper" : "lower"}`, clip.duration, clip.tracks.filter((t) => model.upper.has(t.name.split(".")[0]) === high));
  const base = find(name), top = over && over !== name && model.upper.size && find(over);
  model.firing = null;
  if (!base) return 0;
  for (const clip of top ? [cut(base, false), cut(top, true)] : [base]) {
    const action = model.mixer.clipAction(clip).play();
    if (clip.name.startsWith("fire")) model.firing = action;
  }
  model.mixer.update(0);
  return base.duration;
}

export function pose(model, name, time = 0, over) {
  const duration = play(model, name, over);
  if (duration) model.mixer.setTime(time * duration);
  steady(model);
}

export const DEEP = 0.2; // Skin may press this far into the floor, as in floor_parts.py.

/** The skin of the left arm that is fixed to one bone and reaches more than
 *  0.6 units past the elbow: the Disruptor's fin and the rim of Marsec's upper
 *  arm. Each comes as 0 for the upper arm or 1 for the forearm, and the point
 *  in that bone's space. The shortest rim reaches 0.85 and everyone else's skin
 *  0.47 at most. A shorter edge would not be lifted; the test looks for that. */
function edges(root, upper, fore, hand) {
  return skinned(root.getObjectByName("left_arm") ?? root).flatMap((mesh) => {
    const shape = mesh.geometry.levels?.[0] ?? mesh.geometry, { position, skinIndex, skinWeight } = shape.attributes;
    return (shape.edges ??= [[upper, fore.position.clone().normalize(), fore.position.length()], [fore, hand.position.clone().normalize().negate(), 0]].flatMap(([node, along, end], joint) => {
      const bone = mesh.skeleton.bones.indexOf(node), toBone = new T.Matrix4().multiplyMatrices(mesh.skeleton.boneInverses[bone], mesh.bindMatrix), found = [];
      for (let i = 0; i < position.count; i++) {
        if (skinIndex.getX(i) !== bone || skinWeight.getX(i) < 0.99) continue;
        const p = new T.Vector3().fromBufferAttribute(position, i).applyMatrix4(toBone);
        if (p.dot(along) - end > 0.6) found.push([joint, p]);
      }
      return found;
    }));
  });
}

// The eight barrels advance one bore after the flash. The feed stays on the receiver.
export function indexBarrel(weapon, age) {
  const rotor = weapon.getObjectByName("rotor");
  if (rotor) rotor.rotation.z = Math.PI / 4 * T.MathUtils.smoothstep(age, 0.07, 0.22);
}

/** Bring the left hand to the support point of the weapon in the right hand.
 *  The clips place it for the M4000. Call after every step of the mixer. */
export function steady(model) {
  const right = model.twoHanded && model.root.getObjectByName("grip_r");
  if (right) indexBarrel(right, model.firing?.time ?? 0);
  const support = right && right.getObjectByName("support");
  if (!support) return;
  model.root.updateMatrixWorld(true);
  const [upper, fore, hand, grip] = ["upperarm_l", "forearm_l", "hand_l", "grip_l"].map((n) => model.root.getObjectByName(n));
  const at = (o) => o.getWorldPosition(new T.Vector3()), facing = hand.getWorldQuaternion(new T.Quaternion());
  const s = at(upper), e = at(fore), h = at(hand), goal = at(support).sub(at(grip)).add(h);
  const a = s.distanceTo(e), b = e.distanceTo(h), reach = goal.clone().sub(s), dir = reach.clone().normalize();
  const d = Math.min(reach.length(), (a + b) * 0.999), along = (a * a - b * b + d * d) / (2 * d);
  // Keep the elbow on the side where the clip has it.
  const out = e.clone().sub(s).projectOnPlane(dir).normalize();
  const elbow = s.clone().addScaledVector(dir, along).addScaledVector(out, Math.sqrt(Math.max(0, a * a - along * along)));
  const swing = (bone, from, to) => {
    const turn = new T.Quaternion().setFromUnitVectors(from.normalize(), to.normalize());
    face(bone, turn.multiply(bone.getWorldQuaternion(new T.Quaternion())));
  };
  const face = (bone, world) => {
    bone.quaternion.copy(bone.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(world));
    bone.updateMatrixWorld(true);
  };
  swing(upper, e.clone().sub(s), elbow.clone().sub(s));
  swing(fore, at(hand).sub(at(fore)), s.clone().addScaledVector(dir, d).sub(at(fore)));
  // Turn the arm about the line from shoulder to hand, no further than it takes
  // to bring its hard edges out of the floor. Each is out within `rest` of the
  // angle `top`, where it is highest.
  const floor = model.root.localToWorld(new T.Vector3(0, -DEEP, 0)).y - s.y;
  const limits = edges(model.root, upper, fore, hand).map(([joint, p]) => {
    const from = [upper, fore][joint].localToWorld(p.clone()).sub(s), side = from.clone().projectOnPlane(dir), turned = dir.clone().cross(side).y;
    return [Math.atan2(turned, side.y), Math.acos(T.MathUtils.clamp((floor - from.y + side.y) / Math.hypot(side.y, turned), -1, 1))];
  });
  const clear = (turn) => limits.every(([top, rest]) => Math.cos(turn - top) > Math.cos(rest) - 1e-6);
  if (!clear(0)) {
    // Outwards if that is under 50 degrees, as with every two-handed weapon: the
    // shortest way can change sides within a clip, and the elbow would jump.
    const turns = limits.flatMap(([top, rest]) => [top - rest, top + rest]).map((a) => Math.atan2(Math.sin(a), Math.cos(a))).filter(clear).sort((a, b) => Math.abs(a) - Math.abs(b));
    const turn = turns.find((a) => a > 0 && a < T.MathUtils.degToRad(50)) ?? turns[0] ?? 0;
    face(upper, new T.Quaternion().setFromAxisAngle(dir, turn).multiply(upper.getWorldQuaternion(new T.Quaternion())));
  }
  face(hand, facing);
}

// Attach another model at a named socket. The child's own socket (grip or
// mount) lands on the parent's.
export function attach(parent, socketName, child, childSocket) {
  const socket = parent.root.getObjectByName(socketName);
  if (!socket) throw Error(`${parent.id} has no socket ${socketName}`);
  child.root.updateMatrixWorld(true);
  const from = childSocket && child.root.getObjectByName(childSocket);
  const holder = new T.Group();
  if (from) holder.applyMatrix4(new T.Matrix4().copy(from.matrixWorld).premultiply(new T.Matrix4().copy(child.root.matrixWorld).invert()).invert());
  holder.add(child.root);
  socket.add(holder);
  return holder;
}

// Swap one armour part for the same part from another suit. Both files use
// the same skeleton, so the donor mesh binds to the wearer's bones.
export function wear(agent, donor, part) {
  if (agent.info.body !== donor.info.body) throw Error(`${donor.id} is not cut for the body of ${agent.id}`);
  const meshes = (m) => skinned(m.root.getObjectByName(part));
  const old = meshes(agent), next = meshes(donor);
  const parent = old[0].parent;
  const cloth = next[0].skeleton.bones.filter((b) => !agent.root.getObjectByName(b.name));
  if (cloth.length && donor.info.rig !== agent.info.rig) throw Error("Skeletons differ");
  // The bones of a skirt and their motion come along with its part.
  for (const b of cloth) agent.root.getObjectByName(b.parent.name).add(b.clone(false));
  if (cloth.length) agent.clips = donor.clips;
  const bones = next[0].skeleton.bones.map((b) => agent.root.getObjectByName(b.name));
  for (const m of next) {
    const copy = m.clone();
    copy.bind(new T.Skeleton(bones, m.skeleton.boneInverses), m.bindMatrix);
    copy.frustumCulled = false;
    parent.add(copy);
  }
  old.forEach((m) => m.removeFromParent());
}

export function bounds(root) {
  root.updateMatrixWorld(true);
  const box = new T.Box3(), p = new T.Vector3();
  root.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    const n = o.geometry.attributes.position.count;
    for (let i = 0; i < n; i += 3) box.expandByPoint(o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld));
  });
  return box;
}

export function camera(yaw, pitch, center, span, aspect = 1) {
  const c = new T.OrthographicCamera(-span * aspect, span * aspect, span, -span, -500, 1000);
  const d = new T.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  c.position.copy(center).addScaledVector(d, 200);
  if (pitch > 1.55) c.up.set(-Math.sin(yaw), 0, -Math.cos(yaw));
  c.lookAt(center);
  return c;
}

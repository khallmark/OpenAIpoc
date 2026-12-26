// Moving parts and light of vehicle equipment, for every viewer that shows it.
//
//   const createEffects = await openEffects();                     // once
//   const effects = createEffects(craft, [...fitted equipment]);
//   effects.pose(time, { throttle, burner, shot, active, hit });   // each frame
//
// Nothing is remembered between two calls: the same time and state always give
// the same frame, so a battle can be scrubbed and copies of one craft can take
// turns. A viewer that wants smooth changes eases the numbers it passes in.
// `throttle`, `burner`, `active` (shields and devices) and `hit` (a struck
// shield) run from 0 to 1. A viewer that knows where a shield was struck passes
// `strikes` instead of `hit`: [{ way, age, power }], a direction from the craft's
// middle in its own axes and the seconds since. `shot` is the seconds since the last shot, or a
// function that returns them for an equipment ID of the game data.
//
// Models need no clips. Nodes named `fan*` turn about their Z axis, `flame*`
// nodes grow and shrink, and the light of a `glow` material pulses. The rest is
// made here. The original art shows equipment at rest only, so most working
// looks are this project's own. Taken from the game: a cloaked craft is drawn
// at 95/255 opacity, 1.5 s after its last shot; a muzzle flashes in the colour
// of its shot; and shields are blue, like the one of the battlescape.
//
// ../fields.js describes shields and cloaks. Their light on the surroundings is
// `effects.auras(state)`: [{ at, color, power, radius }] in the craft's axes.
import { T, openGLB } from "./stage.js";
import { LOOKS, SEEN, shellGLSL, shellValues, fieldLight } from "../fields.js";

const CLOAK = { opacity: SEEN, delay: 1.5 };
// One turn a second. A fan has up to 22 equal blades, so at 60 frames a second it
// would seem to turn backwards from about 1.4 turns on.
const SPIN = 2 * Math.PI;
const FIRE = 0xff7208, JET = 0x58a8ff, POWDER = 0xffb050;
// The shots' trails in UFO2P.EXE, as battle.js lists them. Disruptors and alien
// bombs leave 9B628D, brightened here because light only adds.
const SHOTS = [[/disruptor|stasis/, 0xd788c4], [/bolter|lancer|laser|plasma/, 0xfcfcbc]];
// Weapons that launch something: a slower flash than a gun, and no recoil.
const LAUNCHERS = /missile|bomb|glm|multi-system/;
// What a device does to its craft, and the materials that light up while it
// works. Those have no lamps in the plates.
const DEVICES = {
  "small-disruption-shield": { look: "shield" },
  "large-disruption-shield": { look: "shield" },
  "cloaking-field": { look: "cloak", color: 0x20ff08, lit: ["crystal.claw"] },
  "teleporter": { look: "jump", color: 0x5affc0, lit: ["vein"] },
  "dimension-shifter": { look: "jump", color: 0xb060ff, lit: ["web.hide", "vein"] },
  "missile-evasion-matrix": { look: "waves", color: 0x40ffd0, lit: ["web.plate"] },
  "advanced-control-system": { look: "lamps", color: 0x4aa0ff, lit: ["label.paint"] },
  "light-weapons-control": { look: "sight", color: 0x4060ff, lit: ["label.paint"] },
  "medium-weapons-control": { look: "sight", color: 0x4060ff, lit: ["label.paint"] },
  "heavy-weapons-control": { look: "sight", color: 0x4060ff, lit: ["label.paint"] },
  "bio-transport-module": { look: "lamps", color: 0xdde8ff },
  "cargo-module": { look: "lamps", color: 0xffc070, lit: ["white.plate"] },
  "passenger-module": { look: "lamps", color: 0xffe0b0, lit: ["white.plate"] },
};
/** Model ids of everything that works from inside a craft. */
export const devices = Object.keys(DEVICES);
const JUMP = 4; // seconds from one jump to the next, while the device stays on

const clamp = (x) => Math.max(0, Math.min(1, x));
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// Uneven but repeatable, so that a capture can be made again.
const flicker = (t, k) => 0.5 + 0.25 * Math.sin(t * 37 + k * 2.1) + 0.15 * Math.sin(t * 61 + k * 4.7) + 0.1 * Math.sin(t * 97 + k);

/** A white picture whose opacity is shade(u, v), both from 0 to 1. */
function picture(width, height, shade) {
  const canvas = Object.assign(document.createElement("canvas"), { width, height }), c = canvas.getContext("2d");
  const image = c.createImageData(width, height);
  for (let y = 0, i = 0; y < height; y++) for (let x = 0; x < width; x++, i += 4) image.data.set([255, 255, 255, 255 * clamp(shade((x + 0.5) / width, (y + 0.5) / height))], i);
  c.putImageData(image, 0, 0);
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.flipY = false;
  map.wrapS = map.wrapT = T.ClampToEdgeWrapping;
  return map;
}
const PICTURES = {
  // Along v from the nozzle to the tip, narrowing, with a hot root.
  plume: () => picture(64, 128, (u, v) => {
    const wide = 0.42 * (1 - v) ** 0.6 * (0.72 + 0.28 * smooth(0, 0.18, v)) + 0.01, x = Math.abs(u - 0.5) / wide;
    return (1 - smooth(0.15, 1, x)) * (1 - v) ** 1.2 * smooth(0, 0.03, v);
  }),
  spot: () => picture(64, 64, (u, v) => (1 - smooth(0, 1, Math.hypot(u - 0.5, v - 0.5) * 2)) ** 1.5),
  ring: () => picture(128, 128, (u, v) => { const r = Math.hypot(u - 0.5, v - 0.5) * 2; return smooth(0.62, 0.92, r) * (1 - smooth(0.92, 1, r)); }),
};

/** Loads the shapes in effects.glb, then resolves to `createEffects`. They are
 *  `flame`, a jet from the origin along -Z; `flash`, crossed planes for a round
 *  light; `ring`, a flat square; and `shield`, a ball. All have a radius of one.
 *  With `lost`, a file that cannot be had is reported there, and craft keep
 *  their fans, glows and lamps. Without it, the promise rejects. */
export async function openEffects(lost) {
  const file = openGLB("effects", new URL("./", import.meta.url).href);
  const { scene } = await (lost ? file.catch((e) => { lost(e); return { scene: new T.Group() }; }) : file);
  const shapes = Object.fromEntries(scene.children.map((mesh) => [mesh.name, mesh.geometry]));
  return (model, fitted) => createEffects(shapes, model, fitted);
}
/** A shell of fields.js for three.js. live.js draws the same field itself, with
 *  the view bent behind it. The page's camera is flat, so all eyes look along -Z. */
const shellMaterial = () => new T.ShaderMaterial({
  name: "effect", glslVersion: T.GLSL3, transparent: true, depthWrite: false, side: T.DoubleSide,
  blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
  uniforms: Object.fromEntries(Object.entries(shellValues([], 1)).map(([name, value]) => [name, { value }])),
  vertexShader: "out vec3 ball, n; void main() { ball=position; n=normalMatrix*normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
  fragmentShader: `in vec3 ball, n; out vec4 result;\n${shellGLSL(1)}
  void main() {
    float wave, facing=normalize(n).z;
    vec4 light=fieldGlow(0,normalize(ball),facing,wave);
    light.rgb*=facing<0. ? .4 : 1.;
    result=vec4(light.rgb,min(1.,max(light.r,max(light.g,light.b)))*.5);
  }`,
});

function createEffects(shapes, model, fitted = []) {
  const root = model.root, items = [model, ...fitted].filter((m) => m.info.kind === "pod"), maps = {};
  root.updateMatrixWorld(true);
  const home = new T.Matrix4().copy(root.matrixWorld).invert();
  // Measured in the craft's own axes, however its parent is turned: its size,
  // and the outermost points, where lamps and the sight sit.
  const box = new T.Box3(), hull = new Set(), ends = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, 0, 1]].map((way) => ({ way: new T.Vector3(...way), far: -Infinity, at: new T.Vector3() })), p = new T.Vector3();
  root.traverse((o) => {
    if (!o.isMesh) return;
    hull.add(o.material);
    for (let i = 0; i < o.geometry.attributes.position.count; i++) {
      o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld).applyMatrix4(home);
      box.expandByPoint(p);
      for (const e of ends) if (p.dot(e.way) > e.far) { e.far = p.dot(e.way); e.at.copy(p); }
    }
  });
  const middle = box.getCenter(new T.Vector3()), half = box.getSize(new T.Vector3()).multiplyScalar(0.5);
  // Alien ships wear the aliens' own shields and cloaks.
  const side = model.info.kind === "ufo" ? "alien" : "xcom";
  const cover = half.clone().multiplyScalar(1.28).max(new T.Vector3(1, 1, 1).multiplyScalar(half.length() * 0.42));

  /** A piece of light. Its strength is set each step; at 0 it is not drawn. */
  function light(parent, shape, map, color) {
    const m = new T.MeshStandardMaterial({ name: "effect", color: 0, emissive: color, emissiveIntensity: 1, roughness: 1, metalness: 0, map: (maps[map] ??= PICTURES[map]()), transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide });
    const mesh = new T.Mesh(shape, m);
    mesh.frustumCulled = mesh.visible = false;
    if (shape) parent.add(mesh);
    mesh.show = (opacity, power = 1) => { mesh.visible = opacity > 0.004; m.opacity = clamp(opacity); m.emissiveIntensity = power; };
    return mesh;
  }
  /** A shield or the lens of a cloak, round the whole craft. */
  function shell(look, size) {
    const mesh = new T.Mesh(shapes.shield, shellMaterial());
    mesh.position.copy(middle);
    mesh.scale.copy(size);
    mesh.frustumCulled = mesh.visible = false;
    mesh.userData.field = { look, power: 0 };
    root.add(mesh);
    mesh.set = (state) => {
      Object.assign(mesh.userData.field, state);
      mesh.visible = state.power > 0.004;
      if (mesh.visible) for (const [name, value] of Object.entries(shellValues([mesh.userData.field], 1))) mesh.material.uniforms[name].value = value;
    };
    return mesh;
  }
  function lamp(parent, color, reach) {
    const l = new T.PointLight(color, 0, reach, 2);
    parent.add(l);
    return l;
  }

  const fans = [], jets = [], glows = [], halos = [], guns = [], working = [];
  /** A flame at `at` along -Z of its parent, for a nozzle of radius r. */
  function burn(parent, at, r, core) {
    const j = { r, core, hot: light(parent, shapes.flame, "plume", JET), fire: light(parent, shapes.flame, "plume", FIRE), rim: light(parent, shapes.flash, "spot", JET), lamp: lamp(parent, JET, r * 26) };
    for (const part of [j.hot, j.fire, j.rim]) part.position.copy(at);
    j.lamp.position.copy(at).z -= r * 3;
    jets.push(j);
  }
  for (const item of items) {
    const { id, fits } = item.info, own = [], shown = item === model || Boolean(item.root.parent);
    item.root.traverse((o) => { if (o.isMesh) own.push(o); });
    const lit = [...new Set(own.map((o) => o.material))].filter((m) => m.name.endsWith("glow"));
    const at = (name) => item.root.getObjectByName(name);
    // Named nodes only: three.js adds a child of its own for every material.
    const nodes = item.root.children, called = (what) => nodes.filter((o) => what.test(o.name));
    if (fits === "engine") {
      // A flame node keeps its shape and loses its place: it grows from its root.
      const flames = called(/^flame/);
      fans.push(...called(/^fan/));
      if (shown) for (const f of flames) {
        f.geometry.computeBoundingBox();
        const { max } = f.geometry.boundingBox;
        // The soft flame starts at the mouth of the nozzle, a little inside.
        burn(f.parent, f.position.clone().add(new T.Vector3(0, 0, max.z * 1.3)), max.x * 1.3, { node: f, root: max.z, from: f.position.z });
      } else if (root.getObjectByName("exhaust")) {
        // The hull hides this engine; its fire leaves by the craft's nozzle.
        const out = root.getObjectByName("exhaust"), r = Math.max(...flames.map((f) => (f.geometry.computeBoundingBox(), f.geometry.boundingBox.max.x))) * 1.3;
        burn(root, out.getWorldPosition(new T.Vector3()).applyMatrix4(home), r);
      }
      for (const m of lit) glows.push({ m, rest: m.emissiveIntensity, drive: true });
    } else if (fits === "weapon") {
      const color = lit[0]?.emissive.getHex() ?? POWDER, spark = SHOTS.find(([name]) => name.test(id))?.[1] ?? POWDER, launcher = LAUNCHERS.test(id), beam = lit.length > 0;
      const gun = item.info.covers[0];
      for (const m of lit) glows.push({ m, rest: m.emissiveIntensity, gun });
      // The fibres of a disruptor carry the light of the core they grow on.
      for (const m of new Set(own.map((o) => o.material))) if (m.name === `${id}.shag.hide`) {
        m.emissive.setHex(color);
        glows.push({ m, rest: 0.55, gun });
      }
      if (!shown) continue;
      for (const o of own.filter((o) => lit.includes(o.material))) {
        o.geometry.computeBoundingSphere();
        const { center, radius } = o.geometry.boundingSphere, halo = light(o, shapes.flash, "spot", color);
        halo.position.copy(center);
        halo.scale.setScalar(Math.max(0.3, radius * 1.5));
        halos.push({ halo, gun });
      }
      // Twin guns share one muzzle point between their barrels.
      const barrels = called(/^(tube|gun)_/), tip = at("muzzle");
      const across = barrels.length ? barrels.map((o) => o.position.x) : [tip.position.x];
      const moving = launcher || beam ? [] : nodes.filter((o) => o.name === "gun" || o.name === "rotor" || (o.name === id && called(/^saddle$/).length));
      const size = 0.5 + 0.055 * Math.abs(tip.position.z) + (launcher ? 0.25 : 0);
      const flashes = across.map((x) => {
        const f = { ball: light(tip.parent, shapes.flash, "spot", spark), jet: light(tip.parent, shapes.flame, "plume", spark) };
        for (const part of Object.values(f)) part.position.set(x, tip.position.y, tip.position.z);
        f.jet.rotation.y = Math.PI; // forwards
        return f;
      });
      const l = lamp(tip.parent, spark, size * 16);
      l.position.copy(tip.position).z += size;
      guns.push({ covers: gun, size, launcher, beam, flashes, lamp: l, tip, root: item.root, recoil: moving.map((node) => ({ node, from: node.position.clone() })) });
    } else {
      const d = DEVICES[id];
      if (!d) continue;
      for (const m of lit) glows.push({ m, rest: m.emissiveIntensity, device: true });
      for (const m of new Set(own.map((o) => o.material))) if (d.lit?.some((n) => m.name === `${id}.${n}`)) {
        m.emissive.setHex(d.color);
        glows.push({ m, rest: 0, device: true, power: /lamps|sight/.test(d.look) ? 1.6 : 0.5 });
      }
      const parts = { ...d, item };
      if (d.look === "shield") {
        parts.shell = shell(LOOKS.shield[side], cover);
        // The latest blow lights the hull from where it lands.
        parts.lamp = lamp(root, new T.Color(...LOOKS.shield[side].color), half.length() * 5);
      } else if (d.look === "cloak") {
        parts.shell = shell(LOOKS.cloak[side], cover);
      } else if (d.look === "jump") {
        parts.star = light(root, shapes.flash, "spot", d.color);
        parts.ring = light(root, shapes.ring, "ring", d.color);
        for (const p of [parts.star, parts.ring]) p.position.copy(middle);
      } else if (d.look === "waves") {
        parts.rings = [0, 1, 2].map(() => light(root, shapes.ring, "ring", d.color));
        for (const p of parts.rings) p.position.copy(middle);
      } else if (d.look === "lamps") {
        parts.lamps = ends.slice(0, 3).map((e) => light(root, shapes.flash, "spot", d.color));
        parts.lamps.forEach((l, k) => { l.position.copy(ends[k].at); l.scale.setScalar(0.35 + half.length() * 0.07); });
      } else if (d.look === "sight") {
        parts.sight = light(root, shapes.flame, "plume", d.color);
        parts.sight.position.copy(ends[3].at);
        parts.dot = light(root, shapes.flash, "spot", d.color);
        parts.dot.position.copy(ends[3].at);
      }
      parts.size = half.length();
      working.push(parts);
    }
  }
  const solid = new Map([...hull].map((m) => [m, { opacity: m.opacity, transparent: m.transparent, depthWrite: m.depthWrite, dull: m.emissive.getHex() === 0 }]));

  // Every weapon counts for the cloak, also one that the hull hides.
  const covers = new Set(items.filter((m) => m.info.fits === "weapon").map((m) => m.info.covers[0])), cloaked = working.some((d) => d.look === "cloak");
  const cloak = { look: LOOKS.cloak[side], veil: 0, time: 0, size: half.length() };
  const sinceShot = (shot) => (id) => (typeof shot === "function" ? shot(id) : shot);
  const veiled = (since, power) => (cloaked ? power * smooth(CLOAK.delay, CLOAK.delay + 0.9, Math.min(Infinity, ...[...covers].map(since))) : 0);
  // Without the place of a blow, it lands on the nose. The shell is longer than
  // it is high, so turn a direction into one of its ball.
  const blows = ({ hit = 0, strikes = hit > 0.02 ? [{ way: [0, 0.2, 0.98], age: 0.25 * (1 - hit), power: hit }] : [] }) =>
    strikes.map((s) => ({ ...s, way: new T.Vector3(...s.way).divide(cover).normalize().toArray() }));
  /** What its shields and cloak throw on the world, for the same state as pose(). */
  function auras(state = {}) {
    const power = Number(state.active ?? 1), out = [], size = half.length();
    for (const d of working) {
      if (d.look === "shield") {
        const { rest, blows: struck } = fieldLight({ look: LOOKS.shield[side], power, hits: blows(state) });
        out.push({ at: middle.toArray(), color: rest.color, power: rest.power * 1.5, radius: size * 6 });
        for (const b of struck) out.push({ at: b.way.map((v, i) => middle.getComponent(i) + v * cover.getComponent(i) * 1.1), color: b.color, power: b.power, radius: size * 7 });
      }
      if (d.look === "cloak") {
        const v = veiled(sinceShot(state.shot ?? Infinity), power);
        out.push({ at: middle.toArray(), color: LOOKS.cloak[side].color, power: 5 * v * (1 - v), radius: size * 6 });
      }
    }
    return out.filter((a) => a.power > 0.01);
  }
  // A large turret pitches on the gun's trunnion; a one-piece turret only turns.
  function aim(way) {
    for (const gun of guns) {
      const target = gun.root.parent.worldToLocal(new T.Vector3(...way).applyMatrix4(root.matrixWorld));
      gun.root.rotation.y = Math.atan2(target.x, target.z);
      const barrel = gun.tip.parent;
      if (barrel.name === "gun") {
        target.applyQuaternion(gun.root.quaternion.clone().invert());
        const pivot = gun.recoil.find(r => r.node === barrel)?.from ?? barrel.position;
        target.sub(pivot);
        barrel.rotation.x = -Math.atan2(target.y, Math.hypot(target.x, target.z));
      }
    }
  }
  function kick(gun, age) {
    const back = age < 0.5 ? Math.min(age / 0.03, 1) * (1 - smooth(0.05, 0.5, age)) * gun.size * 0.45 : 0;
    for (const { node, from } of gun.recoil) {
      // The six tubes turn together, independently of the fixed feed and sleeve.
      if (node.name === "rotor") node.rotation.z = Math.PI / 3 * smooth(0.12, 0.30, age);
      node.position.copy(from);
      node.translateZ(-back);
    }
    // On saddle-mounted guns the socket is a sibling, not a child of the barrel.
    if (gun.recoil.length && gun.tip.parent === gun.root) {
      for (const { ball, jet } of gun.flashes) ball.position.z = jet.position.z = gun.tip.position.z - back;
    }
  }
  function muzzle(id, index, age = 0) {
    const gun = guns.find(g => g.covers === id);
    if (!gun) return;
    kick(gun, age);
    const { ball } = gun.flashes[index % gun.flashes.length];
    return root.worldToLocal(gun.tip.parent.localToWorld(ball.position.clone())).toArray();
  }
  function pose(time, { throttle = 0.3, burner = 0, shot = Infinity, barrel, active = 1, hit = 0, strikes } = {}) {
    const since = sinceShot(shot), power = Number(active);
    throttle = Math.max(throttle, burner);
    // One speed for every throttle: an angle worked out from the time alone
    // would jump whenever the speed changed.
    const turn = (time * SPIN) % (2 * Math.PI);
    const veil = veiled(since, power);
    Object.assign(cloak, { veil, time });
    for (const f of fans) f.rotation.z = turn;
    jets.forEach(({ r, core, hot, fire, rim, lamp }, k) => {
      const wave = flicker(time, k), long = r * (2 + 11 * throttle - 5 * burner) * (0.9 + 0.2 * wave);
      if (core) {
        const s = Math.max(0.05, 0.75 * throttle * (0.9 + 0.2 * wave) + 0.45 * burner);
        core.node.visible = throttle > 0.12;
        core.node.scale.set(0.55 + 0.3 * throttle, 0.55 + 0.3 * throttle, s);
        core.node.position.z = core.from + core.root * (1 - s);
      }
      hot.scale.set(r * 1.7, r * 1.7, long);
      hot.show(0.25 + 0.65 * throttle - 0.35 * burner, 1.6 + 0.8 * throttle);
      fire.scale.set(r * (3.7 + 0.5 * wave), r * (3.7 + 0.5 * wave), r * (6 + 22 * burner) * (0.88 + 0.24 * wave));
      fire.show(burner * 0.8, 1.3);
      lamp.color.setHex(JET).lerp(new T.Color(FIRE), burner * 0.85);
      rim.scale.setScalar(r * (1.6 + 1.8 * burner));
      rim.material.emissive.copy(lamp.color);
      rim.show(0.15 + 0.3 * throttle + 0.25 * burner, 1.5);
      lamp.intensity = r * r * (10 + 50 * throttle + 170 * burner) * (0.8 + 0.4 * wave);
    });

    // Energy weapons breathe, dip as they discharge and gather again.
    const breath = 0.5 + 0.5 * Math.sin(time * 3.4) ** 3;
    const charge = (shot) => (0.12 + 1.15 * breath) * smooth(-0.25, 0.7, shot) + 2.5 * Math.exp(-shot * 9);
    for (const g of glows) {
      const shot = g.gun && since(g.gun);
      if (g.gun) g.m.emissiveIntensity = g.rest * charge(shot);
      else if (g.drive) g.m.emissiveIntensity = g.rest * (0.3 + 0.7 * throttle + 0.5 * burner);
      else g.m.emissiveIntensity = g.rest * (0.15 + power * (0.65 + 0.7 * breath)) + (g.power ?? 0) * power * (0.45 + 0.55 * breath);
    }
    for (const { halo, gun } of halos) halo.show(0.3 * charge(since(gun)), 1);
    for (const gun of guns) {
      const { covers, size, launcher, beam, flashes, lamp } = gun;
      const shot = since(covers), life = launcher ? 0.45 : beam ? 0.22 : 0.12, a = shot < life ? (1 - shot / life) ** 1.4 : 0;
      kick(gun, shot);
      const selected = barrel?.(covers) % flashes.length;
      for (const [i, { ball, jet }] of flashes.entries()) {
        const on = !barrel || i === selected ? a : 0;
        ball.scale.setScalar(size * (launcher ? 1.6 - 0.7 * a : 0.7 + 0.6 * a));
        ball.show(on, 1.3);
        jet.scale.set(size * 0.7, size * 0.7, size * (beam ? 7 : 3.2));
        jet.show(on, 1.3);
        if (on) lamp.position.copy(ball.position).z += size;
      }
      lamp.intensity = a * size * size * 90;
    }

    let hidden = 0, bright = 0, tint;
    for (const d of working) {
      if (d.look === "shield") {
        const hits = blows({ hit, strikes }), last = hits.reduce((a, b) => (a && a.age < b.age ? a : b), null);
        d.shell.set({ time, open: smooth(0, 0.9, power), power: Math.min(1, power * 2), hits });
        d.lamp.intensity = last ? (last.power ?? 1) * Math.exp(-last.age * 4) * d.size * d.size * 6 : 0;
        if (last) d.lamp.position.copy(middle).add(new T.Vector3(...last.way).multiply(cover).multiplyScalar(0.92));
      }
      // The lens shows while the cloak closes or opens, and is then as good as gone.
      if (d.look === "cloak") {
        d.shell.set({ time, open: smooth(0, 0.7, veil), power: 2.4 * veil * (1 - veil) });
        if (veil > 0 && veil < 1) [bright, tint] = [1.2 * veil * (1 - veil), new T.Color(...LOOKS.cloak[side].color).getHex()];
      }
      // Two short flashes, then dark, like the lamps of an aircraft.
      if (d.look === "lamps") for (const l of d.lamps) l.show(power * (0.12 + 0.88 * Math.max(...[0.1, 0.34].map((t) => Math.exp(-((((time + 1.1) % 1.5 - t) / 0.07) ** 2))))), 1.6);
      if (d.look === "sight") {
        // A thin beam that searches ahead of the nose.
        d.sight.rotation.set(0.10 * Math.sin(time * 1.7), Math.PI + 0.22 * Math.sin(time * 1.1), 0);
        d.sight.scale.set(0.12 + d.size * 0.02, 0.12 + d.size * 0.02, 2 + d.size * 2.2);
        d.sight.show(power * (0.55 + 0.25 * breath), 1.4);
        d.dot.scale.setScalar(0.3 + d.size * 0.06);
        d.dot.show(power * (0.4 + 0.4 * breath), 1.2);
      }
      if (d.look === "waves") d.rings.forEach((ring, k) => {
        const s = (time * 0.55 + k / 3) % 1;
        ring.scale.setScalar(d.size * (0.35 + 1.25 * s));
        ring.show(power * 0.55 * (1 - s) * smooth(0, 0.15, s), 1.2);
      });
      if (d.look === "jump") {
        // Gather light, vanish, and come back in a second flash.
        const s = time % JUMP, gone = smooth(2.35, 2.45, s) * (1 - smooth(3.0, 3.1, s));
        const flash = Math.exp(-(((s - 2.4) / 0.14) ** 2)) + 0.8 * Math.exp(-(((s - 3.05) / 0.12) ** 2)), gather = smooth(1.2, 2.3, s) * (1 - smooth(2.35, 2.5, s));
        bright = power * Math.max(0.5 * gather, 1.6 * flash);
        tint = d.color;
        d.star.scale.setScalar(d.size * (0.6 + 0.5 * flash));
        d.star.show(power * Math.max(0.2 * gather, 0.7 * flash), 0.8);
        d.ring.scale.setScalar(d.size * (s < 2.4 ? 1.7 - 1.4 * smooth(1.2, 2.4, s) : 0.4 + 1.6 * smooth(3.0, 3.6, s)));
        d.ring.show(power * (s < 2.4 ? 0.8 * smooth(1.2, 1.8, s) : 0.8 * smooth(3.0, 3.05, s) * (1 - smooth(3.1, 3.6, s))), 1.8);
        hidden = Math.max(hidden, gone * power);
      }
    }
    // Light up or fade the craft and what it carries, not the effects.
    const see = (1 - (1 - CLOAK.opacity) * veil) * (1 - hidden);
    for (const [m, was] of solid) {
      const thin = see < 0.995;
      if (m.transparent !== (thin || was.transparent)) { m.transparent = thin || was.transparent; m.needsUpdate = true; }
      m.opacity = was.opacity * see;
      if (was.dull) { if (tint) m.emissive.setHex(tint); m.emissiveIntensity = bright; }
      m.visible = see > 0.01; // else it would still hide what is behind it
      // A craft that jumps lets the flash inside it shine through.
      m.userData.fading = hidden > 0.01;
      m.depthWrite = was.depthWrite && !m.userData.fading;
    }
    if (hidden > 0.5) {
      for (const { core, hot, fire, rim } of jets) { if (core) core.node.visible = false; for (const p of [hot, fire, rim]) p.visible = false; }
      for (const { halo } of halos) halo.visible = false;
    }
  }
  pose(0);
  /** How far along a way from the craft, in its own axes, a shield stands. */
  const reach = (way) => 1 / new T.Vector3(...way).divide(cover).length();
  /** The shells that the last pose() shows: fields without a place, their middle and half their size. */
  const shells = () => working.filter((d) => d.shell?.visible).map((d) => ({ ...d.shell.userData.field, at: middle.toArray(), size: cover.toArray() }));
  return { pose, aim, muzzle, auras, shells, reach, cloak, has: { engine: jets.length > 0 || fans.length > 0, weapon: guns.length > 0, device: working.length > 0 } };
}

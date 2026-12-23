// The models the viewers draw today, at this library's scale, so each can be
// seen beside its replacement. Everything is drawn by the viewers' own code.
// Characters and vehicles need the built art described in README.md.
import { T, bounds, camera, openGLB } from "./stage.js";
import { createStudies } from "../characters/studies.js";
import { characterMaterial, paintedGeometry, sampleGrid } from "../characters/rig.js";
import { itemModel } from "../vehicles/equipment.js";
import { hullMaterial, spriteAtlas, loadHull, dollMap, placeModel } from "../vehicles/hull.js";
import { weapons } from "../ground/battle.js";
import { nearbyGLSL } from "../scene-light.js";

const at = (path) => new URL(`../${path}`, import.meta.url).href;
const get = async (path, as) => {
  const r = await fetch(at(path));
  if (!r.ok) throw Error(`${path} is missing. Build the old viewers' files first; see README.md.`);
  return r[as]();
};
const texture = (path) => new T.TextureLoader().loadAsync(at(path));
// Pixels per library unit, as in compare.py, and the city's sprite height per unit.
const CITY = Math.SQRT2, UNIT = CITY * 1.39, RISE = CITY * Math.cos(Math.PI / 6);
const CELL = 1.46; // one equipment cell, as in source/equipment_parts.py
const FLIGHT = { "alien-scout": "scout", "valkyrie-interceptor": "valk", "hawk-air-warrior": "hawk", hoverbike: "bike" };
const MODES = { finished: 0, clay: 1, wire: 2 };

// A build without the original art has no old hulls, which are painted with it.
export const hulls = await fetch(at("vehicles/data/catalog.json"), { method: "HEAD" }).then((r) => r.ok, () => false);

/** The old versions of a model: [{ label, load }]. `row` is its checklist row. */
export function oldVersions(row, info) {
  if (info.kind === "craft" || info.kind === "ufo") {
    // A saucer was carved from its one sprite as if that showed facing 0, a turn of 135 degrees.
    const turn = info.kind === "ufo" ? T.MathUtils.degToRad(135 - (info.facing ?? 31)) : 0;
    const carved = { label: "Vehicles viewer", load: (_, fitted) => vehicle(row.name, fitted, turn) };
    return [...(FLIGHT[info.id] ? [{ label: "City view", load: () => flight(FLIGHT[info.id]) }] : []), ...(hulls ? [carved] : [])];
  }
  if (info.kind === "pod") return !hulls ? [] : [{ label: "Vehicles viewer", load: () => pod(row.name) }];
  const art = info.art ?? (row.key === "CITY_OVERSPAWN" ? "over" : row.art ?? "");
  if (art.startsWith("item")) {
    const held = Object.values(weapons).some(({ icon }) => art === `item${icon}`);
    return held ? [{ label: "Ground viewer", load: () => weapon(art) }] : [];
  }
  const key = art.replace(/^(xcom\d)[a-e]$/, "$1").replace(/^(mwegg|chrys)$/, "$11");
  return key && ["agent", "alien", "turret"].includes(info.kind) ? [{ label: "Characters viewer", load: (renderer) => character(renderer, key) }] : [];
}

/** Stand an old model where the new one stands: same middle, same floor. */
export function align(old, box) {
  const was = bounds(old.scene), middle = was.getCenter(new T.Vector3()), size = was.getSize(new T.Vector3());
  old.size = size.divideScalar(old.scale);
  old.shift = box.getCenter(new T.Vector3()).sub(middle.divideScalar(old.scale));
  old.shift.y = box.min.y - was.min.y / old.scale;
}

/** Draw it with the camera of the new model. `cycle` is a point in the walk
 *  from 0 to 1, or null to stand still. */
export function drawOld(renderer, old, { yaw, pitch, center, span, aspect, cycle = null, surface = "finished" }) {
  const view = camera(yaw, pitch, center.clone().sub(old.shift).multiplyScalar(old.scale), span * old.scale, aspect);
  old.update(cycle, MODES[surface], view.getWorldDirection(new T.Vector3()).negate());
  const tone = renderer.toneMapping;
  renderer.toneMapping = T.NoToneMapping;
  renderer.render(old.scene, view);
  renderer.toneMapping = tone;
}

function free(scene) {
  scene.traverse((o) => { o.geometry?.dispose(); });
}

async function character(renderer, key) {
  const item = (await get("characters/catalog.json", "json")).find((c) => c.key === key);
  if (!item) throw Error(`The Characters viewer has no ${key}.`);
  const scale = item.group === "City" ? CITY : UNIT, clip = item.clip;
  if (/^xcom[234]$|^over$/.test(key) || (item.group === "Alien" && key !== "gun")) {
    const model = (await createStudies(renderer, [key]))[key];
    model.update(0, 0, 0, false);
    // The alien studies were built to fill a frame. Their sprite meshes have the real size.
    const drawn = item.group === "X-COM" ? 1 : bounds(model.scene).getSize(new T.Vector3()).length() / (await spriteSize(item));
    return { scale: scale * drawn, scene: model.scene, triangles: model.triangles, dispose: model.dispose,
      update: (cycle, mode) => model.update((cycle ?? 0) * 2 * Math.PI, cycle === null ? 0 : (clip?.swing ?? 0.44), mode, false) };
  }
  const [buffer, paint] = await Promise.all([get(`characters/${key}-painted.bin`, "arrayBuffer"), texture(`characters/${key}-painted.webp`)]);
  paint.flipY = false;
  const geometry = paintedGeometry(buffer), material = characterMaterial(), u = material.uniforms, { min, max } = geometry.boundingBox;
  u.painted.value = true;
  u.atlas.value = paint;
  u.floorY.value = min.y;
  u.height.value = max.y - min.y;
  u.gridScale.value = item.poses.Idle.size * 0.75;
  const scene = new T.Scene().add(new T.Mesh(geometry, material));
  return { scale, scene, triangles: geometry.index.count / 3, dispose() { free(scene); material.dispose(); paint.dispose(); },
    update(cycle, mode) {
      u.mode.value = mode;
      material.wireframe = mode === 2;
      u.rig.value = cycle === null || !clip ? 0 : clip.grid ? 2 : 1;
      u.phase.value = (cycle ?? 0) * 2 * Math.PI;
      u.swing.value = clip?.swing ?? 0;
      if (cycle !== null && clip?.grid) sampleGrid(clip.grid, cycle * clip.length, u.grid.value);
    } };
}

// Diagonal of the mesh carved from the standing sprites, in pixels. Its file is on
// Ground's grid, Z up, which the Characters viewer scales in the same way.
async function spriteSize({ poses: { Idle } }) {
  const points = new Float32Array(await get(`characters/${Idle.path}.bin`, "arrayBuffer"), 0, Idle.count * 3), box = new T.Box3(), p = new T.Vector3();
  for (let i = 0; i < points.length; i += 3) box.expandByPoint(p.fromArray(points, i));
  return box.getSize(p).multiply(new T.Vector3(CITY, CITY, 4 / Math.sqrt(3))).length();
}

// Vehicle parts are drawn with Z up and the nose along +Y.
function workshop(parts, { mirrored = false, rise = 1, turn = 0, look } = {}) {
  const scene = new T.Scene(), sun = new T.DirectionalLight(0xffffff, 1.6), fill = new T.DirectionalLight(0xbcd2ff, 0.5);
  const turned = new T.Group().add(...parts);
  const side = mirrored ? 1 : -1;
  turned.applyMatrix4(new T.Matrix4().set(side, 0, 0, 0, 0, 0, rise, 0, 0, 1, 0, 0, 0, 0, 0, 1).premultiply(new T.Matrix4().makeRotationY(turn)));
  sun.position.set(40, 80, 30);
  fill.position.set(-50, -20, -60);
  scene.add(new T.AmbientLight(0xffffff, 1.1), sun, fill, turned);
  const plain = [null, new T.MeshLambertMaterial({ color: 0xb8b4aa, side: T.DoubleSide }), new T.MeshBasicMaterial({ color: 0xb8b4aa, wireframe: true })];
  let triangles = 0;
  turned.traverse((o) => { if (o.isMesh) triangles += (o.geometry.index ?? o.geometry.attributes.position).count / 3; });
  return { scale: 1, scene, triangles, dispose: () => { free(scene); plain[1].dispose(); plain[2].dispose(); },
    update(cycle, mode, d) { scene.overrideMaterial = plain[mode]; d.applyAxisAngle(T.Object3D.DEFAULT_UP, -turn); look?.(new T.Vector3(side * d.x, d.z, d.y / rise).normalize()); } };
}

async function vehicle(name, fitted, turn) {
  const catalog = await get("vehicles/data/catalog.json", "json"), v = catalog.vehicles.find((c) => c.name === name);
  if (!v?.hull) throw Error(`The Vehicles viewer has no hull for ${name}.`);
  const material = hullMaterial(), image = (f) => Object.assign(new Image(), { src: at(`vehicles/data/${f}`) });
  const [{ geometry, paint }, ready] = await Promise.all([loadHull(v), spriteAtlas(v, material, image)]);
  ready();
  // The loader keeps every hull, so change and later free only a copy.
  const hull = new T.Mesh(geometry.clone().setAttribute("color", new T.BufferAttribute(paint, 3)), material), box = geometry.boundingBox, map = dollMap(v, box);
  const mounts = v.slots.flatMap((slot, i) => {
    const choice = fitted?.[i], item = choice === undefined ? catalog.items[slot.item] : catalog.items.find((x) => x.name === choice);
    return item?.size[0] ? [placeModel(hull, v, slot, item, map, box)] : [];
  });
  const made = workshop([hull, ...mounts], { rise: v.hull.zScale / RISE, turn, look: (d) => material.uniforms.view.value.copy(d) });
  return { ...made, dispose() { made.dispose(); material.userData.retire?.(); material.uniforms.atlas.value.dispose(); material.dispose(); } };
}

async function pod(name) {
  const item = (await get("vehicles/data/catalog.json", "json")).items.find((x) => x.name === name);
  if (!item) throw Error(`The Vehicles viewer has no ${name}.`);
  return workshop([itemModel(item, CELL)]);
}

// craft.js uploads its four hulls through a WebGL context. Give it one that
// only keeps the vertices, and draw them with its own fragment shader.
async function flight(name) {
  const source = await get("craft.js", "text");
  let fragment, vertices;
  const gl = new Proxy({}, { get: (_, k) => (k === "bufferData" ? (_, d) => { if (d instanceof Float32Array) vertices = d; } : () => ({})) });
  const fleet = new Function("gl", "link", "sunlight", "projection", "clamp", "nearbyGLSL", "haze", "nightHaze", `${source}\nreturn makeFleet();`)(gl, (_, f) => (fragment = f), "", "", T.MathUtils.clamp, nearbyGLSL,
    "dusk?vec3(.99,.66,.49):vec3(.77,.89,.96)", "vec3(.105,.17,.29)");
  const [first, count] = fleet[name], data = new T.InterleavedBuffer(vertices.slice(first * 7, (first + count) * 7), 7);
  const geometry = new T.BufferGeometry();
  geometry.setAttribute("position", new T.InterleavedBufferAttribute(data, 3, 0));
  geometry.setAttribute("finish", new T.InterleavedBufferAttribute(data, 1, 3));
  geometry.setAttribute("normal", new T.InterleavedBufferAttribute(data, 3, 4));
  const uniforms = { toward: { value: new T.Vector3() }, time: { value: 0 }, moonlight: { value: 0 }, dusk: { value: false }, studio: { value: true } };
  const material = new T.RawShaderMaterial({ glslVersion: T.GLSL3, side: T.DoubleSide, uniforms, fragmentShader: fragment.replace(/^#version.*\n/, ""),
    vertexShader: `in vec3 position,normal;
      in float finish;
      uniform mat4 modelViewMatrix,projectionMatrix;
      uniform vec3 toward;
      out vec3 p,n,eye,world;
      flat out int material;
      void main(){
        p=position;n=normal;world=p;eye=100.*toward;material=int(finish);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
      }` });
  const made = workshop([new T.Mesh(geometry, material)], { mirrored: true, look(d) { uniforms.toward.value.copy(d); uniforms.time.value = performance.now() / 1000; } });
  return { ...made, dispose() { made.dispose(); material.dispose(); } };
}

// The comparison keeps the original Ground lighting, including unlit tips.
async function weapon(art) {
  const { scene } = await openGLB("legacy-weapons", new URL("./", import.meta.url).href);
  const group = scene.getObjectByName(art);
  if (!group) throw Error(`No historical weapon for ${art}.`);
  group.traverse((part) => {
    if (part.isMesh && !part.material.isMeshBasicMaterial)
      part.material = new T.MeshLambertMaterial({ color: part.material.color });
  });
  return workshop([group]);
}

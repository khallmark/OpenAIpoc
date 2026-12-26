// The animation rigs have no skin. Finish the inverted moves against the
// actual meshes once at bake time, rather than skinning them on every draw.
import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { parse, read } from "./validate.mjs";

const three = new URL("../characters/three.module.min.js", import.meta.url).href, web = fetch;
registerHooks({ resolve: (name, context, next) => next(name === "three" ? three : name, context) });
Object.assign(globalThis, { self: globalThis, createImageBitmap: async () => ({}),
  fetch: async (url) => String(url).startsWith("blob:") ? web(url) : new Response(readFileSync(new URL(url, import.meta.url))) });
const { T, bounds, openGLB } = await import("./stage.js");
const folder = new URL("dances/", import.meta.url);
for (const file of readdirSync(folder).filter((f) => f.endsWith(".glb") && f !== "rigid.glb")) {
  const key = file.slice(0, -4), fitted = existsSync(new URL(`humans/glb/${key}.marsec.glb`, import.meta.url));
  const id = fitted ? `${key}.marsec` : key === "humanoid" ? "civilian-male" : key.replace(/^skirt-/, "");
  const { scene } = await openGLB(id, fitted ? "humans/glb/" : "glb/");
  const { animations } = await openGLB(key, folder.href);
  const clip = T.AnimationClip.findByName(animations, "power");
  const track = clip.tracks.find((t) => t.name === "root.position");
  if (!track || track.times.length <= 2) continue; // Anchored creatures.
  const mixer = new T.AnimationMixer(scene);
  mixer.clipAction(clip).play();
  const path = new URL(file, folder), bytes = readFileSync(path), glb = parse(bytes);
  const action = glb.json.animations.find((a) => a.name === "power");
  const channel = action.channels.find(({ target }) => target.path === "translation" && glb.json.nodes[target.node].name === "root");
  const output = action.samplers[channel.sampler].output, accessor = glb.json.accessors[output];
  const view = glb.json.bufferViews[accessor.bufferView];
  const start = bytes.length - glb.bin.length + (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0);
  const { data, count } = read(glb, output);
  if (count !== track.times.length || view.byteStride || accessor.componentType !== 5126) throw Error(`Unexpected root track: ${key}`);
  for (let i = 0; i < count; i++) {
    mixer.setTime(track.times[i]);
    bytes.writeFloatLE(data[3 * i + 1] - bounds(scene).min.y, start + i * 12 + 4);
  }
  writeFileSync(path, bytes);
}

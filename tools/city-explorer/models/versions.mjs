// The first finished version of every model, for the "New model" view of the
// preview page. Run `node versions.mjs` in a full clone after adding models: it
// reads Git history and writes versions.json. The files themselves stay in
// history. pages.mjs takes them from there, so nothing is stored twice.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const HERE = fileURLToPath(new URL(".", import.meta.url));
const git = (...args) => execFileSync("git", args, { cwd: HERE, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "pipe"] });

function open(glb) {
  const size = glb.readUInt32LE(12), json = JSON.parse(glb.subarray(20, 20 + size));
  // The full model alone: its simpler levels are no change of the model.
  const { levels } = json.scenes[0].extras.openapoc;
  if (levels) for (const [kind, count] of Object.entries(levels.own)) json[kind].length = count;
  for (const n of json.nodes) if (n.extensions?.MSFT_lod) delete n.extensions;
  return { json, bin: glb.subarray(28 + size) };
}

/** What a model draws, as two hashes: how it looks at rest, and how it moves. */
function drawn(glb) {
  const { json: g, bin } = open(glb), look = createHash("sha256"), motion = createHash("sha256");
  const view = (i) => { const v = g.bufferViews[i], at = v.byteOffset ?? 0; return bin.subarray(at, at + v.byteLength); };
  const add = (hash, i) => { const a = g.accessors[i]; hash.update(JSON.stringify([a.type, a.componentType, a.count])).update(view(a.bufferView)); };
  look.update(JSON.stringify([g.nodes, g.materials, g.textures]));
  for (const { primitives } of g.meshes ?? []) for (const p of primitives) {
    for (const i of [...Object.values(p.attributes), p.indices]) add(look, i);
    look.update(String(p.material));
  }
  for (const { bufferView } of g.images ?? []) look.update(view(bufferView));
  for (const { name, channels, samplers } of g.animations ?? []) {
    motion.update(JSON.stringify([name, channels]));
    for (const s of samplers) for (const i of [s.input, s.output]) add(motion, i);
  }
  return [look, motion].map((h) => h.digest("hex"));
}

/** What changed between two versions: "look", "motion" or "none". */
export function change(before, after) {
  const [a, b] = [drawn(before), drawn(after)];
  return a[0] !== b[0] ? "look" : a[1] !== b[1] ? "motion" : "none";
}

/** Read blobs of any past commit, also in the shallow clone of a CI job. */
export function history(blobs) {
  const missing = blobs.filter((b) => { try { git("cat-file", "-e", b); } catch { return true; } });
  if (missing.length) git("fetch", "--quiet", "--no-tags", "origin", ...missing);
  return (blob) => git("cat-file", "blob", blob);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (git("rev-parse", "--is-shallow-repository").toString().trim() === "true") throw Error("Fetch the whole history first: git fetch --unshallow");
  // A version already listed stays, even if its commit is later squashed away.
  const target = new URL("versions.json", import.meta.url), found = {};
  try { Object.assign(found, JSON.parse(readFileSync(target, "utf8"))); } catch (error) { if (error.code !== "ENOENT") throw error; }
  let commit, date;
  for (const line of git("log", "--reverse", "--format=%h %cs", "--raw", "--no-abbrev", "--no-renames", "--diff-filter=AM", "--", "glb").toString().split("\n")) {
    if (!line) continue;
    if (!line.startsWith(":")) { [commit, date] = line.split(" "); continue; }
    const [meta, path] = line.split("\t"), id = path.match(/([^/]+)\.glb$/)?.[1], blob = meta.split(" ")[3];
    if (!id || found[id]) continue;
    const { status, kind } = open(git("cat-file", "blob", blob)).json.scenes[0].extras.openapoc;
    if (kind !== "clips" && status !== "blockout") found[id] = { date, commit, blob };
  }
  const have = new Set(git("ls-files", "glb").toString().split("\n").map((f) => f.slice(4, -4)));
  const rows = Object.entries(found).filter(([id]) => have.has(id)).sort(([a], [b]) => (a < b ? -1 : 1));
  writeFileSync(target, `{\n${rows.map(([id, v]) => `${JSON.stringify(id)}: ${JSON.stringify(v)}`).join(",\n")}\n}\n`);
  console.log(`${rows.length} models`);
}

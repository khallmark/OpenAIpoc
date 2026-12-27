// A models.dat with just the two untextured impact meshes. Use their real
// triangles at every level without requiring the full battle pack or the CD.
import { readFileSync, writeFileSync } from "node:fs";
import { parse, read } from "../tools/city-explorer/models/validate.mjs";

const glb = parse(readFileSync(process.argv[2]));
const { nodes, meshes, scenes } = glb.json;
const vertices = [], indices = [], parts = [];
for (const id of scenes[0].nodes) {
  const node = nodes[id], base = vertices.length / 16;
  const { attributes } = meshes[node.mesh].primitives[0];
  const positions = read(glb, attributes.POSITION).data, normals = read(glb, attributes.NORMAL).data;
  for (let i = 0; i < positions.length; i += 3)
    vertices.push(...positions.slice(i, i + 3), ...normals.slice(i, i + 3), ...Array(10).fill(0));
  for (const [level, n] of [id, ...node.extensions.MSFT_lod.ids].entries()) {
    const faces = read(glb, meshes[nodes[n].mesh].primitives[0].indices).data;
    parts.push([node.name, level, 0, -1, indices.length, faces.length, 0, 1, 1, 1, 0, .4, 1, 1, 1, 1]);
    for (const index of faces) indices.push(base + index);
  }
}
const model = {
  kind: "prop", art: "", rig: "", hands: 1, clips: {}, covers: [], skins: [], parts,
  nodes: [[0, -1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1]], errors: scenes[0].extras.openapoc.levels.errors,
  vertices: [0, vertices.length / 16], indices: [vertices.length * 4, indices.length], pictures: [0, 0],
};
const header = Buffer.from(JSON.stringify({ format: 2, names: ["root"], clips: {}, models: { "battle-hits": model } }));
const bytes = a => Buffer.from(a.buffer);
writeFileSync(process.argv[3], Buffer.concat([bytes(Uint32Array.of(header.length)), header,
  bytes(Float32Array.from(vertices)), bytes(Uint32Array.from(indices))]));

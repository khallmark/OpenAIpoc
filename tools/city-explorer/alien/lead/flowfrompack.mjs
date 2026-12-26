// Recompute the lava flow from a packed scene and compare it with the one stored in it.
import {readFileSync} from 'node:fs'; import {gunzipSync} from 'node:zlib'; import {pathToFileURL} from 'node:url';
const [root,...files]=process.argv.slice(2);
const decode=Function(readFileSync(root+'/decode.js','utf8')+'\nreturn decodeScene;')();
const {lavaFlow}=await import(pathToFileURL(root+'/alien/flow.mjs'));
for(const f of files){const d=gunzipSync(readFileSync(f)),s=decode(d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength));
 console.log(f,s.surface.constructor.name,s.surface.length);
 for(const w of [4096]){const t=lavaFlow(s.instances,s.surface,w);console.log('width',w,'recomputed',t.length,'stored',s.flow.length,'same',t===s.flow);}}

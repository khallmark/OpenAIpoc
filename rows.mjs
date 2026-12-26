// rows.mjs [DIR]: rows of the shared paint sheet that each baked scene uses, of 4096.
import {readFileSync} from 'node:fs';import {gunzipSync} from 'node:zlib';
const d=process.argv[2]??'tools/city-explorer/scenes';
for(const n of [1,2,3,4,5,'alien']){try{const b=gunzipSync(readFileSync(`${d}/city-${n}.bin`));console.log(n,b.readUInt32LE(4)/4096,'rows, shapes',b.readUInt32LE(8))}catch(e){console.log(n,e.code)}}

// node open_maps.mjs OUT: the bare land that the viewer's five scenes carry
import {readFileSync,writeFileSync} from 'node:fs';import {gunzipSync} from 'node:zlib';
const dir='/home/user/workspace/repo/tools/city-explorer/';
const decode=Function(readFileSync(dir+'decode.js','utf8')+'\nreturn decodeScene;')();
writeFileSync(process.argv[2],Buffer.concat([1,2,3,4,5].map(i=>{const r=gunzipSync(readFileSync(`${dir}scenes/city-${i}.bin`));
 const {outside}=decode(r.buffer.slice(r.byteOffset,r.byteOffset+r.byteLength));console.log(i,outside.reduce((a,b)=>a+b,0),'open tiles');return Buffer.from(outside)})));

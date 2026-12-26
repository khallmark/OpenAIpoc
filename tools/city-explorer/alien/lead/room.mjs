import {readFileSync} from 'node:fs';import {gunzipSync} from 'node:zlib';
const b=gunzipSync(readFileSync(process.argv[2])),h=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+20));
const [,area,shapes,places]=h,len=new Uint32Array(b.buffer.slice(b.byteOffset+20,b.byteOffset+20+4*shapes));
console.log({sheetRows:area/4096,ofRows:4096,shapes,placements:places/6,vertices:len.reduce((a,v)=>a+v/7,0),raw:b.length});

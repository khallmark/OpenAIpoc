// spots.mjs VARIANT_CE MAP.bin PREFIX: where each model of a group stands, in viewer units (viewer / 32 + 20 = game tile).
import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';
const [,,ce,mapFile,prefix]=process.argv,at=f=>import(pathToFileURL(`${ce}/alien/${f}.mjs`));
const [{models},{painter,readMap},{terrain},{organisms}]=await Promise.all(['models','paint','terrain','organisms'].map(at));
const map=readMap(readFileSync(mapFile)),art=painter(map),piece=models(art),of=new Map(),named=n=>{const s=piece(n);of.set(s,n);return s},by={};
for(const p of [...terrain(map,art,named),...organisms(map,named)]){const n=of.get(p.shape);if(n?.startsWith(prefix))(by[n]??=[]).push([p.x,p.y,p.z,p.k])}
for(const [n,l] of Object.entries(by).sort())console.log(n,l.length,JSON.stringify(l.slice(0,10)));

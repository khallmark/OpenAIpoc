// How often the baker places each named model, by its own lookups.
import {readFileSync} from 'node:fs';
const r='/home/user/workspace/repo/tools/city-explorer/alien/';
const {painter,readMap}=await import(r+'paint.mjs'),{models}=await import(r+'models.mjs'),{organisms}=await import(r+'organisms.mjs'),{terrain}=await import(r+'terrain.mjs');
const map=readMap(readFileSync(r+'../build/alien/map.bin')),art=painter(map),get=models(art),names=new Map();
const piece=n=>{const s=get(n);names.set(s,n);return s};
const all=[...terrain(map,art,piece),...organisms(map,piece)],n={};let rock=0;
for(const p of all){const k=names.get(p.shape);if(!k)rock++;else n[k]=(n[k]??0)+1}
const fam={};
for(const [k,v] of Object.entries(n)){const f=k.split('/').slice(0,2).join('/');fam[f]=(fam[f]??0)+v}
console.log('rock tiles',rock,'\n',JSON.stringify(fam),'\nids used',new Set(map.layout).size-1);

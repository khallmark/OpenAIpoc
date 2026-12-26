import {readFileSync} from 'node:fs';
const r='/home/user/workspace/repo/tools/city-explorer/alien/',{painter,readMap}=await import(r+'paint.mjs'),{models}=await import(r+'models.mjs');
const {terrain}=await import(r+'terrain.mjs'),{organisms}=await import(r+'organisms.mjs');
const map=readMap(readFileSync(r+'../build/alien/map.bin')),art=painter(map),get=models(art),names=new Map(),piece=n=>{const s=get(n);names.set(s,n);return s};
const all=[...terrain(map,art,piece),...organisms(map,piece)],g={};
for(const s of new Set(all.map(p=>p.shape))){const k=(names.get(s)??'rock').split('/')[0],e=g[k]??={seen:new Set(),area:0},v=s.vertices;
 for(let i=0;i<v.length;i+=48){const u=[0,8,16,40].map(j=>v[i+j+4]),t=[0,8,16,40].map(j=>v[i+j+5]),l=Math.floor(Math.min(...u)),p=Math.floor(Math.min(...t)),w=Math.max(1,Math.ceil(Math.max(...u))-l),h=Math.max(1,Math.ceil(Math.max(...t))-p),key=[l,p,w,h].join();
  if(!e.seen.has(key)){e.seen.add(key);e.area+=(w+4)*2**Math.ceil(Math.log2(h+4))}}}
for(const [k,e] of Object.entries(g))console.log(k,(e.area/4096).toFixed(0),'rows');

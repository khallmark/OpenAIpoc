// tubecheck.mjs OLD_ALIEN NEW_ALIEN MAP : names, size, bounds and radius of each tube model, old and new.
import {readFileSync} from 'node:fs';import {resolve} from 'node:path';
const [o,n,m]=process.argv.slice(2).map(p=>resolve(p));
const load=async d=>{const {painter,readMap}=await import(d+'/paint.mjs'),{models}=await import(d+'/models.mjs');return models(painter(readMap(readFileSync(m))))};
const A=await load(o),B=await load(n);
for(const k of [50,51,52,53,54,55,56,57,58,61,'end']){
 const row=[A,B].map(g=>{const v=g('tube/'+k).vertices,lo=[9e9,9e9,9e9],hi=[-9e9,-9e9,-9e9];
  for(let i=0;i<v.length;i+=8)for(let a=0;a<3;a++){lo[a]=Math.min(lo[a],v[i+a]);hi[a]=Math.max(hi[a],v[i+a])}
  return {quads:v.length/48,lo:lo.map(x=>+x.toFixed(2)).join(),hi:hi.map(x=>+x.toFixed(2)).join()}});
 console.log(k,'old',JSON.stringify(row[0]),'new',JSON.stringify(row[1]));
}

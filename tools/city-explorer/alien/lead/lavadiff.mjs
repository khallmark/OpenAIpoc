import {readFileSync} from 'node:fs'; import {gunzipSync} from 'node:zlib';
const [root,...files]=process.argv.slice(2);
const decode=Function(readFileSync(root+'/decode.js','utf8')+'\nreturn decodeScene;')();
const load=f=>{const d=gunzipSync(readFileSync(f));return decode(d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength));};
const [a,b]=files.map(load);
console.log('keys',Object.keys(a).join());
const key=p=>[p.x,p.y,p.z].join(); let seen=new Set(), chan=Array(8).fill(0), mat={}, maxd=0, n=0;
for(let i=0;i<a.instances.length;i++){const p=a.instances[i],q=b.instances[i];
 if(key(p)!==key(q)){console.log('instance order differs',i);break;}
 const v=p.shape.vertices,w=q.shape.vertices; if(seen.has(p.shape))continue; seen.add(p.shape);
 let c=0,ex=[]; if(v.length!==w.length){console.log('len',key(p));continue;}
 for(let k=0;k<v.length;k++) if(v[k]!==w[k]){c++;chan[k%8]++;const o=k-k%8;mat[v[o+7]]=(mat[v[o+7]]||0)+1;if(k%8===2){maxd=Math.max(maxd,Math.abs(v[k]-w[k]));}
  if(ex.length<4)ex.push(`ch${k%8} at ${v[o]},${v[o+1]} mat${v[o+7]} ${v[k]} -> ${w[k]}`);}
 if(c){n++;console.log('shape at',key(p),'diff',c,ex.join(' | '));}}
console.log({n,chan,mat,maxd});
for(const k of Object.keys(a)){ if(['instances'].includes(k))continue; let x,y; try{x=JSON.stringify(a[k]);y=JSON.stringify(b[k]);}catch{continue;} if(x!==y)console.log('meta',k,x?.length,y?.length,x?.slice(0,300),'\n ->',y?.slice(0,300)); }

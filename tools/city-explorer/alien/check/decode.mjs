import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
/** A baked scene: meshes (Int16, 7 per corner, 4 corners per quad), placements, paint. */
export function scene(file){
 const b=gunzipSync(readFileSync(file)),a=b.buffer.slice(b.byteOffset,b.byteOffset+b.length),[magic,texels,meshes,places]=new Uint32Array(a,0,5);
 let at=20;const lengths=new Uint32Array(a,at,meshes);at+=4*meshes;
 const paint=new Uint32Array(a,at,texels);at+=4*texels;
 const p=new Float32Array(a.slice(at,at+4*places));at+=4*places;
 const mesh=[...lengths].map(n=>{const m=new Int16Array(a.slice(at,at+2*n));at+=2*n;return m});
 const items=[];for(let i=0;i<p.length;i+=6)items.push({mesh:p[i],x:p[i+1],y:p[i+2],z:p[i+3],k:p[i+4],radius:p[i+5]});
 return {bytes:readFileSync(file).length,rows:texels/4096,mesh,items,paint};
}
const turn=(x,y,k)=>[[x,y],[-y,x],[-x,-y],[y,-x]][k];
/** World-space corners of one placement, as the viewer draws it: [x,y,z] per corner of each triangle. */
export function world(s,it){
 const m=s.mesh[it.mesh],out=[];
 for(let q=0;q<m.length;q+=28)for(const c of [0,1,2,0,2,3]){const o=q+7*c,[x,y]=turn(m[o]/128,m[o+1]/128,it.k);out.push(it.x+x,it.y+y,it.z+m[o+2]/128,1,0,0,0,0)}
 return Float64Array.from(out);
}

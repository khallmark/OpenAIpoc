// hillsides.mjs TREE: how far the top of each bank's earth side stands above (+) or below (-) the grass over it.
import {readFileSync} from 'node:fs';
const root=process.argv[2]+'/tools/city-explorer/',{cityParts}=await import(root+'cityparts.js');
const parts=cityParts([readFileSync(root+'models/city-hills.glb')]);let worst=-9,n=0;
for(const [name,quads] of parts){
 const up=(q)=>{const [a,b,c]=q;return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])};
 const grass=quads.map(q=>q.corners).filter(q=>Math.abs(up(q))>1),sides=quads.map(q=>q.corners).filter(q=>Math.abs(up(q))<=1);
 const h=(x,y)=>{for(const q of grass)for(const [i,j,k] of [[0,1,2],[0,2,3]]){const [a,b,c]=[q[i],q[j],q[k]],d=up([a,b,c]);if(Math.abs(d)<1e-6)continue;
  const u=up([[x,y],b,c])/d,v=up([a,[x,y],c])/d,w=1-u-v;if(Math.min(u,v,w)>-1e-3)return u*a[2]+v*b[2]+w*c[2]}};
 for(const [a,b] of sides)for(let t=.02;t<1;t+=.02){const p=a.map((c,k)=>c+(b[k]-c)*t),g=h(p[0],p[1]);if(g!==undefined&&p[2]>0){n++;worst=Math.max(worst,p[2]-g)}}
}
console.log(parts.size,'banks,',n,'points, highest side against the grass:',worst.toFixed(5));

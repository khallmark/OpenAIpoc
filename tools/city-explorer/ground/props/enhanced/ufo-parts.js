// Helpers shared by the UFO fittings.
import {build, clip, tall} from '../../shapes.js';

// A bone or stalk through [x, y, height, radius] knots, sampled `steps` times
// between them and rounded at both ends.
export function bone(k,knots,ink,{sides=3,steps=1,round=true}={}) {
    const at=i=>knots[Math.max(0,Math.min(knots.length-1,i))], path=[];
    for (let i=0;i<knots.length-1;i++) for (let s=0;s<steps;s++) {
        const [a,b,c,d]=[-1,0,1,2].map(o=>at(i+o)), t=s/steps;
        path.push(b.map((v,j)=>v+t/2*(c[j]-a[j]+t*(2*a[j]-5*v+4*c[j]-d[j]+t*(3*v-a[j]-3*c[j]+d[j])))));
    }
    path.push(knots.at(-1));
    const tip=(p,q)=>{
        const d=[p[0]-q[0],p[1]-q[1],(p[2]-q[2])*tall], n=Math.hypot(...d)/(p[3]*.55);
        return [p[0]+d[0]/n,p[1]+d[1]/n,p[2]+d[2]/n/tall,p[3]*.55];
    };
    const all=round ? [tip(path[0],path[1]),...path,tip(path.at(-1),path.at(-2))] : path;
    k.tube(all.map(p=>p.slice(0,3)),all.map(p=>p[3]),ink,sides);
}

// A flat patch that faces `out`.
export function patch(k,points,out,ink) {
    const mid=[0,1,2].map(i=>points.reduce((sum,p)=>sum+p[i],0)/points.length);
    k.face(points,mid.map((v,i)=>v-out[i]),ink);
}

// Like k.loft, for outlines too hollow for it to tell the inside from the outside.
export function skin(k,rings,ink) {
    const less=(a,b)=>a.map((v,i)=>v-b[i]), cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
    const mean=ring=>[0,1,2].map(i=>ring.reduce((sum,p)=>sum+p[i],0)/ring.length);
    const turn=ring=>ring.reduce((sum,p,i)=>cross(less(p,mean(ring)),less(ring[(i+1)%ring.length],mean(ring))).map((v,j)=>v+sum[j]),[0,0,0]);
    const last=rings.length-1, along=less(mean(rings[1]),mean(rings[0])), facing=turn(rings[0]).reduce((sum,v,i)=>sum+v*along[i],0)<0 ? -1 : 1;
    for (let i=0;i<last;i++) rings[i].forEach((p,j)=>{
        const n=(j+1)%rings[i].length, [q,P,Q]=[rings[i][n],rings[i+1][j],rings[i+1][n]];
        patch(k,[p,q,Q,P],cross(less(q,P),less(Q,p)).map(v=>v*facing),ink(i,j));
    });
    for (const [i,way] of [[0,-1],[last,1]]) patch(k,rings[i],turn(rings[i]).map(v=>v*facing*way),ink(Math.min(i,last-1),-1));
}

// Some sprites belong to a different object in each tileset, so no list of
// tiles fits them all. Such an object is drawn whole, and every sprite gets
// the part that lies in its own tile.
const bodies=new Map();
export function slice(k,name,draw,cell) {
    if (!bodies.has(name)) bodies.set(name,build(draw,null,true)[0].faces);
    const size=[24,24,20], low=cell.map((v,i)=>v*size[i]);
    for (const {points,normal,ink} of bodies.get(name)) {
        let poly=points;
        for (let axis=0;axis<3 && poly.length;axis++) {
            poly=clip(poly,axis,low[axis],1);
            if (poly.length) poly=clip(poly,axis,low[axis]+size[axis]-(axis===2 ? 1e-4 : 0),-1);
        }
        if (poly.length>2) patch(k,poly.map(p=>p.map((v,i)=>v-low[i])),[normal[0],normal[1],normal[2]/tall],ink);
    }
}

// The mottled hide of the hulls, in patches a few units wide.
const tones=['hide','hide','moss','rust','hide','moss','rust'];
export const hide=(i,j)=>tones[Math.floor(Math.abs(Math.sin(i*12.9+j*78.2)*4375.5))%7];
export const hides={hide:160,moss:145,rust:203,edge:118};

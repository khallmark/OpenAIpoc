// Pieces shared by the sofas, armchairs and benches. A seat faces +y, its length
// runs along x and it stands on z=0.
import {inset} from '../seating.js';
import {circle} from './parts.js';
import {tall} from '../../shapes.js';

export const each=draw=>[-1,1].forEach(draw);

// A [y,z] rectangle with rounded corners, counterclockwise. r is a true length.
export function rounded([y,z],[Y,Z],r,steps=1) {
    const out=[], turn=Math.PI/2;
    [[Y-r,z,-1],[Y-r,Z,0],[y+r,Z,1],[y+r,z,2]].forEach(([a,b,q])=>{
        const up=q===-1 || q===2 ? r : -r;
        for (let i=0;i<=steps;i++) {
            const t=(q+i/steps)*turn;
            out.push([a+r*Math.cos(t),b+(up+r*Math.sin(t))/tall]);
        }
    });
    return out;
}
export const leaned=(outline,rake,from=0)=>outline.map(([y,z])=>[y+(z-from)*rake,z]);

// Push a convex [y,z] outline along x. A closed end is eased, unless `ease` is 0; an open one stops
// flat on the tile's edge, where the next section carries on.
export function slab(k,outline,[x,X],ink,{ease=.7,closed=[true,true]}={}) {
    const at=(o,v)=>o.map(([y,z])=>[v,y,z]), small=ease ? inset(outline,ease) : outline;
    const rings=!ease ? [at(outline,x),at(outline,X)] : [...(closed[0] ? [at(small,x),at(outline,x+ease)] : [at(outline,x)]),
        ...(closed[1] ? [at(outline,X-ease),at(small,X)] : [at(outline,X)])];
    k.loft(rings,ink,{caps:false});
    const [y,z]=[0,1].map(i=>small.reduce((n,p)=>n+p[i],0)/small.length);
    if (closed[0]) k.face(rings[0],[X,y,z],ink);
    if (closed[1]) k.face(rings.at(-1),[x,y,z],ink);
}

// A stuffed roll: a tube whose ends close in two steps.
export function roll(k,path,r,ink,sides=4) {
    const cap=(a,b)=>{
        const way=a.map((v,i)=>(v-b[i])*(i===2 ? tall : 1)), n=Math.hypot(...way);
        return d=>a.map((v,i)=>v+way[i]/n*d*r/(i===2 ? tall : 1));
    };
    const first=cap(path[0],path[1]), last=cap(path.at(-1),path.at(-2));
    k.tube([first(.62),first(.42),...path,last(.42),last(.62)],[r*.45,r*.84,...path.map(()=>r),r*.84,r*.45],ink,sides);
}

// A flat panel under a [y,z] curve that runs from back to front, `thick` along
// x. The curve may dip, so each step gets its own strip down to the floor.
export function wing(k,curve,[x,X],ink,low=0) {
    for (let i=1;i<curve.length;i++) {
        const [a,b]=[curve[i-1],curve[i]], mid=[(x+X)/2,(a[0]+b[0])/2,(a[1]+b[1])/2];
        for (const v of [x,X]) k.face([[v,a[0],low],[v,b[0],low],[v,...b],[v,...a]],mid,ink);
        k.face([[x,...a],[X,...a],[X,...b],[x,...b]],[mid[0],mid[1]-(b[1]-a[1])*.01,mid[2]-.5],ink);
    }
    for (const [end,way] of [[curve[0],1],[curve.at(-1),-1]])
        k.face([[x,end[0],low],[X,end[0],low],[X,...end],[x,...end]],[(x+X)/2,end[0]+way,1],ink);
}

// A thin pipe with fewer sides than the shared tube allows. Pipes that start along
// x all start with the same corners, so those of neighboring tiles meet.
export function pipe(k,path,r,ink,sides=5) {
    const real=path.map(([x,y,z])=>[x,y,z*tall]), minus=(a,b)=>a.map((v,i)=>v-b[i]);
    const unit=v=>{ const n=Math.hypot(...v); return v.map(c=>c/n); };
    let side=[0,1,0];
    k.loft(real.map((p,i)=>{
        const way=unit(minus(real[Math.min(i+1,real.length-1)],real[Math.max(i-1,0)]));
        if (Math.abs(way[1])>.95 && !i) side=[1,0,0];
        const along=side.reduce((n,v,j)=>n+v*way[j],0);
        side=unit(side.map((v,j)=>v-along*way[j]));
        const up=[0,1,2].map(j=>way[(j+1)%3]*side[(j+2)%3]-way[(j+2)%3]*side[(j+1)%3]);
        return circle(sides,a=>[0,1,2].map(j=>(p[j]+r*(Math.cos(a)*side[j]+Math.sin(a)*up[j]))/(j===2 ? tall : 1)));
    }),ink);
}

// Shapes that run from tile to tile. Every section stops flush at the tile's
// edge with the same cross-section, so any two pieces of one design meet.
// North is y-. A run has its outer side to the north; a corner turns from north
// to east. Copies turn them.
import {clip} from '../../shapes.js';
import {edge} from '../tables.js';

const less=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
export const middle=points=>[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length);

// Join rings of points. Seen along the way of travel, outward is to the right
// and each ring goes round from the bottom, out, up and back in.
export function sweep(k,rings,ink,{closed=true}={}) {
    const pick=typeof ink==='function' ? ink : ()=>ink, n=rings[0].length;
    for (let i=1;i<rings.length;i++) for (let j=0;j<(closed ? n : n-1);j++) {
        const m=(j+1)%n, quad=[rings[i-1][j],rings[i-1][m],rings[i][m],rings[i][j]], mid=middle(quad);
        const normal=quad.map((p,h)=>cross(less(p,mid),less(quad[(h+1)%4],mid))).reduce((a,b)=>a.map((v,h)=>v+b[h]));
        k.face(quad,mid.map((v,h)=>v+normal[h]*.01),pick(j,i-1));
    }
}
// Close one end of a run. `way` points out of it.
export const cap=(k,points,way,ink)=>k.face(points,middle(points).map((v,i)=>v-(way[i] ?? 0)),ink);

// A station is an outer point and an inner one, each with its outward direction.
// `gap` is how far the outer side stands in from the tile's edge.
export const straight=(depth,gap=0,xs=[-12,12])=>xs.map(x=>({p:[x,gap-12],o:[0,-1],q:[x,gap-12+depth],i:[0,1]}));
export function corner(depth,{gap=0,round=0,steps=1,lead=true}={}) {
    const e=12-gap, c=[e-round,round-e], q=[e-depth,depth-e], i=[-1,1];
    const bend=round ? Array.from({length:steps+1},(_,n)=>{
        const a=(n/steps-1)*Math.PI/2, o=[Math.cos(a),Math.sin(a)];
        return {p:c.map((v,j)=>v+round*o[j]),o,q,i};
    }) : [{p:[e,-e],o:[1,-1],q,i}];
    return lead ? [{p:[-12,-e],o:[0,-1],q:[-12,q[1]],i:[0,1]},...bend,{p:[e,12],o:[1,0],q:[q[0],12],i:[-1,0]}] : bend;
}
// Profile points are [distance past the outer side, height], or past the inner
// side when marked with a third value.
export const section=(stations,profile)=>stations.map(({p,o,q,i})=>
    profile.map(([d,z,inner])=>inner ? [q[0]+d*i[0],q[1]+d*i[1],z] : [p[0]+d*o[0],p[1]+d*o[1],z]));
// A solid run, closed at both ends.
export function bar(k,stations,profile,ink,ends=ink) {
    const rings=section(stations,profile);
    sweep(k,rings,ink);
    for (const [at,to] of [[0,1],[rings.length-1,rings.length-2]]) {
        // The end faces straight out along the run, even where the next piece bends.
        const side=less(rings[at][1],rings[at][0]), out=[side[1],-side[0]], ahead=less(rings[to][1],rings[at][1]);
        const turn=out[0]*ahead[0]+out[1]*ahead[1]>0 ? -1 : 1;
        cap(k,rings[at],[out[0]*turn,out[1]*turn,0],ends);
    }
}
// Draw only the part of a shape where x is on one side of a limit.
export const only=(k,limit,sign)=>({...k,face:(points,inside,ink)=>{
    const kept=clip(points,0,limit,sign);
    if (kept.length>2) k.face(kept,inside,ink);
}});
export const mirrored=(k,draw)=>k.within(([x,y,z])=>[-x,y,z],draw);

// A turned copy must not round past the edge of its tile, so every kind here is
// drawn a hair smaller, like the desks in tables.js.
export const snug=draw=>(k,shape)=>k.within(([x,y,z])=>[x*edge/12,y*edge/12,z],()=>draw(k,shape));

// A tile-sized outline, clockwise from its north-west corner. `free` lists the
// sides that end here and so move in by d; the others run on into the next tile.
// One corner can be rounded, or cut straight with a single step.
export function outline({box:[x,y,X,Y],free='nesw',round,r=0,steps=1},d=0) {
    const move=side=>free.includes(side) ? d : 0;
    return [['nw',x+move('w'),y+move('n'),x+r,y+r,2],['ne',X-move('e'),y+move('n'),X-r,y+r,3],
        ['se',X-move('e'),Y-move('s'),X-r,Y-r,0],['sw',x+move('w'),Y-move('s'),x+r,Y-r,1]].flatMap(([name,u,v,cx,cy,quarter])=>
        name===round ? Array.from({length:steps+1},(_,i)=>{
            const a=(quarter+i/steps)*Math.PI/2;
            return [cx+(r-d)*Math.cos(a),cy+(r-d)*Math.sin(a)];
        }) : [[u,v]]);
}
// A flat top with that outline. Profile points are [inset, height] from the bottom up.
export const plate=(k,spec,profile,ink)=>k.loft(profile.map(([d,z])=>outline(spec,d).map(p=>[...p,z])),ink);

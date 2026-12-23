// Helpers shared by the X-COM base equipment. Shapes are drawn in map units
// from the corner of their first tile, the way the sprites are measured.
import {build,clip} from '../../shapes.js';
import {circle} from './parts.js';

export const mirror=draw=>[-1,1].forEach(draw);
export const middle=[12,12,0];

// Copies turn about the middle of the tiles.
export const drawn=(draw,w=1,d=1)=>(k,shape)=>k.within(([x,y,z])=>[x-12*w,y-12*d,z],()=>draw(k,shape));

// A sharp box. The kit rounds the edges of its own boxes, at five times the triangles.
export const slab=(k,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink);

// Draw in a frame whose third axis runs from one point to the other. All three
// axes are true lengths; the second points up when the first axis is level.
export function aim(k,from,to,draw) {
    const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d], unit=v=>v.map(c=>c/Math.hypot(...v));
    const w=unit(to.map((v,i)=>(v-from[i])*(i===2 ? k.tall : 1))), s=unit(cross(w,Math.abs(w[2])>.95 ? [0,1,0] : [0,0,1])), u=cross(s,w);
    k.within(([a,b,c])=>from.map((v,i)=>v+(a*s[i]+b*u[i]+c*k.tall*w[i])/(i===2 ? k.tall : 1)),draw);
}

// A turned profile of [radius, distance] along any axis. `sides` is the real
// number, so it undoes the kit's own rounding: use a multiple of 3, 20, or more.
export const turned=(k,from,to,profile,ink,sides=12)=>aim(k,from,to,()=>
    k.lathe(profile.map(([r,t])=>[r,t/k.tall]),ink,{sides:sides>20 ? sides : sides%3 ? sides/2 : sides/3}));
export const upright=(k,[x,y],profile,ink,sides=12)=>
    k.lathe(profile,ink,{at:[x,y],sides:sides>20 ? sides : sides%3 ? sides/2 : sides/3});

// A straight bar with few sides and closed ends.
export function rod(k,from,to,r,ink,sides=6) {
    const long=Math.hypot(...to.map((v,i)=>(v-from[i])*(i===2 ? k.tall : 1)))/k.tall;
    aim(k,from,to,()=>k.loft([0,long].map(h=>circle(sides,a=>[r*Math.cos(a),r*Math.sin(a),h])),ink));
}

// A [radius, height] profile swept through part of a turn. Like the kit's
// lathe, each band faces the side its direction of travel puts outside.
export function arc(k,profile,[from,to],steps,ink,[x,y]=[0,0]) {
    const at=(r,z,a)=>[x+r*Math.cos(a),y+r*Math.sin(a),z], pick=typeof ink==='function' ? ink : ()=>ink;
    for (let i=1;i<profile.length;i++) for (let j=0;j<steps;j++) {
        const [r,z]=profile[i-1], [R,Z]=profile[i], a=from+(to-from)*j/steps, b=from+(to-from)*(j+1)/steps, size=Math.hypot(R-r,(Z-z)*k.tall);
        const flat=(r+R)/2*Math.cos((b-a)/2);
        k.face([at(r,z,a),at(r,z,b),at(R,Z,b),at(R,Z,a)],at(flat-(Z-z)*k.tall/size*.1,(z+Z)/2+(R-r)/size*.1/k.tall,(a+b)/2),pick(i-1,j));
    }
}

// Draws only the part of a shape inside some of its tiles, for objects that the
// maps also show in pieces. The copy lists those tiles as its shape, first the
// one that becomes its corner. Copies stand at [0,0,0].
export const pieces=draw=>(k,cells)=>k.within(p=>p.map((v,i)=>v-cells[0][i]*(i===2 ? 20 : 24)),()=>{
    for (const {faces} of build(draw,null,true)) for (const {points,normal,ink} of faces) for (const cell of cells) {
        let poly=points;
        // A tile with none of its own above it has to end below the next floor.
        const open=!cells.some(c=>c[0]===cell[0] && c[1]===cell[1] && c[2]===cell[2]+1);
        cell.forEach((n,axis)=>{
            const size=axis===2 ? 20 : 24, slack=axis===2 && open ? .01 : 0;
            if (poly.length) poly=clip(poly,axis,n*size,1);
            if (poly.length) poly=clip(poly,axis,(n+1)*size-slack,-1);
        });
        if (poly.length<3) continue;
        const mid=[0,1,2].map(i=>poly.reduce((sum,p)=>sum+p[i],0)/poly.length);
        k.face(poly,mid.map((v,i)=>v-normal[i]*.5),ink);
    }
});
// The copy of such an object that covers the given tiles, listed as {tag: tile}.
export const piece=tiles=>{
    const all=Object.values(tiles), low=all[0];
    return {cells:Object.fromEntries(Object.entries(tiles).map(([tag,at])=>[tag,at.map((v,i)=>v-low[i])])),at:[0,0,0],shape:all};
};

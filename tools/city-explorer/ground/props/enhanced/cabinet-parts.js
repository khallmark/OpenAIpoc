// Pieces shared by the shelves and cabinets. Each stands on z=0 with its back
// on y=0 and its front toward +y.
import {circle, relief} from './parts.js';

// Walls fill the first three units of a tile, so a back starts just past them.
const clear=3.1;
export const south=(x,y=clear)=>({at:[x,y],yaw:0});
export const east=(y,x=clear)=>({at:[x,y],yaw:-90});

// Some sprites pair with more than one partner, so each half of the object is a
// single tile. Everything past the cut folds onto it. `on` skips the pieces that
// lie wholly on the other side.
export function halved(k,{part,cut=0}={},draw) {
    if (!part) return draw((a,b,make)=>make());
    const side=part==='l' ? Math.min : Math.max;
    k.within(([x,y,z])=>[side(cut,x),y,z],()=>draw((a,b,make)=>{
        if (part==='l' ? a<cut-.01 : b>cut+.01) make();
    }));
}

// A sharp-edged board, without the sides named in `hidden`: l, r, k (back),
// f (front), b (bottom) and t (top). These rooms are small, so every face counts.
export function board(k,[x,y,z],[X,Y,Z],ink,hidden='') {
    const middle=[(x+X)/2,(y+Y)/2,(z+Z)/2];
    for (const [name,points] of Object.entries({
        l:[[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z]], r:[[X,y,z],[X,Y,z],[X,Y,Z],[X,y,Z]],
        k:[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]], f:[[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],
        b:[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]], t:[[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],
    })) if (!hidden.includes(name)) k.face(points,middle,ink);
}

// A cabinet top, with its upper edge eased by `c`.
export function cover(k,[x,y,z],[X,Y,Z],ink,c=.2) {
    k.loft([[z,0],[Z-c/k.tall,0],[Z,c]].map(([h,e])=>[[x+e,y+e,h],[X-e,y+e,h],[X-e,Y-e,h],[x+e,Y-e,h]]),ink);
}

// A closed box whose front has openings. Each hole is [x, z, X, Z, depth], and
// `lining` colors the inside.
export function casing(k,[x,y,z],[X,Y,Z],ink,lining,holes=[]) {
    const middle=[(x+X)/2,(y+Y)/2,(z+Z)/2];
    const wall=points=>k.face(points,middle,ink);
    wall([[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z]]);
    wall([[X,y,z],[X,Y,z],[X,Y,Z],[X,y,Z]]);
    wall([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]]);
    wall([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]]);
    wall([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]);
    const cuts=(from,to,a,b)=>[...new Set([from,to,...holes.flatMap(h=>[h[a],h[b]])])].sort((p,q)=>p-q);
    const xs=cuts(x,X,0,2), zs=cuts(z,Z,1,3);
    for (let j=1;j<zs.length;j++) for (let i=1;i<xs.length;i++) {
        const [a,b,c,d]=[xs[i-1],xs[i],zs[j-1],zs[j]], u=(a+b)/2, v=(c+d)/2;
        if (!holes.some(h=>u>h[0] && u<h[2] && v>h[1] && v<h[3])) wall([[a,Y,c],[b,Y,c],[b,Y,d],[a,Y,d]]);
    }
    for (const [a,c,b,d,deep=Y-y-.5] of holes) {
        const e=Y-deep;
        k.face([[a,e,c],[b,e,c],[b,e,d],[a,e,d]],[a,e-1,c],lining);
        k.face([[a,e,c],[a,Y,c],[a,Y,d],[a,e,d]],[a-1,e,c],lining);
        k.face([[b,e,c],[b,Y,c],[b,Y,d],[b,e,d]],[b+1,e,c],lining);
        k.face([[a,e,c],[b,e,c],[b,Y,c],[a,Y,c]],[a,e,c-1],lining);
        k.face([[a,e,d],[b,e,d],[b,Y,d],[a,Y,d]],[a,e,d+1],lining);
    }
}

// A slab door or drawer front with a soft edge, and one with a sunk panel.
export const slab=(k,[x,z],[X,Z],y,ink,rise=.5)=>relief(k,[x,z],[X,Z],[[0,y],[0,y+rise*.7],[.18,y+rise]],ink);
export const paneled=(k,[x,z],[X,Z],y,ink,rise=.55,rim=1.1)=>
    relief(k,[x,z],[X,Z],[[0,y],[0,y+rise],[rim,y+rise],[rim+.25,y+rise*.45]],ink);

export const knob=(k,x,y,z,r,ink)=>
    k.loft([[.6,0],[1,.7],[.55,1.15]].map(([s,out])=>circle(6,a=>[x+r*s*Math.cos(a),y+r*out,z+r*s*Math.sin(a)/k.tall])),ink);
// The same with fewer faces, for furniture that small rooms repeat.
export const stud=(k,x,y,z,r,ink)=>
    k.loft([[.7,0],[1,.9]].map(([s,out])=>circle(6,a=>[x+r*s*Math.cos(a),y+r*out,z+r*s*Math.sin(a)/k.tall])),ink);

// A door turned about a hinge on its left edge. Draw it from x=0 toward +x.
export const hinged=(k,x,y,angle,draw)=>k.at([x,y],angle,draw);

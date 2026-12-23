// Pieces the robots share. Each robot is drawn facing the y axis, which points
// down and left in the sprites, with heights above the floor in map units.
import {circle} from './parts.js';

// The art shows most robots twice, as mirror images facing either way.
export const facing=(k,mirrored,draw)=>k.within(([x,y,z])=>mirrored ? [y,x,z] : [x,y,z],draw);

// A ball with only as many sides as its size needs.
export function bead(k,[x,y,z],r,ink) {
    const [sides,rows]=r>2 ? [12,7] : r>.9 ? [8,5] : r>.5 ? [6,4] : [5,3];
    k.loft(Array.from({length:rows-1},(_,i)=>{
        const t=((i+1)/rows-.5)*Math.PI;
        return circle(sides,u=>[x+r*Math.cos(t)*Math.cos(u),y+r*Math.cos(t)*Math.sin(u),z+r*Math.sin(t)/k.tall]);
    }),ink);
}

// A plain block. k.box rounds its edges, which costs five times as much.
export const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,z],[X,z],[X,Z],[x,Z]],'y',y,Y,ink);

// Bars through a path, with a ball at each bend.
export function arm(k,path,r,ink,joint) {
    k.tube(path,r,ink,3);
    for (const p of path.slice(1,-1)) bead(k,p,r*1.35,joint);
}

// Three fingers that reach on along `way` from the wrist.
export function claw(k,[x,y,z],[a,b],size,ink) {
    const ring=(along,side,up,r)=>[[-r,0],[r*.6,r*.8],[r*.6,-r*.8]].map(([u,v])=>
        [x+(a*along-b*(side+v))*size,y+(b*along+a*(side+v))*size,z+(up+u)*size/k.tall]);
    for (const [side,up] of [[-1,.35],[1,.35],[0,-.5]]) k.loft([ring(0,side*.1,0,.2),ring(.5,side*.45,up,.17),ring(1,side*.2,up*.6,.08)],ink);
}

// Draw a flat round part, such as an ear or a lamp, that faces along x or y.
export const onSide=(k,[x,y,z],axis,turn,draw)=>k.within(([u,v,w])=>axis==='x' ? [x+turn*w*k.tall,y+u,z+v/k.tall] : [x+u,y+turn*w*k.tall,z+v/k.tall],draw);

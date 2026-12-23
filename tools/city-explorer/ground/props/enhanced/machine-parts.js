// Shared by the consoles, cabinets and lab machines. Every machine faces +y.
import {on, quad, left, right, over, above, up} from '../machines.js';

export const FRONT=0, SIDE=-90, BACK=180, FAR=90;
export const mirror=draw=>[-1,1].forEach(draw);

// A box with sharp edges and no underside. `k.box` rounds its edges, which costs five times as much.
export function slab(k,[x,y,z],[X,Y,Z],ink) {
    const ring=h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]];
    k.loft([ring(z),ring(Z)],ink,{caps:false});
    k.face(ring(Z),[(x+X)/2,(y+Y)/2,z-1],ink);
}
// Draw on one upright side. Local x runs right as seen from outside, y runs up in cell units.
const back=[-1,0,0];
export const onFront=(k,y,draw)=>on(k,[0,y,0],over,above,draw);
export const onBack=(k,y,draw)=>on(k,[0,y,0],back,above,draw);
export const onSide=(k,s,x,draw)=>on(k,[s*x,0,0],s>0 ? right : left,above,draw);
// A flat patch on a side, with its heights in the same units as `slab`.
export const patch=(k,x,z,X,Z,ink,lift)=>quad(k,x,z*k.tall,X,Z*k.tall,ink,lift);
// A plate standing off a surface, with its edges.
export function plate(k,[x,y],[X,Y],h,ink) {
    slab(k,[x,y,0],[X,Y,up(h)],ink);
}
// Rows of small lights. A character picks the ink; a space leaves a gap.
export function lights(k,[x,y],[X,Y],rows,inks,lift=.12,fill=.68) {
    const dy=(Y-y)/rows.length, dx=(X-x)/rows[0].length, gap=(1-fill)/2;
    rows.forEach((row,i)=>[...row].forEach((c,j)=>c!==' ' &&
        quad(k,x+(j+gap)*dx,Y-(i+1-gap)*dy,x+(j+1-gap)*dx,Y-(i+gap)*dy,inks[c],lift)));
}
// Turn a profile about a line running from front to back, [radius, y] from back to front.
export function barrel(k,[x,z],profile,ink,n=16,squash=1) {
    const ring=([r,y])=>Array.from({length:n},(_,i)=>[x+r*Math.cos(i*2*Math.PI/n),y,z+r*squash*Math.sin(i*2*Math.PI/n)/k.tall]);
    k.loft(profile.map(ring),ink);
}

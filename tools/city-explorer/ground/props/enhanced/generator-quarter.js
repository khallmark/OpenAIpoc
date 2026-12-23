// The lower left quarter of the big generator, in the two tiles whose sprites
// also show a shadow. The shape is generator() from scenery.js, which draws the
// other quarters, so the rims meet. Only the paint and the parts under the
// upper floor are new.
import {generator} from '../../scenery.js';
import {pick} from './surface.js';

const mean=(p,n)=>(p[0][n]+p[1][n]+p[2][n])/3;

// The original takes some faces from the sprite. Give those a plain color.
function paint(p) {
    const [x,y,z]=[0,1,2].map(n=>mean(p,n)), r=Math.hypot(24-x,(20-z)/.65);
    if (y>23.6 && r<16) return 'grille';
    return y>18 ? 'cowl' : r>23.4 ? 'cowl' : r<22.6 ? 'dark' : 'body';
}

function quarter(k,part) {
    const front=part==='front', end=front ? 23.6 : 24, raw=[];
    generator(raw,front ? 10 : 11);
    for (let i=0;i<raw.length;i+=24) {
        const p=[0,8,16].map(j=>[raw[i+j],raw[i+j+1],Math.min(19.99,raw[i+j+2])]);
        // Leave out the flat red cover; its parts are drawn below.
        if (p.every(([x,y,z])=>x>=4 && y<=(front ? 19 : 24) && z>=18.9)) continue;
        const inside=[0,1,2].map(n=>mean(p,n)-raw[i+3+n]);
        k.face(p,inside,raw[i+6]<0 ? -raw[i+6] : paint(p));
    }
    // What the upper floor hides: a red core beside pipes in a dark tray.
    const slab=(outline,ink)=>k.prism(outline,'y',0,end,ink);
    // The other tiles' covers lie flat at the floor line, so these reach it too.
    k.face([[2,0,19.2],[24,0,19.2],[24,end,19.2],[2,end,19.2]],[12,12,10],'under');
    slab([[13,18.6],[20,18.6],[20,19.95],[13.4,19.95],[13,19.7]],'core');
    slab([[20,18.6],[24,18.6],[24,19.95],[20,19.95]],'seam');
    slab([[9,18.6],[12,18.6],[12,19.8],[9,19.8]],'cowl');
    k.tube([[6.2,0,19.3],[6.2,end,19.3]],.9,'pipe',4);
    k.tube([[12.5,0,19.5],[12.5,end,19.5]],.45,'wire',3);
    for (const [z,Z,ink] of [[14.4,18.6,'core'],[5.7,14.4,'body']]) k.face([[24,0,z],[24,end,z],[24,end,Z],[24,0,Z]],[0,12,z],ink);
}

export default {
    name:'Generator quarter',
    placed:73,
    copies:[['03F29','front'],['03F30','middle']].map(([tag,shape])=>({cells:{[tag]:[0,0,0]},shape,at:[12,12,0]})),
    look:{cowl:31,body:39,dark:242,grille:121,under:243,core:163,seam:164,pipe:182,wire:144},
    surface:pick({core:'matte',seam:'matte',grille:'matte',under:'matte',wire:'plastic',pipe:'plastic',70:'paint',72:'matte'},'steel'),
    build:(k,part)=>k.within(([x,y,z])=>[x-12,y-12,z],()=>quarter(k,part)),
};

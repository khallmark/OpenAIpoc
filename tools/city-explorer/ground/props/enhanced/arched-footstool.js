// A low arched seat in charcoal leather with a silver edge round both sides.
// The front stands on the floor and the back floats over a rail.
import {pair} from './chair-parts.js';
import {pick} from './surface.js';

const w=5.9;
// The outline of a side, [y, z]: up the front, over the arch to the tip.
const arch=[[6,0],[6,2],[6,4],[5.9,5.4],[5.2,6.6],[3.8,7.3],[1.6,7.6],[-1.2,7.5],[-4,7.1],[-6.4,6.5]];
const under=[[-5.4,5.7],[-3.2,4.4],[-.4,2.6],[1.6,.9],[2.2,0]];

function stool(k) {
    // The upholstery sits inside the silver edge; three channels cross the front.
    const skin=[[5.35,0],[5.35,1.3],[4.95,1.55],[5.35,1.8],[5.35,3.1],[4.95,3.35],[5.35,3.6],[5.3,4.9],[4.6,6.05],[3.4,6.7],[1.5,7],[-1.2,6.9],[-3.9,6.5],[-6,6],
        ...under];
    const n=skin.length, heart=i=>i>12 ? [.8,5.4] : [2,3];
    for (let i=0;i<n;i++) {
        const [[y,z],[Y,Z]]=[skin[i],skin[(i+1)%n]], dy=Y-y, dz=(Z-z)*k.tall, l=Math.hypot(dy,dz);
        // The outline runs one way round, so its left side is always inside.
        const inside=[0,(y+Y)/2-dz/l*.2,(z+Z)/2+dy/l*.2/k.tall];
        k.face([[-w,y,z],[w,y,z],[w,Y,Z],[-w,Y,Z]],inside,'hide');
    }
    // Side panels, cut into strips that follow the same outline.
    const strips=[[[2.2,0],[5.35,0],[5.35,1.8],[1.6,.9]],[[1.6,.9],[5.35,1.8],[5.35,3.6],[-.4,2.6]],[[-.4,2.6],[5.35,3.6],[5.3,4.9],[4.6,6.05],[-3.2,4.4]],
        [[-3.2,4.4],[4.6,6.05],[3.4,6.7],[1.5,7],[-1.2,6.9],[-5.4,5.7]],[[-5.4,5.7],[-1.2,6.9],[-3.9,6.5],[-6,6]]];
    pair(s=>{
        for (const strip of strips) k.face(strip.map(([y,z])=>[s*w,y,z]),[0,1,4],'side');
        k.tube([[s*w,-2.6,.35],[s*w,5.4,.35],...arch.slice(1).map(([y,z])=>[s*w,y,z])],[.5,.65,...arch.slice(2).map(()=>.85),.6],'edge',3);
    });
}

export default {
    name:'Arched footstool',
    placed:3,
    copies:[{cells:{'07F56':[0,0,0]},at:[16,17]},{cells:{'07F57':[0,0,0]},at:[15.75,15.25],yaw:-90}],
    look:{hide:53,side:242,edge:222},
    surface:pick({edge:'steel'},'leather'),
    soft:true,
    build:stool,
};

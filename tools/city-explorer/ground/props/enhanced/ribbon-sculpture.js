// Eight blue ribbon sculptures from the Space Port. They share a pink slab with
// a white finial at each corner. Every ribbon is a flat outline of even
// thickness, so each is traced from the face the sprite shows.
import {circle, smooth} from './parts.js';

// Strokes of [across, down, half width] in sprite pixels.
const strokes={
    monolith:[[[24,45.8,2],[24,34,2],[24,20,2],[24.1,14,2],[24.6,11.4,1.6]],[[25,13.4,1.2],[23,13.6,.9],[21.2,14.2,.5]]],
    cane:[[[27,45.8,1],[25,44,1.7],[23.6,40,2.1],[23.8,33,2.2],[24.8,24,2],[25.6,16,1.6],[25.3,11,1.2],[23.8,9,1.1],[22,10.3,.9],[20.9,13,.75],[20.6,18,.65],[20.6,23.8,.5]]],
    swan:[[[20.5,13.8,.5],[21.8,10.8,.9],[24.2,9.4,1.3],[25.4,13,2],[25.1,20,2.2],[24.4,25.4,1.4],[25.2,30,1.9],[25.6,36,2.1],[25.3,42,1.6],[24.8,45.8,1.2]],
        [[24.2,30.6,1],[21.8,33.3,.9],[20.7,37,.8],[21.5,41.8,.9],[24.2,45.3,1]]],
    spike:[[[24,45.8,2.1],[23.7,36,2.4],[23.8,26,2.1],[24.6,16,1.2],[25.5,8,.35]],[[23.2,23.5,.9],[21.3,27.6,.75],[20.4,32,.65],[20,36.8,.4]]],
    lyre:[[[27.6,11.6,.6],[25.6,10.6,1.3],[23.2,9.8,1.6],[21.9,12.6,1],[21.6,16,.8],[22.6,18.2,1]],
        [[20.4,19.6,.45],[22,18,.9],[24,18.8,1.4],[25.2,23,2],[25.3,30,2.1],[25.2,38,2],[24.6,45.8,1.4]],
        [[20.7,24.4,.45],[20.1,30,.7],[20,37,.75],[21,41.6,.85],[23.8,45,1]]],
    knot:[[[24.2,45.8,1.1],[22.9,41,1.7],[22,34,2],[21.7,26,2.1],[21.8,18,1.8],[22.6,12.6,1.3],[24.5,9.5,1.1],[26.3,10.7,.85],[26.9,15.6,.5]],
        [[24.2,21.4,.6],[26,23.4,.8],[27,27,.8],[27.1,32,.8],[27.1,38,.85],[26.2,43,.9],[24.4,45.4,1]]],
    seven:[[[19.4,9.8,.5],[21.6,8.8,1.1],[24.7,9.9,1.5],[26.3,13.4,1.6],[25.7,20,1.9],[24.8,27,2],[23.6,34,2],[23.3,40,1.8],[23.8,45.8,1.4]]],
    loop:[[[27.9,21,.45],[27.7,15,.7],[26.6,10.7,.85],[24.5,9,1.1],[22.2,12,1.3],[21.8,18,1.7],[23.2,25,2.2],[24.8,31,2.2],[25.8,37,1.7],[25.6,42,1.2],[24.4,45.8,1.1]],
        [[22.6,26.4,1],[21.1,30.6,.8],[20.7,36,.75],[21.6,41,.85],[23.9,45.2,1]]],
};
const thick=1.25, foot=1.5;

function ribbon(k,stroke) {
    const table=stroke.map((row,i)=>[i,...row]), steps=(stroke.length-1)*2;
    const path=Array.from({length:steps+1},(_,i)=>{
        const [,u,v,w]=smooth(table,i/2), x=u-23.9;
        // Shortened to stand under the next floor.
        return [x,Math.max(foot-.1,foot+(47+x/2-v)*.405),w];
    });
    k.loft(path.map(([x,z,w],i)=>{
        const [a,b]=[path[Math.max(0,i-1)],path[Math.min(steps,i+1)]], dx=b[0]-a[0], dz=(b[1]-a[1])*k.tall, n=Math.hypot(dx,dz)||1;
        const [p,q]=[w*dz/n,-w*dx/n/k.tall], low=h=>Math.max(foot-.1,h);
        return [[x+p,thick,low(z+q)],[x+p,-thick,low(z+q)],[x-p,-thick,low(z-q)],[x-p,thick,low(z-q)]];
    }),'ribbon');
}

function sculpture(k,design) {
    k.box([-9.4,-9.4,0],[9.4,9.4,foot],'slab',.3);
    for (const x of [-9.55,9.55]) for (const y of [-9.55,9.55]) k.at([x,y],0,()=>{
        k.loft([[2.4,0],[2.3,.35],[1.35,3.3],[1.1,3.5]].map(([r,z])=>[[r,r,z],[-r,r,z],[-r,-r,z],[r,-r,z]]),'finial');
        k.loft([[.9,3.4],[1.6,3.95],[1.75,4.6],[1.35,5.3],[.5,5.7]].map(([r,z])=>circle(10,a=>[r*Math.cos(a),r*Math.sin(a),z])),'finial');
    });
    for (const stroke of strokes[design]) ribbon(k,stroke);
}

export default {
    name:'Ribbon sculpture',
    placed:68,
    copies:Object.keys(strokes).map((shape,i)=>({cells:{[`08F${172+i}`]:[0,0,0]},shape,at:[12,12]})),
    look:{ribbon:98,slab:113,finial:230},
    surface:key=>key==='ribbon' ? 'paint' : 'plastic',
    soft:true,
    build:sculpture,
};

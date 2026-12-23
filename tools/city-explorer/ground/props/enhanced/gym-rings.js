// A pair of gymnast's rings, and the ropes that carry them up to a higher ceiling.
// Rope sections stack, so each one fills its tile from floor to ceiling.
import {mirror} from './gym-parts.js';

const rope=(k,y,z)=>k.tube([[0,y,z],[0,y,17.99]],.32,'rope',3);

function rings(k) {
    mirror(s=>{
        const y=s*4.2, turns=14;
        rope(k,y,14.4);
        k.tube(Array.from({length:turns+1},(_,i)=>{
            const a=i*2*Math.PI/turns;
            return [0,y+3.5*Math.sin(a),11.8+4.2*Math.cos(a)/k.tall];
        }),.55,'ring',3);
        // The rope ends in a strap round the ring.
        k.tube([[0,y,13.8],[0,y,15.1]],.75,'strap',3);
    });
}

export const gymRings={
    name:'Gym rings',
    placed:7,
    copies:[{cells:{'02F71':[0,0,0]},at:[4,10]},{cells:{'04F46':[0,0,0]},at:[6,8.3]},{cells:{'10F167':[0,0,0]},at:[4,10],look:{rope:95}},{cells:{'15F76':[0,0,0]},at:[4,10]}],
    look:{rope:18,strap:20,ring:233},
    surface:key=>key==='ring' ? 'chrome' : 'fabric',
    build:rings,
};
export const gymRopes={
    name:'Gym ropes',
    placed:15,
    copies:[{cells:{'02F72':[0,0,0]},at:[4,10,0]},{cells:{'04F47':[0,0,0]},at:[6,8.3,0]},{cells:{'10F168':[0,0,0]},at:[4,10,0],look:{rope:95}}],
    look:{rope:18},
    surface:()=>'fabric',
    build:k=>mirror(s=>k.tube([[0,s*4.2,0],[0,s*4.2,19.99]],.32,'rope',3)),
};

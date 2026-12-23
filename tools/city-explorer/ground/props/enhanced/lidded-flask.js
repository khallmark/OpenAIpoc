// The Procreation Park's flasks: dark metal bands and a black stopper round a
// colored body. Eight sprites are three sizes in different colors.
import {circle} from './parts.js';

// Outlines are [radius, height]; `body` marks the bands that take the color.
const sizes={
    wide:{sides:18,body:[4,5,8,9,10],rows:[[6,0],[7.6,.7],[8.1,1.8],[8.1,3.1],[7.55,3.6],[7.5,3.8],[7.5,8.6],[7.9,9],[8.1,10.3],[7.4,11.9],[5.6,13],[4.3,13.4]],neck:[3.9,4.7,13.3,16.2]},
    tall:{sides:16,body:[4,5,8,9,10],rows:[[4.9,0],[6,.7],[6.4,1.8],[6.4,3.1],[5.95,3.6],[5.9,3.9],[5.9,9.6],[6.35,10],[6.35,10.9],[6.2,12.4],[5.3,13.9],[3.4,14.8]],neck:[3,3.6,14.7,17.6]},
    small:{sides:14,body:[4,5,6,7,8],rows:[[3.7,0],[5,.7],[5.45,1.7],[5.45,2.5],[5.05,2.9],[5.05,3.1],[5.45,4.4],[5.3,6.2],[4.2,7.7],[2.9,8.2]],neck:[2.7,3.5,8.1,10.6]},
};

function flask(k,size) {
    const {sides,body,rows,neck:[n,r,z,Z]}=sizes[size], ring=([q,h])=>circle(sides,a=>[q*Math.cos(a),q*Math.sin(a),h]);
    k.loft(rows.map(ring),(band,side)=>side>=0 && body.includes(band) ? 'body' : 'band');
    k.loft([[n,z],[n,z+.6],[r,z+.8],[r,Z-.5],[r-.5,Z]].map(ring),'stopper');
}

const copy=(tag,shape,at,body,band=129)=>({cells:{[tag]:[0,0,0]},shape,at,look:{body,band,stopper:243}});

export default {
    name:'Lidded flask',
    placed:131,
    copies:[
        copy('11F158','wide',[14.1,9.9],143),
        copy('11F161','wide',[12,12],219),
        copy('11F159','tall',[7,17.4],237),
        copy('11F160','tall',[13,11],227),
        copy('11F162','tall',[12,12],172),
        copy('11F163','small',[17.3,6.7],247),
        copy('11F164','small',[10.2,13.8],107),
        copy('11F165','small',[10,14],36),
    ],
    surface:key=>key==='body' ? 'glaze' : key==='band' ? 'steel' : 'plastic',
    soft:true,
    build:flask,
};

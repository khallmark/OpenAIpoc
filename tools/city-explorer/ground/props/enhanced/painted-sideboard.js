// A long sideboard with two doors and a bank of drawers, wooden ends and an
// overhanging top. The sprites show both facings. The back is plain wood.
import {board, cover, east, halved, paneled, south, stud} from './cabinet-parts.js';

const L=23, D=14;

function sideboard(k,shape) {
    halved(k,shape,on=>{
        cover(k,[-23.9,0,10.2],[23.9,D+.9,11],'top');
        on(-22,22,()=>board(k,[-22,.4,.9],[22,D-.8,10.2],'line','lrt'));
        for (const s of [-1,1]) on(s*L-.1,s*L+.1,()=>{
            const x=s*(L-.5);
            for (const y of [.6,D-.5]) board(k,[x-.6,y-.6,0],[x+.6,y+.6,10.2],'wood','bt');
            board(k,[Math.min(s*22,s*22.7),1.2,.9],[Math.max(s*22,s*22.7),D-1.1,10.2],'end',s<0 ? 'rkft' : 'lkft');
        });
        for (const s of [-1,1]) on(s*8,s*21.8,()=>{
            paneled(k,[Math.min(s*8,s*21.8),1.3],[Math.max(s*8,s*21.8),9.9],D-.8,'front');
            stud(k,s*10,D-.35,5.4,.85,'knob');
        });
        // Three drawers share the middle. Their knobs belong to the right half, as
        // in the sprites, so the seam does not cut them.
        for (const z of [1.3,4.25,7.2]) {
            on(-7.6,7.6,()=>board(k,[-7.6,D-.8,z],[7.6,D-.3,z+2.7],'front','k'));
            on(.05,1.75,()=>stud(k,.9,D-.3,z+1.35,.85,'knob'));
        }
    });
}

const l={part:'l'}, r={part:'r'};
export default {
    name:'Painted sideboard',
    placed:20,
    copies:[
        {cells:{'05F128':[0,0,0]},shape:l,...south(24)},{cells:{'05F129':[0,0,0]},shape:r,...south(0)},{cells:{'14F35':[0,0,0]},shape:r,...south(0)},
        {cells:{'05F130':[0,1,0],'05F131':[0,0,0]},...east(24)},{cells:{'50F100':[0,1,0],'50F101':[0,0,0]},...east(24)},
    ],
    look:{top:98,line:200,front:100,wood:173,end:117,knob:231},
    surface:key=>key==='wood' || key==='end' ? 'wood' : key==='knob' ? 'chrome' : 'paint',
    build:sideboard,
};

// A counter-top mixer: a tall motor block with four round knobs on top and one
// or two steel cylinders at +y, on a plate with a rounded nose. The plate
// reaches down to a belt.
import {soft} from '../machines.js';

function mixer(k,twin) {
    const nose=(w,z)=>[[-w,-10],[w,-10],...Array.from({length:9},(_,i)=>{ const a=i*Math.PI/8; return [w*Math.cos(a),4.8+w*Math.sin(a)]; })].map(([x,y])=>[x,y,z]);
    k.loft([nose(4.7,-2),nose(4.7,.7),nose(4.3,1)],'body');
    soft(k,[-3.9,-9.5,.9],[3.9,1.8,8],.9,'body',{e:.6});
    k.box([-2.4,1.6,1],[2.4,2.6,6.4],'dark',.2);
    for (const [x,y] of [[-2,-7.2],[2,-7.2],[-2,-1.6],[2,-1.6]]) k.lathe([[1,7.95],[1,8.3],[.8,8.45],[0,8.45]],'dark',{at:[x,y],sides:3});
    for (const x of twin ? [-2,2] : [0]) {
        const r=twin ? 1.95 : 2.7;
        k.lathe([[r+.25,.95],[r+.25,1.3],[r,1.4],[r,6.6],[r*.85,7.1],[r*.45,7.4],[0,7.5]],'steel',{at:[x,5],sides:5});
        k.lathe([[r+.04,5.2],[r+.14,5.3],[r+.04,5.4]],'dark',{at:[x,5],sides:5});
    }
}

const ochre={body:170};

export default {
    name:'Cylinder mixer',
    placed:11,
    copies:[
        {cells:{'21F175':[0,0,0]},at:[12.5,14.3],yaw:0,shape:true,look:{body:238}},
        {cells:{'21F179':[0,0,0]},at:[14,14],yaw:350,shape:false,look:ochre},
        {cells:{'21F180':[0,0,0]},at:[14,14],yaw:37,shape:false,look:ochre},
    ].map(copy=>({...copy,look:{dark:132,steel:236,...copy.look}})),
    surface:key=>({dark:'matte',steel:'steel'})[key] ?? 'paint',
    build:mixer,
};

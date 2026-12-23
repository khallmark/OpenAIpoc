// A cleaning robot with a domed helmet and two probes on a flared foot, fed by
// a hose. scenery.js draws the same machine on the assembly line.
import {arm, bead, block, claw} from './robot-parts.js';

// Helmet, face opening and probes, standing on a collar at height z.
export function dome(k,z) {
    k.lathe([[2.4,z],[3,z+.4],[2.9,z+1.6]],'collar',{sides:5});
    block(k,[-1.4,2,z+.35],[1.4,3.2,z+1.3],'face');
    k.lathe([[2.8,z+1.5],[3.3,z+1.9],[3.25,z+3],[2.7,z+4.3],[1.5,z+5.25],[0,z+5.55]],'glass',{sides:5});
    for (const s of [-1,1]) {
        k.tube([[s*3,0,z+2],[s*5.6,0,z+2.3]],.32,'collar',3);
        bead(k,[s*6,0,z+2.35],1.05,'probe');
    }
}

function cleaner(k) {
    k.within(([x,y,z])=>[x,y,z*.92],()=>{
        // The foot reaches forward like a vacuum head.
        k.loft([[0,3.9,4.6,.6],[.9,3.9,4.5,.6],[2.6,2.8,3.1,.3],[4.4,1.5,1.5,0]].map(([z,w,d,y])=>Array.from({length:16},(_,i)=>{
            const a=i*Math.PI/8;
            return [w*Math.cos(a),y+d*Math.sin(a),z];
        })),'foot');
        k.lathe([[1.5,4.2],[1.75,7.6],[2.3,8.3]],'post',{sides:4});
        k.lathe([[2.2,8.1],[3.3,8.7],[3.4,9.5],[3.05,9.7],[3.5,9.9],[3.5,12.5],[2.3,13.6]],'torso',{sides:5,squash:[1,.9]});
        block(k,[-1.7,2.2,11],[1.7,3.4,12.4],'panel');
        for (const x of [-.9,0,.9]) bead(k,[x,3.4,11.7],.35,x ? 'probe' : 'button');
        dome(k,13.5);
        for (const s of [-1,1]) bead(k,[s*3.3,0,12.6],1.15,'torso');
        arm(k,[[-3.4,0,12.6],[-5.6,2.2,12.3],[-6.4,5.4,11.2]],.62,'torso','collar');
        claw(k,[-6.4,5.4,11.2],[-.25,.97],2.4,'torso');
        arm(k,[[3.4,0,12.6],[4.8,.4,10],[4.2,1.8,7.7]],.62,'torso','collar');
        claw(k,[4.2,1.8,7.7],[0,1],1.6,'torso');
        k.tube([[1.6,-2.4,9.2],[3.4,-4.4,8.8],[4.4,-5.3,6.8],[4.1,-5,4.6],[2.9,-3.6,2.9],[1.7,-2,2.2]],.62,'hose',4);
    });
}

export default {
    name:'Helmet cleaner',
    placed:22,
    copies:[{cells:{'15F119':[0,0,0]},at:[16.6,14.5]},{cells:{'50F114':[0,0,0]},at:[16.6,14.5]},
        {cells:{'35F9':[0,0,0]},at:[13.5,12.5],look:{foot:230,post:100,torso:223,panel:101,button:186,collar:237,face:219,glass:225,probe:110,hose:227}}],
    look:{foot:230,post:100,torso:222,panel:200,button:186,collar:108,face:95,glass:123,probe:110,hose:104},
    surface:key=>({post:'paint',torso:'paint',collar:'steel',hose:'leather',glass:'glaze',probe:'glaze',foot:'paint'})[key] ?? 'plastic',
    build:cleaner,
};

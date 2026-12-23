// A carved wooden settee with grey upholstery, tall knobbed corner posts and
// gilded feet.
import {each, rounded, slab} from './sofa-parts.js';

function settee(k) {
    slab(k,rounded([-6,4],[6.3,5.2],.4),[-11,11],'wood',{ease:.4});
    slab(k,rounded([-4.8,5],[5.3,6],.8),[-9.9,9.9],'cloth',{ease:.8});
    each(s=>{
        const x=[s*11.6,s*9.9].sort((a,b)=>a-b);
        k.box([x[0],-6.7,0],[x[1],-5,11.4],'wood',.3);
        k.box([x[0]-.25,-7,11.4],[x[1]+.25,-4.7,13.8],'wood',.7);
        k.tube([[s*10.4,5.5,4.2],[s*10.8,6,3],[s*10.3,5.4,1.5]],[.95,.8,.5],'wood',3);
        k.tube([[s*10.3,5.4,1.6],[s*10.4,5.5,.7],[s*10.8,6,.35]],[.5,.42,.55],'gilt',3);
    });
    // An arched back: a wooden frame round a padded panel, with a black board behind.
    const arch=[[-1,6],[1,6],[1,10.9],[.55,11.9],[0,12.3],[-.55,11.9],[-1,10.9]];
    const ring=(w,by,y)=>arch.map(([u,z])=>[u*w,y,z+(z>9 ? -by : by)]);
    const rings=[ring(10,0,-6.4),ring(10,0,-5.1),ring(9.2,.65,-5.1),ring(8.6,1,-4.5)];
    rings.slice(1).forEach((r,i)=>r.forEach((p,j)=>{
        const n=(j+1)%r.length, q=rings[i];
        k.face([q[j],q[n],r[n],p],[0,i ? -8 : -5.8,9],i>1 ? 'cloth' : 'wood');
    }));
    k.face(rings[3],[0,-8,9],'cloth');
    k.face(rings[0],[0,0,9],'board');
}
const seat=(tag,yaw,at)=>({cells:{[tag]:[0,0,0]},yaw,at});
export default {
    name:'Gilt settee',
    placed:62,
    copies:[seat('07F66',270,[14.5,12]),seat('07F67',0,[12,15.5]),seat('07F68',90,[14,12])],
    look:{wood:176,cloth:221,gilt:169,board:244},
    surface:key=>({wood:'wood',cloth:'fabric',gilt:'gold',board:'matte'})[key],
    build:settee,
};

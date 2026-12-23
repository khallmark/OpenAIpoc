// A flat printer: a wide lid over a slim body, with a dark tray at +y and a
// pale one behind. It looks like the photocopier's small sibling, without legs.
import {oblong} from '../machines.js';

// Small and hidden parts go without the beveled edges of k.box.
const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

function printer(k) {
    const ring=(w,d,z,r=.8)=>oblong(w,d,r,2).map(([a,b])=>[a,b,z]);
    for (const x of [-6,6]) for (const y of [-5.2,5.2]) k.lathe([[.7,0],[.6,.4]],'dark',{at:[x,y],sides:3});
    k.loft([ring(7.3,6.7,.3),ring(7.5,6.9,.5),ring(7.5,6.9,1.9),ring(7.2,6.6,2)],'body');
    k.loft([ring(7.1,6.5,1.95),ring(7.1,6.5,2.25)],'dark',{caps:false});
    k.loft([ring(7.4,6.8,2.2),ring(7.7,7.1,2.4),ring(7.7,7.1,3.3),ring(7.4,6.8,3.6),ring(6.8,6.2,3.7)],'body');
    for (const [s,ink] of [[1,'well'],[-1,'paper']]) {
        const box=(x,a,z,X,b,Z,c)=>block(k,[x,Math.min(s*a,s*b),z],[X,Math.max(s*a,s*b),Z],c);
        // The mouth, then a shallow tray with raised edges.
        box(-5.1,6.7,.9,5.1,7,1.8,'dark');
        box(-5,6.8,.5,5,10.2,.8,ink);
        for (const x of [-5.4,5]) box(x,6.8,.4,x+.4,10.4,1.25,'body');
        box(-5.4,10.1,.4,5.4,10.5,1.25,'body');
    }
    // Status strip along the front of the lid.
    block(k,[-4.6,7,2.6],[4.6,7.2,3],'paper');
}

export default {
    name:'Sheet printer',
    placed:25,
    copies:[
        {cells:{'21F169':[0,0,0]},at:[12.5,11.5],yaw:0},
        {cells:{'21F170':[0,0,0]},at:[12.1,13.5],yaw:56},
    ],
    look:{body:230,dark:240,well:52,paper:221},
    surface:key=>({dark:'matte',paper:'paper'})[key] ?? 'plastic',
    build:printer,
};

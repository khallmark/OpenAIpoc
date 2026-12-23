// A green teaching machine with a screen for a face, sitting on a wooden box with
// its two legs hanging down the front. The back and the far side are inferred.
import {frame, flat, on} from '../machines.js';
import {limb} from './parts.js';

function robot(k) {
    // The box, with a shallow recess behind the legs.
    k.box([-10.2,-6,0],[10.2,3.4,6.6],'box');
    k.box([-10.2,3.3,0],[-5.2,6,6.6],'box');
    k.box([4.6,3.3,0],[10.2,6,6.6],'box');
    k.box([-10.4,-6.2,6],[10.4,6.2,6.75],'box');
    k.face([[-5.2,3.43,.2],[4.6,3.43,.2],[4.6,3.43,6],[-5.2,3.43,6]],[0,0,3],'dark');
    k.at([-.3,.4],-14,()=>{
        // The head narrows upward and leans back.
        const ring=(w,y,Y,z)=>[[-w,y,z],[w,y,z],[w,Y,z],[-w,Y,z]];
        k.loft([ring(8.2,-5.6,6.2,6.7),ring(8.4,-5.8,6.4,6.95),ring(8.4,-5.8,6.4,7.7),ring(5.3,-4.3,.2,13.1),ring(4.9,-4,-.2,13.35)],'shell');
        // Draw on the sloping front, from its foot at y 6.4 to its top at .2.
        const [a,b]=[-6.2,5.4*k.tall], n=Math.hypot(a,b);
        on(k,[0,3.3,10.4],[1,0,0],[0,a/n,b/n],()=>{
            const side=t=>6.85-1.55*t/(n/2), t=n/2-.9;
            const plate=(low,high,ink,lift,inset=0)=>flat(k,[[-side(low)+1+inset,low],[side(low)-1-inset,low],[side(high)-1-inset,high],[-side(high)+1+inset,high]],ink,lift);
            plate(-t,t,'edge',.08);
            plate(-t+.35,t-2.9,'screen',.14,.35);
            plate(t-2.7,t-.25,'pale',.14,.35);
            // Two round eyes on the pale strip.
            for (const x of [-2,2]) k.within(([u,v,z])=>[x+u,t-1.45+v,z],()=>
                k.lathe([[1.05,.05],[1.05,.3],[.8,.42],[.65,.3],[0,.3]],band=>band<3 ? 'edge' : 'eye',{sides:6}));
        });
    });
    for (const x of [-2.6,1.4]) {
        limb(k,[[x,5.1,11.2,.75],[x-.1,5.3,8,.62],[x,5.2,5.2,.75],[x,5,2,.7]],7,'leg',8);
        limb(k,[[x,4.6,1.15,1.1],[x,6.2,1.1,1.2],[x,7.5,.95,.9]],5,'leg',10);
    }
}

export default {
    name:'Teaching robot',
    placed:13,
    copies:[{cells:{'04F15':[0,0,0]},at:[13.6,13.8]}],
    look:{box:119,dark:134,shell:225,edge:104,screen:39,pale:234,eye:134,leg:225},
    surface:key=>({box:'wood',dark:'matte',screen:'glass',eye:'glass'})[key] ?? 'plastic',
    build:robot,
};

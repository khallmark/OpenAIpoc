// A black drum stool on one bent chrome tube. The recycling plants hold a
// larger broken one: its frame still stands, and the torn seat has tipped off it.
import {sized} from './chair-parts.js';
import {pick} from './surface.js';

// The tube rises at the back on both sides and loops forward over the floor.
const frame=[[-2.9,-1.3,6.4],[-2.9,-1.3,.8],[-2.9,-.8,.35],[-2.9,1.9,.35],[-2.4,2.5,.35],[2.4,2.5,.35],[2.9,1.9,.35],[2.9,-.8,.35],[2.9,-1.3,.8],[2.9,-1.3,6.4]];

function seat(k,torn) {
    // Black vinyl over a gilt band. A tear leaves a wedge out of the pad.
    const drum=[[0,6.2],[3.6,6.2],[3.85,6.35],[3.9,6.8],[4,6.95],[3.95,7.4],[3.4,7.8],[0,7.9]];
    const ink=band=>band===2 ? 'band' : 'pad';
    if (!torn) return k.lathe(drum,ink,{sides:10});
    const n=18, open=.62, at=(r,z,j)=>{
        const a=open/2+(2*Math.PI-open)*j/n-2.2;
        return [r*Math.cos(a),r*Math.sin(a),z];
    };
    const inside=[0,0,7];
    for (let j=0;j<n;j++) for (let i=1;i<drum.length;i++) {
        const [[r,z],[R,Z]]=[drum[i-1],drum[i]];
        k.face([at(r,z,j),at(r,z,j+1),at(R,Z,j+1),at(R,Z,j)],at(2.5,7,j+.5),ink(i-1));
    }
    // Foam shows on both sides of the tear, with the seat plate between them.
    for (const j of [0,n]) k.face(drum.map(([r,z])=>at(r,z,j)),at(2.5,7,j ? n-2 : 2),'foam');
    for (const [j,m] of [[0,1.2],[n,n-1.2]]) k.face([at(.3,7.93,j),at(3.4,7.83,j),at(3.4,7.83,m),at(.3,7.93,m)],[0,0,0],'foam');
    const a=-2.2, turn=([x,y,z])=>[x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a),z];
    k.within(turn,()=>k.box([1.4,-.45,6.6],[3.5,.45,7.3],'chrome',.1));
}

function stool(k,broken) {
    k.tube(frame,.42,'chrome',3);
    if (!broken) return seat(k);
    k.within(([x,y,z])=>{
        // The seat, drawn larger than its frame, has slid forward and tips down.
        const a=30*Math.PI/180, h=(z-7)*k.tall*1.35, c=Math.cos(a), s=Math.sin(a), v=y*1.35;
        return [x*1.35-3,v*c+h*s+2.2,6.8+(h*c-v*s)/k.tall];
    },()=>seat(k,true));
}

export default {
    name:'Sled stool',
    placed:151,
    copies:[{cells:{'08F222':[0,0,0]},at:[12,14]},{cells:{'33F193':[0,0,0]},at:[14.75,14.25],shape:'broken'}],
    look:{pad:243,band:159,foam:117,chrome:235},
    surface:pick({pad:'leather',band:'gold',foam:'matte'},'chrome'),
    soft:true,
    build:(k,shape)=>sized(k,shape ? 1.3 : 1,()=>stool(k,shape)),
};

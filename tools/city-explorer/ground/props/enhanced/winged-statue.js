// Two weathered winged figures from the slums: one lands on a rock on one foot,
// the other sits on a draped block. Torso and head are those of park-statue.js
// and marble-bust.js. The sprites show them from their right, with the wings
// swept behind; the far wing, the faces and the hands are inferred.
import {limb, smooth} from './parts.js';
import {body} from './park-statue.js';
import {rows, skin} from './marble-bust.js';

// Hair over that head: [height, half width, front, back], and where it starts,
// from the brow round to the nape.
const locks=[[9,4.3,4.8,5.2],[13,5.9,5.9,6.9],[16.5,6.5,6.1,7.7],[19,6.7,6.3,7.9],[21.4,6.1,5.8,7.2],[23.1,4.2,3.9,5],[24.2,.3,.3,.3]];
const fewer=rows.filter((h,i)=>h>=7.3 && i%2===0);

// Head and torso at the park statue's own size: hips at 27, crown at 60.
function upper(k,look) {
    body(k);
    const size=.7, base=49.3-7.3*size;
    k.within(([x,y,z])=>[x*size-.7,y*size+.1,(z-2.5)*size+base/k.tall],()=>k.at([0,0],look,()=>{
        skin(k,fewer,20);
        k.loft([0,.2,.42,.62,.8,.92,1].map((t,n)=>Array.from({length:16},(_,i)=>{
            const a=i*Math.PI/8, c=Math.cos(a), low=13.6+3.9*c-(c<0 ? 1.6*c*c : 0), h=low+(24.2-low)*t;
            const [,w,front,rear]=smooth(locks,h), curl=n%6 ? 1+.05*(i%2 ? 1 : -1) : .93;
            return [w*Math.sin(a)*curl,(c>0 ? front : rear)*c*curl,2.5+h/k.tall];
        })),'hair');
    }));
}

// One wing: a bony leading edge and long feathers. Points are [back, height].
function wing(k,side,{edge,tips,spread}) {
    const at=([b,h],out=0)=>[side*(3+b*spread+out),-2.6-b,h/k.tall];
    limb(k,edge.map(([b,h],i)=>[...at([b,h]).slice(0,2),h,[1.5,1.9,1.4,.7][i]]),7,'wing',6);
    const curve=edge.map((p,i)=>[i,...p]);
    tips.forEach((tip,i)=>{
        const t=.35+i/(tips.length-1)*(edge.length-1.4), [,b,h]=smooth(curve,t), w=2.1, lift=.25+.12*(i%2);
        // Each feather is a flat leaf with a raised quill.
        const way=[tip[0]-b,tip[1]-h], n=Math.hypot(...way), over=[-way[1]/n*w,way[0]/n*w];
        const spot=(f,s,out)=>at([b+way[0]*f+over[0]*s,h+way[1]*f+over[1]*s],out);
        const ring=(f,s)=>[spot(f,-s,0),spot(f,0,lift+.25),spot(f,s,0),spot(f,0,-lift-.25)];
        k.loft([ring(0,.7),ring(.6,1),ring(.88,.75),ring(1,.15)],i%2 ? 'wing' : 'feather');
    });
}

function rock(k,rings) {
    const sides=11;
    k.loft(rings.map(([r,z,x=0,y=0],n)=>Array.from({length:sides},(_,i)=>{
        const a=i*2*Math.PI/sides, q=r*(1+.09*Math.sin(i*2.3+n*.35));
        return [x+q*Math.cos(a),y+q*Math.sin(a),z];
    })),'rock');
}

function landing(k) {
    rock(k,[[5.2,0],[5,1.1],[4.3,2.3],[3.1,3.2],[1.9,3.6]]);
    const s=.38;
    k.within(([x,y,z])=>[x*s+.9,y*s-.3,z*s+3.35],()=>{
        upper(k,18);
        limb(k,[[-3.3,-.3,27,3.5],[-3.4,.6,18.6,2.7],[-3.2,-.2,12,2.35],[-3,-1.1,4.5,1.45],[-3,-1.1,1.6,1.5]],9,'stone',9);
        limb(k,[[-3,-2.2,1.2,1.4],[-3.2,1.2,1.1,1.6],[-3.5,4.6,.8,1.1]],4,'stone',8);
        // The other leg trails behind, bent at the knee.
        limb(k,[[2.9,-.3,27,3.5],[3.8,2.6,19.6,2.8],[4,3,16.8,2.35],[4.3,-1.6,14.6,2.3],[4.6,-7.4,13.4,1.5],[4.7,-10,13,1.35],[4.7,-12.4,11.2,1.1],[4.7,-13.6,9.4,.7]],12,'stone',9);
        limb(k,[[-5,0,46.4,2.2],[-7.4,0,46,2.7],[-9.6,-.3,41.4,2.1],[-10.2,1.6,36.6,1.7],[-9.4,5.4,33.4,1.3],[-8.8,8.4,32,1]],10,'stone',9);
        limb(k,[[4.2,0,46.2,2.2],[6.6,0,45.6,2.7],[9,-1.2,40.6,2.1],[10.4,-2,35.4,1.7],[11,-.6,30.4,1.3],[11,.6,27.4,1]],10,'stone',9);
        // A cloth about the hips.
        k.loft([[6.6,29.6],[7.5,28],[7.6,24.5],[7.2,20.5]].map(([r,h],n)=>Array.from({length:14},(_,i)=>{
            const a=i*Math.PI/7, q=r+(n ? .4*n/2*(i%2 ? 1 : -1) : 0); return [q*Math.cos(a)-.3,q*.78*Math.sin(a)-.2,(h+(n===3 ? 1.6*Math.cos(a) : 0))/k.tall];
        })),'drape');
        for (const side of [-1,1]) wing(k,side,{edge:[[0,42],[4,52],[9,58],[14,55]],tips:[[5,34],[8,29],[11,26],[14,27],[16,33],[17,40]],spread:.3});
    });
}

function seated(k) {
    // The block runs out into a low step on one side.
    rock(k,[[7.6,0,1.2,-.4],[7.5,1.2,1,-.4],[6.6,3.4,.2,-.8],[6,5.6,0,-1],[5,6,0,-1]]);
    k.box([4,-3.2,0],[11.6,3,1.5],'rock',.6);
    const s=.42;
    // A long skirt falls from the lap over the knees.
    k.loft([[5.9,5.4,2.4,.2],[5.6,5,2.3,2],[5.1,4.6,2,4.4],[4.8,4.4,1.5,6.3],[4.2,3.8,.6,7.5],[2.9,2.4,-.6,8.3]].map(([a,b,y,z],n)=>Array.from({length:22},(_,i)=>{
        const u=i*Math.PI/11, fold=1+(n<4 ? .07-.012*n : 0)*(i%2 ? 1 : -1), q=v=>Math.sign(v)*Math.abs(v)**.8;
        return [a*fold*q(Math.cos(u)),y+b*fold*q(Math.sin(u)),z];
    })),'drape');
    k.within(([x,y,z])=>[x*s,y*s-.6,z*s+7.4-25*s/k.tall],()=>{
        upper(k,14);
        limb(k,[[-5,0,46.4,2.2],[-7.4,0,46,2.7],[-9.8,.6,41,2.1],[-10.2,3,35.6,1.7],[-7.6,7.6,32,1.35],[-5,9.8,30.4,1.05]],10,'stone',9);
        limb(k,[[4.2,0,46.2,2.2],[6.6,0,45.6,2.7],[9.6,-1.8,41,2.1],[11.4,-2.6,36,1.7],[11,-.4,30.6,1.35],[10.6,1.4,27.6,1.05]],10,'stone',9);
        wing(k,1,{edge:[[0,41],[8,42],[16,37],[23,29]],tips:[[6,24],[11,18],[16,14],[21,12],[25,14],[27,20]],spread:.34});
        wing(k,-1,{edge:[[0,42],[7,49],[14,50],[20,46]],tips:[[8,31],[12,27],[16,25],[20,26],[23,30],[25,35]],spread:.3});
    });
}

const look={stone:95,hair:117,wing:113,feather:18,rock:118,drape:171};
export default {
    name:'Winged statue',
    placed:11,
    copies:[
        {cells:{'28F201':[0,0,0]},shape:'landing',at:[12.4,16.3],look:{...look,hair:89}},
        {cells:{'28F203':[0,0,0]},shape:'seated',at:[9.4,15.8],look},
    ],
    look,
    // Anything unnamed is the borrowed head.
    surface:key=>['hair','rock','wing','feather','drape'].includes(key) ? 'matte' : ['matte',95],
    soft:true,
    build:(k,pose)=>(pose==='seated' ? seated : landing)(k),
};

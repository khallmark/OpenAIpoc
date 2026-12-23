// A blue two-tile reception desk with a keyboard tray. Each half is its own piece,
// because a few rooms hold a half without its partner.
import {cap, mirrored, snug, sweep} from './counter-runs.js';

// The right half of a desk whose back is to the north, with an arm down the east side.
const outer=[[-12,-12],[-2,-12],[5,-12],[10.5,-12],[12,-10.5],[12,2],[12,12]];
const inner=[[-12,-6],[-2,-6],[3,-5],[6.5,-3],[8,-1.2],[9.5,3],[9.5,12]];

function half(k) {
    // Move in from one side toward the other by a true distance.
    const ring=profile=>outer.map((a,n)=>{
        const b=inner[n], size=Math.hypot(b[0]-a[0],b[1]-a[1]), way=[0,1].map(i=>(b[i]-a[i])/size);
        // The square ends keep their insets square too.
        return profile.map(([d,z,near])=>[...(near ? b.map((v,i)=>v-d*way[i]) : a.map((v,i)=>v+d*way[i])),z]);
    });
    const solid=(profile,ink,end)=>{
        const r=ring(profile);
        sweep(k,r,ink);
        cap(k,r[0],[-1,0],end);
        cap(k,r.at(-1),[0,1],end);
    };
    solid([[.35,0,1],[.35,0],[.35,8,0],[.35,8,1]],(j,i)=>j===1 && i===3 ? 'post' : 'panel','panel');
    for (const [z,Z] of [[0,.8],[6.8,8]]) solid([[.6,z],[.12,z],[.12,Z],[.6,Z]],'trim','trim');
    solid([[.05,8,1],[.05,8],[0,8.15],[0,8.4],[.2,8.55],[.2,8.55,1],[0,8.4,1],[0,8.15,1]],'top','top');

    // The tray hangs from the inner side and slopes to the clerk.
    const drop=y=>8.25-(y+6.4)*.1, slab=(x,X,y,Y,h,H,ink)=>
        k.prism([[y,drop(y)+h],[Y,drop(Y)+h],[Y,drop(Y)+H],[y,drop(y)+H]],'x',x,X,ink);
    slab(-12,3.5,-6.4,.8,-.8,0,'tray');
    slab(-12,-4.2,-5.4,-.4,0,.3,'keyboard');
    for (let row=0;row<3;row++) for (let i=0;i<4;i++) {
        const x=-11.8+i*1.9+(row===1 ? -.1 : 0), y=-5+row*1.5;
        slab(x,x+1.5,y,y+1.15,.3,.55,'key');
    }
    slab(-3.2,2.6,-5.4,-.4,0,.12,'pad');
}

const at=(tag,yaw,shape)=>({cells:{[tag]:[0,0,0]},yaw,shape});
export default {
    name:'Reception desk',
    placed:86,
    copies:[
        at('06F28',0,'right'), at('06F96',0,'left'), at('06F79',90,'right'), at('06F27',90,'left'), at('08F57',90,'left'),
        at('06F77',180,'right'), at('08F54',180,'right'), at('06F78',180,'left'), at('08F55',180,'left'),
        at('06F82',270,'right'), at('06F83',270,'left'),
    ],
    look:{panel:248,post:204,trim:160,top:234,tray:28,keyboard:41,key:122,pad:230},
    surface:key=>({trim:'paint',pad:'paper',keyboard:'matte'})[key] ?? 'plastic',
    build:snug((k,shape)=>shape==='left' ? mirrored(k,()=>half(k)) : half(k)),
};

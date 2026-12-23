// An adding machine: a sloped keyboard, a roller above it, a display bar on two
// posts and a crank with a red ball at -x. The keys face +y. The red one has a
// chrome side strip and no crank. The base reaches down to a belt.
import {key, slope} from '../machines.js';

const W=7.1, front=6.6;
// Small and hidden parts go without the beveled edges of k.box.
const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

function till(k,style) {
    const side=[[front,-2],[front,1.7],[front-.5,2],[-2.6,4.7],[-3,5.4],[-6,5.7],[-6.5,5.3],[-6.5,-2]];
    k.prism(side,'x',-W+.5,W-.5,'body');
    // Cheeks stand a little proud of the keyboard.
    for (const s of [-1,1]) k.prism(side.map(([y,z])=>[y+(y>0 ? .2 : -.1),z>0 ? z+.3 : z]),'x',Math.min(s*(W-.7),s*W),Math.max(s*(W-.7),s*W),'cheek');
    block(k,[-W+1,front-.3,.2],[W-1,front+.15,1.3],'gap');
    slope(k,[front-.6,1.95],[-2.5,4.65],h=>{
        block(k,[-5.8,-h+.5,-.1],[5.9,h-.4,.12],'panel');
        for (let r=0;r<4;r++) {
            const y=-h+1.5+r*(2*h-2.6)/3;
            for (let c=0;c<5;c++) key(k,-5+c*1.35,y,.5,'key',.45);
            block(k,[2.1,y-.42,0],[5.6,y+.42,.28],r===3 ? 'cheek' : 'key');
        }
    });
    // The paper roller and its knobs.
    k.tube([[-W+.8,-3.3,5.6],[W-.8,-3.3,5.6]],1.05,'cheek',5);
    // Display bar.
    for (const x of [-3.4,3.4]) k.tube([[x,-5.4,5.4],[x,-5.6,7.7]],.28,'post',3);
    k.box([-W-.2,-6.4,7.4],[W+.2,-4.8,8.8],'bar',.3);
    block(k,[-W+.8,-4.85,7.7],[W-.8,-4.7,8.5],'gap');
    if (style==='red') {
        k.tube([[W+.1,4.6,2.6],[W+.1,-3.6,5.1]],.3,'post',3);
        return;
    }
    k.tube([[-W,.2,2.9],[-W-1.6,.2,2.9]],[1.25,1.05],'cheek',6);
    k.tube([[-W-1.2,.2,2.9],[-W-1.3,-.9,5.2],[-W-1.3,-1.9,7.8]],.3,'post',3);
    k.lathe([[0,7.88],[.67,8.06],[.95,8.5],[.67,8.94],[0,9.12]],'knob',{at:[-W-1.3,-2.1],sides:4});
}

const gold={body:173,cheek:170,panel:120,key:158,bar:120}, brown={body:174,cheek:170,panel:173,key:169,bar:169};

export default {
    name:'Lever till',
    placed:23,
    copies:[
        {cells:{'21F184':[0,0,0]},at:[12.5,13.5],yaw:305,look:gold},
        {cells:{'21F185':[0,0,0]},at:[13,11],yaw:270,look:brown},
        {cells:{'21F186':[0,0,0]},at:[15,13],yaw:0,look:brown},
        {cells:{'21F187':[0,0,0]},at:[14.3,12.5],yaw:210,shape:'red',look:{body:163,cheek:216,panel:134,key:68,bar:216}},
        {cells:{'21F188':[0,0,0]},at:[14.3,13],yaw:210,look:{...brown,key:236}},
        {cells:{'21F189':[0,0,0]},at:[16.5,13.5],yaw:0,look:gold},
        {cells:{'21F190':[0,0,0]},at:[12,14],yaw:270,look:{body:221,cheek:234,panel:221,key:24,bar:234}},
    ].map(copy=>({...copy,look:{gap:134,post:234,knob:216,...copy.look}})),
    surface:key=>({post:'chrome',knob:'glaze',gap:'matte',key:'plastic'})[key] ?? 'paint',
    build:till,
};

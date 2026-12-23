// A slum cot built from sticks, with a gray blanket hung along one side and a
// patterned throw across the middle, where the bed sags. The side behind the blanket is inferred.
import {build, clip} from '../../shapes.js';
import {cover, mirror, span} from './bed-parts.js';

const W=7.9, L=22, HIGH=10.6, sag=y=>2.1*(1-(y/L)**2);

// One length of the hung blanket, folded over the line at the top.
function curtain(k,from,to) {
    const n=17, fold=t=>.55*Math.sin(t*Math.PI*9)+.2*Math.sin(t*Math.PI*4+from);
    const rows=[[HIGH+.35,.15,0],[HIGH-.6,.45,.4],[7,.5,.9],[3.4,.6,1.1]];
    const at=(i,[z,out,depth])=>{ const t=i/(n-1); return [-W+out+depth*fold(t),from+(to-from)*t,z+(z<5 ? .3*fold(t*.7) : 0)]; };
    for (let j=1;j<rows.length;j++) for (let i=1;i<n;i++)
        k.sheet([at(i-1,rows[j-1]),at(i,rows[j-1]),at(i,rows[j]),at(i-1,rows[j])],fold((i-.5)/(n-1))>.1 ? 'fold' : 'gray');
    // The part that hangs over the back of the line.
    for (let i=1;i<n;i+=2) k.sheet([at(i-1,rows[0]),at(i+1,rows[0]),[-W-.45,at(i+1,rows[0])[1],8.6],[-W-.45,at(i-1,rows[0])[1],8.6]],'gray');
}

function cot(k) {
    const stick=(a,b,r=.38)=>k.tube([a,b],r,'stick',3);
    mirror(t=>{
        stick([-W,t*L,0],[-W,t*L,HIGH+.6],.45);
        stick([W,t*L,0],[W,t*L,7.2],.45);
        stick([-W,t*L,6.7],[W,t*L,6.5]);
        k.box([-W+.3,t*(L-.4)-.35,2.6],[W-.3,t*(L-.4)+.35,4.1],'plank');
    });
    stick([-W,-L-.3,HIGH],[-W,L+.3,HIGH],.3);
    const ys=span(7,t=>(t*2-1)*(L-.9));
    mirror(s=>k.tube([-L,...ys.slice(1,-1),L].map(y=>[s*(W-.2),y,2.6-sag(y)]),.42,'stick',3));
    k.loft(ys.map(y=>[[-W+.4,2.7],[W+.1,2.7],[W+.2,4.2],[W-.3,4.6],[-W+.8,4.6],[-W+.4,4.2]].map(([x,z])=>[x,y,z-sag(y)])),'sheet');
    // The mattress shows its cut end where a map leaves a half on its own.
    mirror(t=>k.face([[-W+.4,t*.01,.6],[W+.1,t*.01,.6],[W-.3,t*.01,2.5],[-W+.8,t*.01,2.5]],[0,t,1.5],'sheet'));

    // The throw hangs over the open side.
    const line=h=>[[-W+.3,4.5+h],[-3,4.7+h],[3,4.7+h],[W-.2,4.6+h],[W+.45,4.1+h],[W+.5,2.4]];
    const stripes=[[-4.6,'pink'],[-3.7,'peach'],[-2,'olive'],[-.9,'brown'],[1.2,'olive'],[2.4,'peach'],[3.8,'pink'],[4.7]];
    cover(k,stripes.map(([y],i)=>[y,line(i%7 ? .22 : .02).map(([x,z])=>[x,z-sag(y)])]),band=>stripes[band][1]);

    curtain(k,-L+.6,-.9);
    curtain(k,.9,L-.6);
    // A scrap of cloth pegged over the line where the two halves meet.
    const scrap=[[-W-.75,8.9],[-W-.55,HIGH+.55],[-W+.55,HIGH+.55],[-W+1,9.2]];
    for (let i=1;i<4;i++) k.sheet([[scrap[i-1][0],-2.3,scrap[i-1][1]],[scrap[i][0],-2.3,scrap[i][1]],[scrap[i][0],2.1,scrap[i][1]],[scrap[i-1][0],2.1,scrap[i-1][1]]],'scrap');
}

// The head half (side -1) or the foot half (1) of the whole cot.
function half(k,side) {
    if (!side) return cot(k);
    for (const {points,normal:[a,b,c],ink} of build(cot,undefined,true)[0].faces) {
        const poly=clip(points,1,side*1e-6,side);
        if (poly.length<3) continue;
        const middle=[0,1,2].map(i=>poly.reduce((n,p)=>n+p[i],0)/poly.length);
        k.face(poly,[middle[0]-a,middle[1]-b,middle[2]-c/k.tall],ink);
    }
}

// One map lays two foot halves end to end, so each half is its own piece and
// `placed` counts halves.
const head={shape:-1}, foot={shape:1};
export default {
    name:'Curtained cot',
    placed:129,
    copies:[
        {cells:{'28F183':[0,0,0]},...head,at:[9,24]},
        {cells:{'28F184':[0,0,0]},...foot,at:[9,0]},
        {cells:{'28F185':[0,0,0]},...foot,at:[24,11],yaw:90},
        {cells:{'28F186':[0,0,0]},...head,at:[0,11],yaw:90},
    ],
    look:{stick:180,plank:117,sheet:20,gray:45,fold:48,scrap:171,pink:113,peach:95,olive:175,brown:117},
    surface:key=>key==='stick' || key==='plank' ? 'wood' : 'fabric',
    build:half,
};

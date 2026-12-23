// A low oval table with a glass pane in a wooden rim. The maps lay it as two
// halves, so one half meets the next piece at its straight side.
import {oval} from './table-parts.js';

const E=11.999;

// The rim is swept round the outline: each section lies along the way inward.
function rim(k, half, long, z) {
    const n=16, out=oval(half,long,n,2.8), inner=oval(half-2.3,long-2.3,n,2.8);
    const ring=out.map((p,i)=>{
        const at=(t,h)=>[p[0]+(inner[i][0]-p[0])*t,p[1]+(inner[i][1]-p[1])*t,h];
        return [at(.12,z-1.1),at(0,z-.75),at(0,z-.3),at(.14,z),at(.9,z),at(1,z-.2),at(1,z-1.1)];
    });
    k.loft(ring,(_,j)=>j<2 || j>4 ? 'side' : 'rim');
    // The pane is laid in strips, or its shading would fan out from one corner.
    for (const [h,way] of [[z-.3,-1],[z-.6,1]]) for (let i=0;i<n/2;i++) {
        const strip=[inner[i],inner[i+1],inner[n-i-1],inner[n-i]].map(([x,y])=>[x,y,h]);
        k.face(strip,[0,strip[1][1],h+way],'glass');
    }
    const [a,b]=[inner[0],inner.at(-1)];
    k.face([[...a,z-.6],[...b,z-.6],[...b,z-.3],[...a,z-.3]],[0,0,z],'glass');
}
const leg=(k,x,y,z)=>k.tube([[x,y,z],[x*1.06,y+.5,.12]],[1.15,.85],'leg',4);

function half(k) {
    rim(k,11.2,23.3,5.4);
    for (const x of [-7,7]) leg(k,x,6.4,4.4);
}

// The slum tables have lost legs. One lies with its far end on the floor and the
// rim there split open, the other has rolled over onto one long side.
function wreck(k, shape) {
    const whole=(half,long)=>{
        for (const yaw of [0,180]) k.at([0,0],yaw,()=>k.within(([x,y,z])=>[x,y+E,z],()=>rim(k,half,long,0)));
    };
    const stump=(...path)=>k.tube(path,[.9,.7],'leg',4);
    if (shape==='slumped') k.within(([x,y,z])=>[y,-x,z+1.2+(22-y)*.1],()=>{
        whole(10.8,23.3);
        for (const x of [-6,6]) stump([x,-13,-.8],[x*1.05,-13.6,-4.6]);
    });
    else k.within(([x,y,z])=>{
        const a=-14*Math.PI/180, h=z*k.tall;
        return [x*Math.cos(a)-h*Math.sin(a),y,3.6+(h*Math.cos(a)-x*Math.sin(a))/k.tall];
    },()=>{
        whole(9.6,22.6);
        stump([6.2,14,-.8],[7,14.6,-5]);
        stump([6.2,-14,-.8],[8.8,-17,-4]);
    });
}

const brown={rim:179,side:93,glass:223,leg:246}, orange={rim:161,side:170,glass:223,leg:170}, tan={rim:170,side:203,glass:223,leg:170};
export default {
    name:'Glass coffee table',
    placed:179,
    copies:[
        ...[['01F69',2,0],['14F44',2,0],['15F175',4,0],['05F138',0,0],['01F70',2,180],['05F139',0,180],['15F176',4,180],
            ['01F67',2,90],['15F173',2,90],['05F140',0,90],['14F46',0,90],['01F68',2,-90],['05F141',0,-90]]
            .map(([tag,z,yaw])=>({cells:{[tag]:[0,0,0]},at:[12,12,z],yaw,look:brown})),
        {cells:{'28F26':[0,0,0],'28F27':[1,0,0]},shape:'slumped',look:orange},
        {cells:{'28F29':[0,0,0],'28F28':[0,1,0]},shape:'tipped',look:tan},
    ],
    surface:key=>key==='glass' ? 'glass' : 'wood',
    build:(k,shape)=>shape ? wreck(k,shape) : half(k),
};

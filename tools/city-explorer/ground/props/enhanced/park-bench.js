import {inset} from '../seating.js';
import {relief} from './parts.js';
import {pick} from './surface.js';

const sides=[-1,1];

// The flat ring between a star-shaped outline and a convex hole, both [y,z]
// round the same center: each ray through a corner of either splits it.
function around(outline,hole,center) {
    const angle=([y,z])=>Math.atan2(z-center[1],y-center[0]);
    const hit=(polygon,a)=>{
        const d=[Math.cos(a),Math.sin(a)];
        for (let i=0;i<polygon.length;i++) {
            const p=polygon[i], q=polygon[(i+1)%polygon.length], e=[q[0]-p[0],q[1]-p[1]], w=[p[0]-center[0],p[1]-center[1]];
            const den=d[0]*e[1]-d[1]*e[0], t=(w[0]*e[1]-w[1]*e[0])/den, u=(w[0]*d[1]-w[1]*d[0])/den;
            if (den && t>0 && u>=-1e-9 && u<=1+1e-9) return [center[0]+t*d[0],center[1]+t*d[1]];
        }
    };
    const angles=[...outline,...hole].map(angle).sort((a,b)=>a-b);
    return angles.map((a,i)=>{
        const b=angles[(i+1)%angles.length];
        return [hit(outline,a),hit(outline,b),hit(hole,b),hit(hole,a)];
    });
}

// Cast stone ends with rounded arrises and a fielded panel, bolted slats.
function bench(k) {
    // The vanilla L-shaped end. Its faces take their side from the corner
    // that sees them all; the outer face butts against the next cell.
    const end=[[-5.9,0],[5.2,0],[5.9,.5],[5.9,5.6],[5.5,6.35],[4.7,6.7],[-2.6,6.7],[-3.3,7.1],
        [-4,11.2],[-4.4,11.7],[-5.4,11.7],[-5.9,11.3]];
    const cell=11.99999, heart=[-4.6,4], small=inset(end,.45);
    // Each arris turns in three steps instead of one chamfer; light catches the middle one.
    const steps=[[cell,.45],[11.9,.16],[11.68,.03],[11.6,0],[10.2,0],[10.12,.03],[9.9,.16],[9.8,.45]];
    for (const s of sides) {
        const rings=steps.map(([x,by])=>(by ? inset(end,by) : end).map(([y,z])=>[s*x,y,z])), inside=[s*10.9,...heart];
        for (let i=1;i<rings.length;i++) end.forEach((_,j)=>{
            const n=(j+1)%end.length;
            k.face([rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]],inside,[2,6].includes(i) ? 20 : 22);
        });
        rings.at(-1).forEach((p,j,r)=>k.face([p,r[(j+1)%r.length],[s*9.8,...heart]],inside,22));
        // The outer face frames a sunken panel with splayed sides.
        const panel=[[-4.9,1.1],[4.8,1.1],[4.8,5.5],[-4.9,5.5]], deep=inset(panel,.2);
        around(small,panel,heart).forEach(q=>k.face(q.map(p=>[s*cell,...p]),inside,22));
        panel.forEach((p,j)=>{
            const n=(j+1)%4, mid=[0,1].map(i=>(p[i]+panel[n][i])/2);
            k.face([[s*cell,...p],[s*cell,...panel[n]],[s*11.55,...deep[n]],[s*11.55,...deep[j]]],
                [s*11.8,...mid.map((v,i)=>2*v-heart[i])],20);
        });
        k.face(deep.map(p=>[s*11.55,...p]),[s*11,...heart],22);
        // A low fielded panel stands proud of the inner face, under the rail.
        k.at([0,0],s*90,()=>relief(k,[-4.7,.9],[4.7,3.3],[[0,-9.9],[0,-9.78],[.3,-9.66],[.8,-9.66]],22));
        // A steel angle under the seat slats, screwed to the stone.
        for (const [x,z] of [[9.05,4.42],[9.66,3.7]]) {
            const [a,b]=[s*x,s*9.8].sort((p,q)=>p-q);
            k.box([a,-3.3,z],[b,5.1,4.54],241);
        }
        for (const y of [-1.8,1,3.8]) k.tube([[s*9.66,y,4.05],[s*9.58,y,4.05],[s*9.54,y,4.05]],[.18,.16,.07],241,3);
    }
    // Slats with eased edges; their ends are buried in the stone.
    const slat=(y,z,angle,wide,ink)=>{
        const c=Math.cos(angle), s=Math.sin(angle), t=.42, w=wide/2;
        const outline=[[-w,-t*.3],[-w+.08,-t*.78],[-w+.3,-t],[w-.3,-t],[w-.08,-t*.78],[w,-t*.3],
            [w,t*.3],[w-.08,t*.78],[w-.3,t],[-w+.3,t],[-w+.08,t*.78],[-w,t*.3]];
        const at=(x,u,v)=>[x,y+u*c-v*s,z+(u*s+v*c)/k.tall];
        k.loft([-10.2,10.2].map(x=>outline.map(([u,v])=>at(x,u,v))),ink,{caps:false});
        // A carriage bolt fixes it to the batten.
        k.tube([at(0,0,t-.06),at(0,0,t+.04),at(0,0,t+.1)],[.2,.18,.08],241,3);
    };
    [[4.75,5],[2.9,5.12],[1.05,5.06],[-.8,4.96],[-2.65,4.86]].forEach(([y,z],i)=>
        slat(y,z,i ? .05 : -.18,1.6,i%2 ? 174 : 117));
    for (let i=0;i<5;i++) slat(-3.75-i*.2,6.2+i*1.16,Math.PI/2+.105,1.6,i%2 ? 174 : 117);
    // Battens carry the slats at midspan.
    k.box([-.5,-3.6,4.15],[.5,5.1,4.72],118,.12);
    k.prism([[-4.5,4.2],[-3.6,4.2],[-4.15,5.6],[-5.05,11.3],[-5.35,11.3]],'x',-.5,.5,118);
    k.box([-10,.4,3.5],[10,1.2,4.2],118,.12);
}

export default {
    name:'Park bench',
    surface:pick({20:'stone',22:'stone',241:'steel'},'wood'),
    build:bench,
};

// The Astrodrome's lamp banks and loudspeakers. The boxes stand on twin posts
// that stack from floor to floor, so posts and boxes are separate objects. Each
// is drawn facing +y. The sprites show the fronts and one side; the backs are plain.
import {circle} from './parts.js';

const reach=5.75, back=4.8;

function posts(k) {
    for (const x of [-reach,reach]) k.tube([[x,-back,0],[x,-back,19.99]],1.75,'post',4);
    k.tube([[-reach,-back,9.7],[reach,-back,9.7]],.75,'post',3);
}

// Draw inside a box that leans by `angle` degrees: x across, y up its front and
// z out of it, all in true lengths from the middle of the box.
function leaning(k,[y,z],angle,draw) {
    const a=angle*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
    k.within(([u,v,w])=>[u,y+v*s+w*c,z+(v*c-w*s)/k.tall],draw);
}
const frame=(x,y,z)=>[[-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z]];

// A box with stepped, picture-frame moldings in its front. Each step is
// [half width, half height, depth], and the last one is left for the caller to fill.
function cabinet(k,[X,Y,D],steps) {
    const e=.45;
    k.loft([frame(X-e,Y-e,-D),frame(X,Y,e-D),frame(X,Y,D-e),frame(X-e,Y-e,D)],'case',{caps:false});
    k.face(frame(X-e,Y-e,-D),[0,0,0],'case');
    const rings=[[X-e,Y-e,D],...steps].map(r=>frame(...r));
    for (let i=1;i<rings.length;i++) for (let j=0;j<4;j++) {
        const n=(j+1)%4, quad=[rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]];
        const mid=[0,1,2].map(a=>quad.reduce((sum,p)=>sum+p[a],0)/4), size=Math.hypot(mid[0],mid[1]);
        // Steps going in face the middle, and steps coming out face away from it.
        const way=rings[i][0][2]<rings[i-1][0][2] ? .5 : -.5;
        k.face(quad,[mid[0]+mid[0]/size*way,mid[1]+mid[1]/size*way,mid[2]-.5],'case');
    }
}
const stubs=(k,y)=>{ for (const x of [-reach,reach]) k.tube([[x,y,0],[x,y,6.5]],1.75,'post',4); };

function lamps(k) {
    stubs(k,-back);
    leaning(k,[-1.5,11.4],16,()=>{
        const X=9.4, Y=10.9, z=2;
        cabinet(k,[11,12.5,2.7],[[X,Y,2.7],[X,Y,z]]);
        k.moving({kind:'lamp'},()=>{
            k.face(frame(X,Y,z),[0,0,0],'glow');
            for (const x of [-4.6,4.6]) for (const y of [-7.1,0,7.1]) {
                const ring=(r,h)=>circle(10,a=>[x+3.75*r*Math.cos(a),y+2.9*r*Math.sin(a),z+h]);
                k.loft([ring(1,.02),ring(.82,.4),ring(.45,.62)],(band,side)=>band || side<0 ? 'lens' : 'halo',{caps:false});
                k.face(ring(.45,.62),[x,y,0],'lens');
            }
        });
    });
}

function speaker(k) {
    stubs(k,back);
    leaning(k,[-.9,11.4],-17,()=>{
        const X=4.4, Y=7.9, z=4.3;
        cabinet(k,[10.4,12.2,5],[[6.9,10.2,5],[6.5,9.8,5.45],[5.4,8.8,5.45],[X,Y,z]]);
        k.face(frame(X,Y,z),[0,0,0],'dark');
        for (let i=0;i<8;i++) k.box([-X,-7.2+i*2.06-.32,(z+.05)],[X,-7.2+i*2.06+.32,z+.4],'grille',.05);
        for (const x of [-2.2,0,2.2]) k.box([x-.2,-Y,z+.05],[x+.2,Y,z+.55],'grille',.05);
    });
}

const look={post:51,case:127,glow:189,halo:184,lens:1,dark:208,grille:240};
export const twinPosts={
    name:'Arena twin posts',
    placed:40,
    hangs:true,
    copies:[['10F236',0],['10F238',90],['10F240',180],['10F245',-90]].map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]})),
    look,
    surface:()=>'paint',
    build:posts,
};
export const lampBank={
    name:'Arena lamp bank',
    placed:22,
    hangs:true,
    copies:[['10F235',0],['10F244',-90]].map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]})),
    look,
    surface:key=>key==='post' || key==='case' ? 'paint' : 'glaze',
    build:lamps,
};
export const loudspeaker={
    name:'Arena loudspeaker',
    placed:22,
    hangs:true,
    copies:[['10F239',0],['10F237',-90]].map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]})),
    look,
    surface:key=>key==='grille' ? 'steel' : key==='dark' ? 'matte' : 'paint',
    build:speaker,
};

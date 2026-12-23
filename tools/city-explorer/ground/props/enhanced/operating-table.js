// An operating table three tiles long. Two columns carry a padded top with a
// raised head, two leg supports and a foot cushion. A monitor stands on the far
// side; an instrument tray, a control box and a floor pedal are on the near one.
import {soft, oblong, up} from '../machines.js';
import {relief} from './parts.js';

const mirror=draw=>[-1,1].forEach(draw);
// Small hardware keeps square edges: a rounded box costs five times as much.
const slab=(k,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink);

function column(k, y) {
    k.lathe([[5.2,0],[5.1,.7],[4.5,1.1],[4.4,4.4],[3.3,4.7]],'column',{at:[0,y],sides:5});
    k.lathe([[3.4,4.6],[3.4,9.9]],'cream',{at:[0,y],sides:5});
}

// A cushion with a raised middle, whose edge reads as a stitched seam.
function cushion(k, [x,y,z], [X,Y,Z]) {
    const at=(i,h,r)=>oblong((X-x)/2-i,(Y-y)/2-i,r,1).map(([a,b])=>[(x+X)/2+a,(y+Y)/2+b,h]);
    k.loft([at(0,z,1.4),at(0,Z-up(.6),1.4),at(.7,Z,.9)],'cream');
    const seam=[at(.7,Z,.9),at(1.3,Z,.7),at(1.5,Z-up(.2),.6),at(2.1,Z+up(.18),.5)], below=[(x+X)/2,(y+Y)/2,z-30];
    for (let i=1;i<4;i++) seam[i].forEach((p,j)=>{
        const n=(j+1)%seam[i].length;
        k.face([seam[i-1][j],seam[i-1][n],seam[i][n],p],below,i===2 ? 'seam' : 'cream');
    });
    k.face(at(2.1,Z+up(.18),.5),[(x+X)/2,(y+Y)/2,z],'cream');
}

function top(k) {
    // Dark side rails under the pads, joined over each column.
    mirror(s=>slab(k,[Math.min(s*6,s*9.6),-21,9.4],[Math.max(s*6,s*9.6),17,10.2],'dark'));
    for (const y of [-11,13]) slab(k,[-9,y-3,9.2],[9,y+3,9.9],'dark');
    cushion(k,[-10,-22,10.1],[10,1,11.5]);
    // The head cushion tips up toward the rail behind it.
    k.within(([x,y,z])=>[x,y,z+(-22-y)*.19],()=>{
        slab(k,[-9.4,-31,9.6],[9.4,-22,10.2],'dark');
        cushion(k,[-10,-31.6,10.1],[10,-22.3,11.6]);
    });
    k.tube([[-9,-30.5,12],[-9.2,-33.6,13.4],[-8,-34.6,13.9],[8,-34.6,13.9],[9.2,-33.6,13.4],[9,-30.5,12]],.42,'white',3);
}

// Each leg support rises toward the foot, with a gray slope up from the table.
function legs(k) {
    const outline=[[1,9.9],[1,11.4],[9.4,13.2],[17,13.4],[17.9,12.9],[17.9,9.9]], inks=['dark','slope','cream','light','light','dark'];
    mirror(s=>{
        const ring=(x,e)=>outline.map(([y,z],i)=>[s*x,y+(i<2 ? e : i>3 ? -e : 0),z+(i%5 ? -e : e)/k.tall]);
        k.loft([ring(5.8,.4),ring(6.2,0),ring(11.2,0),ring(11.6,.4)],(band,j)=>j<0 ? 'inner' : inks[j]);
    });
    slab(k,[-6.3,1,10],[6.3,16.4,10.9],'seat');
    // The foot cushion lies across both, with a strap over it.
    slab(k,[-9,16,9],[9,23.4,9.5],'dark');
    soft(k,[-11.6,15.6,9.1],[11.6,24.4,10.7],1.4,'cream',{e:.7,n:1});
    slab(k,[-11.7,20.4,9.5],[11.7,22.4,10.85],'strap');
}

// A gooseneck post at the table's far edge holds a small screen and a rack.
function monitor(k) {
    k.tube([[-8,-15.4,9.8],[-10.6,-15.4,10],[-10.6,-15.4,13],[-8.6,-14.8,14.2]],.6,'steel',3);
    k.at([-8.1,-14.6,0],-45,()=>{
        // x runs across the screen and y toward the viewer.
        k.box([-3.7,-1.7,13.7],[3.7,1,17.8],'white',.4);
        slab(k,[-2.6,-2.6,14.2],[2.6,-1.6,17.2],'light');
        relief(k,[-3.3,14.7],[3.3,17.5],[[0,1.02],[.3,1.25],[.55,1.08]],'light');
        k.face([[-2.7,1.12,15.07],[2.7,1.12,15.07],[2.7,1.12,17.13],[-2.7,1.12,17.13]],[0,0,16],'screen');
        const trace=[[-2.5,16],[-1.2,16],[-.6,16.7],[0,15.4],[.5,16],[2.5,16]];
        for (let i=1;i<trace.length;i++) {
            const [[x,z],[X,Z]]=[trace[i-1],trace[i]];
            k.face([[x,1.18,z-.1],[X,1.18,Z-.1],[X,1.18,Z+.1],[x,1.18,z+.1]],[0,0,16],'trace');
        }
        for (const [x,ink] of [[-2.4,'button'],[-1.6,'dark'],[2.2,'dark']]) slab(k,[x-.25,.95,14.1],[x+.25,1.2,14.4],ink);
    });
    k.tube([[-10.6,-15.4,12.6],[-10.6,-9,12.8],[-9.8,-7.6,13.6]],.4,'steel',3);
    k.at([-9.3,-7.3,0],-45,()=>{
        k.box([-2.3,-.9,13.4],[2.3,.8,15.9],'cream',.25);
        for (const x of [-1.5,-.5,.5,1.5]) slab(k,[x-.3,.75,13.8],[x+.3,1,15.5],'white');
    });
}

function instruments(k) {
    // The tray hangs from the head column on an arm.
    k.tube([[2.6,-12.4,5.2],[7,-12.8,5.2]],.7,'steel',3);
    const rim=(i,z)=>[[3.6+i,-19.8+i,z],[11.5-i,-19.8+i,z],[11.5-i,-6.2-i,z],[3.6+i,-6.2-i,z]];
    k.loft([rim(.4,5),rim(0,5.3),rim(0,6.2)],'dark');
    k.loft([rim(0,6.2),rim(.45,6.25)],'light',{caps:false});
    k.face(rim(.45,6.25),[7.5,-13,5],'cream');
    // A kidney bowl, two instruments and a sterile box.
    k.lathe([[1.1,6.25],[2,7.4],[1.75,7.4],[1.2,6.6],[0,6.6]],'steel',{at:[8,-17],sides:3});
    for (const [x,y,yaw] of [[5.6,-12.6,8],[7,-12.2,-6]]) k.at([x,y,6.25],yaw,()=>{
        slab(k,[-.22,-2.2,0],[.22,1,.22],'steel');
        k.face([[-.3,1,.12],[.3,1,.12],[0,2.5,.12]],[0,0,-1],'white');
    });
    slab(k,[5,-9.4,6.25],[10,-7.2,7.1],'white');
    slab(k,[8.6,-13.6,6.25],[10.4,-10.6,6.6],'strap');
}

// A control box hangs under the head, with its cable looped to the tray.
function controls(k) {
    slab(k,[9,-26.6,10],[10.4,-23,10.6],'dark');
    slab(k,[8.9,-28,4.3],[11.2,-21.6,10.1],'box');
    slab(k,[9.3,-21.7,4.8],[10.9,-21.4,9.6],'strap');
    for (const z of [8.9,8.2,7.5]) slab(k,[11.1,-27.2,z],[11.35,-22.4,z+.3],'dark');
    k.loft([[.75,11.15],[.45,11.6]].map(([r,x])=>Array.from({length:8},(_,i)=>[x,-23.6+r*Math.cos(i*Math.PI/4),5.9+r*Math.sin(i*Math.PI/4)/k.tall])),'lamp');
    slab(k,[11.1,-27,5.2],[11.35,-25.2,6.6],'dark');
    k.tube([[10.1,-23.6,4.4],[10.2,-21.4,2],[10.2,-19.4,3],[10,-18.6,5.1]],.26,'dark',3);
}

function pedal(k) {
    soft(k,[6.4,-8,0],[11.7,.4,1.5],1.6,'light',{e:.6,n:1});
    for (const [x,X] of [[6.9,8.9],[9.2,11.2]]) {
        slab(k,[x,-7,1.4],[X,-1.8,1.6],'dark');
        k.prism([[-6.8,1.5],[-6.8,2.3],[-2.2,1.8],[-2.2,1.5]],'x',x+.2,X-.2,'steel');
    }
    k.tube([[3.4,-6.6,.5],[.9,-4.4,.4],[.3,-2,.4],[1.6,.1,.4],[4.2,.3,.4],[7,-1.4,.5]],.38,'hose',3);
}

function table(k) {
    column(k,-11);
    column(k,13);
    top(k);
    legs(k);
    monitor(k);
    instruments(k);
    controls(k);
    pedal(k);
}

export default {
    name:'Operating table',
    placed:32,
    copies:[{cells:{'03F255':[0,0,0],'03F254':[0,1,0],'03F253':[0,2,0]}}],
    look:{cream:20,seam:22,seat:121,slope:27,light:233,white:230,dark:241,inner:129,strap:31,steel:221,column:233,
        box:240,screen:103,trace:224,button:187,lamp:162,hose:226},
    surface:key=>({cream:'leather',seam:'leather',seat:'fabric',slope:'fabric',strap:'fabric',steel:'steel',column:'steel',
        white:'plastic',light:'plastic',screen:'glass',trace:'plastic',button:'plastic',lamp:'plastic',hose:'plastic',box:'paint'})[key] ?? 'matte',
    build:table,
};

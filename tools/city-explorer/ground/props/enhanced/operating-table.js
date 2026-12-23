// An operating table three tiles long. Two columns carry a padded top with a
// raised head, two leg supports and a foot cushion. A monitor stands on the far
// side; an instrument tray, a control box and a floor pedal are on the near one.
// One map section holds 22 of these, so faces that only show from below are left
// out, and small fittings keep square edges.
import {oblong, up} from '../machines.js';

const mirror=draw=>[-1,1].forEach(draw);
const walls=(k,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink,{caps:false});
const lid=(k,x,y,X,Y,z,ink)=>k.face([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],[x,y,z-5],ink);
function slab(k, low, high, ink) {
    walls(k,low,high,ink);
    lid(k,low[0],low[1],high[0],high[1],high[2],ink);
}

const column=(k,y)=>k.lathe([[5,0],[4.5,4.2],[3.5,4.8],[3.5,9.8]],band=>band<2 ? 'column' : 'cream',{at:[0,y],sides:4});

// A padded cushion with a stitched seam near its edge.
function cushion(k, [x,y,z], [X,Y,Z], seam=true) {
    const at=(i,h,r)=>oblong((X-x)/2-i,(Y-y)/2-i,r,1).map(([a,b])=>[(x+X)/2+a,(y+Y)/2+b,h]);
    const rings=[at(0,z,1.4),at(0,Z-up(.7),1.4),at(.8,Z,.9)], below=[(x+X)/2,(y+Y)/2,z-30];
    k.loft(rings,'cream',{caps:false});
    if (seam) {
        rings.push(at(1.2,Z+up(.12),.6));
        rings[2].forEach((p,j)=>{
            const n=(j+1)%rings[2].length;
            k.face([p,rings[2][n],rings[3][n],rings[3][j]],below,'seam');
        });
    }
    k.face(rings.at(-1),below,'cream');
}

function top(k) {
    slab(k,[-9.6,-22.6,9.4],[9.6,17,10.2],'dark');
    cushion(k,[-10,-22,10.1],[10,1,11.5]);
    // The head cushion tips up toward the rail behind it.
    k.within(([x,y,z])=>[x,y,z+(-22-y)*.19],()=>{
        walls(k,[-9.4,-31,9.6],[9.4,-22,10.2],'dark');
        cushion(k,[-10,-31.6,10.1],[10,-22.3,11.6]);
    });
    k.tube([[-9,-30.5,12],[-8.7,-34.4,13.9],[8.7,-34.4,13.9],[9,-30.5,12]],.42,'white',3);
}

// Each leg support rises toward the foot, with a gray slope up from the table.
function legs(k) {
    const outline=[[.4,9.9],[.4,11.2],[9.4,13.2],[17,13.4],[17.9,12.9],[17.9,9.9]], inks=['inner','slope','cream','light','light'];
    mirror(s=>{
        const ring=x=>outline.map(([y,z])=>[s*x,y,z]);
        k.loft([ring(5.8),ring(11.6)],(band,j)=>inks[j],{caps:false,open:true});
        for (const x of [5.8,11.6]) k.face(ring(x),[s*8.7,9,11],'inner');
    });
    lid(k,-5.8,.4,5.8,16.6,10.4,'seat');
    // The foot cushion lies across both, with a strap over it.
    cushion(k,[-11.6,15.6,9.1],[11.6,24.4,10.7],false);
    slab(k,[-11.7,20.4,9.5],[11.7,22.4,10.85],'strap');
}

// A post at the table's far edge holds a small screen and a rack.
function monitor(k) {
    k.tube([[-10.6,-15.4,9.6],[-10.6,-15.4,13],[-8.6,-14.8,14.2]],.6,'steel',3);
    k.at([-8.1,-14.6,0],-45,()=>{
        // x runs across the screen and y toward the viewer.
        const front=(x,z,X,Z,y,ink)=>k.face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],[0,0,16],ink);
        k.box([-3.7,-1.7,13.7],[3.7,1,17.8],'white',.4);
        slab(k,[-2.6,-2.6,14.2],[2.6,-1.7,17.2],'light');
        front(-3.2,14.7,3.2,17.4,1.05,'box');
        front(-2.8,14.95,2.8,17.15,1.12,'screen');
        const trace=[[-2.5,16],[-.6,16],[0,16.8],[.6,15.3],[1.1,16],[2.5,16]];
        for (let i=1;i<trace.length;i++) {
            const [[x,z],[X,Z]]=[trace[i-1],trace[i]];
            k.face([[x,1.18,z-.1],[X,1.18,Z-.1],[X,1.18,Z+.1],[x,1.18,z+.1]],[0,0,16],'trace');
        }
        for (const [x,ink] of [[-2.6,'button'],[-1.8,'dark'],[2,'dark']]) front(x,14.05,x+.55,14.4,1.06,ink);
    });
    k.tube([[-10.6,-15.4,12.6],[-10.6,-9,12.8],[-9.8,-7.6,13.6]],.4,'steel',2);
    k.at([-9.3,-7.3,0],-45,()=>{
        slab(k,[-2.3,-.9,13.4],[2.3,.8,15.9],'cream');
        for (const x of [-1.5,-.5,.5,1.5]) k.face([[x-.3,.86,13.8],[x+.3,.86,13.8],[x+.3,.86,15.5],[x-.3,.86,15.5]],[0,0,15],'white');
    });
}

function instruments(k) {
    // The tray is fixed to the head column.
    const [x,y,X,Y]=[3.6,-19.8,11.5,-6.2], rim=(i,z)=>[[x+i,y+i,z],[X-i,y+i,z],[X-i,Y-i,z],[x+i,Y-i,z]];
    walls(k,[x,y,5],[X,Y,6.2],'dark');
    k.face(rim(0,6.2),[7.5,-13,5],'light');
    k.face(rim(.45,6.25),[7.5,-13,5],'cream');
    // A bowl, two instruments and a sterile box.
    k.lathe([[1.1,6.25],[2,7.4],[0,6.6]],'steel',{at:[8,-17],sides:3});
    for (const [x,y,yaw] of [[5.6,-12.6,8],[7,-12.2,-6]]) k.at([x,y,6.35],yaw,()=>{
        lid(k,-.24,-2.2,.24,1,0,'box');
        k.face([[-.3,1,0],[.3,1,0],[0,2.5,0]],[0,0,-1],'white');
    });
    slab(k,[5,-9.4,6.25],[10,-7.2,7.1],'white');
    lid(k,8.6,-13.6,10.4,-10.6,6.35,'strap');
}

// A control box hangs under the head, with its cable looped to the tray.
function controls(k) {
    const side=(y,z,Y,Z,ink)=>k.face([[11.27,y,z],[11.27,Y,z],[11.27,Y,Z],[11.27,y,Z]],[10,-25,7],ink);
    slab(k,[8.9,-28,4.3],[11.2,-21.6,10.1],'box');
    k.face([[9.2,-21.53,4.8],[10.9,-21.53,4.8],[10.9,-21.53,9.6],[9.2,-21.53,9.6]],[10,-25,7],'strap');
    for (const z of [8.9,8.2,7.5]) side(-27.2,z,-22.4,z+.3,'dark');
    side(-27,5.2,-25.2,6.6,'dark');
    k.loft([[.75,11.2],[.45,11.6]].map(([r,x])=>Array.from({length:6},(_,i)=>[x,-23.6+r*Math.cos(i*Math.PI/3),5.9+r*Math.sin(i*Math.PI/3)/k.tall])),'lamp');
    k.tube([[10.1,-23.6,4.4],[10.2,-21.2,1.9],[10,-18.6,5.1]],.26,'dark',2);
}

function pedal(k) {
    const ring=(i,z)=>oblong(2.65-i,4.2-i,1.6-i,1).map(([a,b])=>[9.05+a,-3.8+b,z]);
    k.loft([ring(0,0),ring(0,1.1),ring(.6,1.5)],'light',{caps:false});
    k.face(ring(.6,1.5),[9,-4,0],'light');
    for (const x of [7.1,9.3]) k.prism([[-6.8,1.5],[-6.8,2.3],[-2.2,1.8],[-2.2,1.5]],'x',x,x+1.7,'box');
    k.tube([[3.4,-6.6,.5],[.7,-3.6,.4],[1.6,.1,.4],[7,-1.4,.5]],.38,'hose',2);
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

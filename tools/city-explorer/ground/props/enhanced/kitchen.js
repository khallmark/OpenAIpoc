import {soft, rim, on, quad, oblong, up, over, above} from '../machines.js';
import {relief} from './parts.js';
import {all, pick} from './surface.js';

// A door or window frame: a rounded slab whose edge rolls over at both sides.
const bead=(k,w,h,r,t,d,ink)=>rim(k,[[0,0],[.05,d*.7],[.25,d],[t-.25,d],[t-.05,d*.7],[t,0]].map(([i,e])=>
    oblong(w-i,h-i,Math.max(r-i,.1),2).map(([a,b])=>[a,b,up(e)])),ink);

// Fridges and ovens on a shadowed plinth, with gaskets, chrome hardware on
// standoffs, pointer knobs and wire racks behind the oven glass.
function kitchen(k,front) {
    // Leveling feet under a dark plinth.
    for (const x of [-7,7]) for (const y of [-7,4]) k.lathe([[.8,0],[.5,.6]],134,{at:[x,y],sides:4,phase:.5});
    k.box([-8.3,-7.9,.5],[8.3,5.2,1.3],134);
    soft(k,[-8.5,-8.3,1.1],[8.5,5.6,17.6],1,b=>b===2 ? 130 : 132,{e:.6,n:1});
    // Pressed panels stand out of both sides.
    for (const yaw of [90,-90]) k.at([0,-1.35],yaw,()=>relief(k,[-5.6,2.6],[5.6,16.2],[[0,8.4],[0,8.52],[.3,8.68],[.7,8.68],[.9,8.62]],132));
    // Compressor and condenser coil on the back.
    k.box([-6.4,-8.75,.9],[6.4,-8.2,4],134);
    k.tube(Array.from({length:12},(_,i)=>[(i>>1&1)^(i&1) ? 6.2 : -6.2,-8.6,5.3+(i>>1)*2]),.17,41,4);
    if (front==='fridge') fridge(k);
    else {
        k.box([-8.3,5.4,.9],[8.3,6,17.2],134);
        for (const [z,h] of [[12.5,7.2],[4.5,5.2]]) oven(k,front,z,h);
    }
}

function fridge(k) {
    const face=x=>6.7+1.8*(1-(x/8.5)**2);
    const ring=(z,i)=>[[8.5-i,6],...Array.from({length:9},(_,j)=>{ const x=(8.5-i)*(1-j/4); return [x,face(x)-i]; }),[-8.5+i,6]].map(p=>[...p,z]);
    // A dark gasket shows round the door.
    k.box([-8.3,5.4,1.4],[8.3,6.2,17.3],134);
    k.loft([ring(1.5,.4),ring(1.62,.12),ring(1.8,0),ring(17,0),ring(17.18,.12),ring(17.3,.4)],(b,j)=>j===1 || j===0 ? 223 : 230);
    // A slotted grille in the kick plate.
    k.box([-7.6,5.4,.5],[7.6,6.3,1.3],240,.12);
    for (let i=0;i<7;i++) k.box([-6.6+i*1.9,6.25,.7],[-5.4+i*1.9,6.35,1.1],134);
    // Hinge barrels at the right.
    for (const z of [.95,17.25]) k.lathe([[.55,z],[.6,z+.05],[.6,z+.4],[.5,z+.45],[0,z+.45]],234,{at:[7.8,6.4],sides:5});
    // A chrome D-handle on two turned standoffs at the left.
    const x=-5.6, y=face(x);
    for (const z of [8.1,11.5]) {
        k.box([x-.75,y-.4,z-.5],[x+.75,y+.15,z+.5],234,.2);
        k.tube([[x,y,z],[x,y+.9,z]],[.5,.38],234,8);
    }
    k.tube([[x,y+.9,7.7],[x,y+1.3,7.95],[x+.1,y+1.45,8.4],[x+.1,y+1.45,11.2],[x,y+1.3,11.65],[x,y+.9,11.9]],.4,235,8);
    // The maker's badge on a raised plate.
    k.box([3.6,face(4.6)-.3,15.35],[6,face(4.6)+.2,15.95],234,.15);
    k.box([3.9,face(4.6)+.1,15.5],[5.7,face(4.6)+.25,15.8],240);
}

function oven(k,front,z,h) {
    on(k,[-1.9,6,z],over,above,()=>{
        k.box([-6.1,-h,0],[6.1,h,up(.5)],41);
        // A rolled door edge, a chrome bezel and a recessed window.
        bead(k,6.3,h+.1,1.7,1.7,1.5,230);
        bead(k,4.75,h-1.45,.55,.45,1.1,234);
        const glass=()=>quad(k,-4.4,1.8-h,4.4,h-1.8,front==='cold' ? 244 : 165,.6);
        // Two wire racks: a front bar and the rods running back from it.
        const racks=ink=>{ for (const s of [-1,1]) {
            const y=s*(h-2.75);
            k.tube([[-3.9,y,up(.8)],[3.9,y,up(.8)]],.1,ink,4);
            for (let i=0;i<7;i++) quad(k,-3.55+i*1.18,y-.05,-3.45+i*1.18,y+.05,ink,.7);
        } };
        if (front==='cold') { glass(); racks(234); }
        else k.moving({kind:'lamp'},()=>{ glass(); racks(162); });
        // The light switch strip under the top of the window.
        k.box([-4.3,-.1,up(.75)],[4.3,.1,up(.9)],236);
        // A pull bar along the bottom of the door on two standoffs.
        const y=.75-h;
        for (const x of [-3.9,3.9]) {
            k.box([x-.45,y-.45,up(1.45)],[x+.45,y+.45,up(1.6)],234,.1);
            k.tube([[x,y,up(1.5)],[x,y,up(2.3)]],.28,235,6);
        }
        k.tube([[-4.4,y,up(2.4)],[4.4,y,up(2.4)]],.36,235,8);
    });
    on(k,[6.5,6,z],over,above,()=>{
        const n=h===7.2 ? 2 : 1, H=n===2 ? 4.4 : 3.1;
        k.box([-1.45,-H,0],[1.45,H,up(.8)],231,.2);
        k.box([-.95,H-1.7,up(.8)],[.95,H-.7,up(.95)],134,.08);
        // Pilot lights under little domes.
        for (const [i,ink] of [216,150,10].entries())
            k.lathe([[.22,up(.95)],[.2,up(1.07)],[0,up(1.15)]],ink,{at:[i*.6-.6,H-1.2],sides:4,phase:.5});
        // Knobs with a skirt, a grip and a pointer ridge.
        for (let i=0;i<n;i++) {
            const y=H-3.2-i*2.6;
            k.lathe([[.95,up(.8)],[.95,up(.95)],[.7,up(1.05)],[.6,up(1.6)],[0,up(1.65)]],41,{at:[0,y],sides:5});
            k.box([-.1,y,up(1.6)],[.1,y+.65,up(1.75)],230);
        }
    });
}

export default {
    name:'Kitchen',
    surface:pick({134:'matte',41:'matte',240:'matte',231:'steel',...all('234 235 236','chrome'),...all('244 216 150 10','glass')},'paint'),
    // Ovens are wider than refrigerators.
    build:(k,front)=>{
        const wide=front==='fridge' ? 1.16 : 1.22;
        k.within(([x,y,z])=>[x*wide,y*wide,z],()=>kitchen(k,front));
    },
};

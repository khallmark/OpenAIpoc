import {soft, on, slope, quad, frame, picture, key, up, right, left, over, above} from '../machines.js';
import {relief} from './parts.js';
import {pick} from './surface.js';

// A rounded copier with a hinged lid, a paneled paper drawer, louvered vents
// and molded trays.
function copier(k) {
    // Turned legs on dark rubber feet.
    for (const x of [-6.4,6.4]) for (const y of [-5.3,5.3])
        k.lathe([[1,0],[1,.3],[.7,.55],[.6,4.4],[.95,5]],b=>b<1 ? 52 : 233,{at:[x,y],sides:4,phase:.5});
    soft(k,[-8.7,-7.4,4.6],[8.7,7.4,7.8],1.8,231,{e:.5,n:3});
    k.box([-7.9,-6.8,7.7],[7.9,6.8,8.3],134);
    // A dark seam splits the upper body.
    soft(k,[-8.1,-7.3,8.1],[8.1,7.3,8.95],1.8,230,{e:.3,n:3});
    soft(k,[-8.1,-7.3,9.05],[8.1,7.3,9.9],1.8,230,{e:.3,n:3});
    k.box([-7.95,-7.15,8.8],[7.95,7.15,9.2],134);
    k.box([-7.6,-6.8,9.8],[7.6,6.8,10.2],52);
    // The lid: a rounded slab with a raised rim round a flat top.
    soft(k,[-8,-7.2,10.1],[8,7.2,10.9],1.9,230,{e:.35,n:3});
    soft(k,[-7.7,-6.9,10.8],[7.7,6.9,11.2],1.6,230,{e:.25,n:3});
    for (const x of [-4.3,4.3]) k.box([x-.35,-6.1,11.15],[x+.35,6.1,11.27],232);
    // Hinge barrels with their leaves at the back edge.
    for (const y of [-4.5,4.5]) {
        k.tube([[-8.15,y-1,10.05],[-8.15,y+1,10.05]],.42,24,10);
        k.box([-8.2,y-.8,10.1],[-7.4,y+.8,10.55],24,.1);
        k.box([-8.45,y-.8,9.2],[-8.3,y+.8,9.95],24);
    }
    // A finger grip at the operator's edge of the lid.
    k.box([7.8,-2.3,10.3],[8.25,2.3,10.85],233,.15);
    k.box([8.15,-2,10.3],[8.4,2,10.5],52);
    // The console leans out over the drawer on a rounded nose.
    k.prism([[7.5,7.7],[9.3,7.7],[9.5,7.85],[9.5,8.15],[9.3,8.3],[7.8,9.7]],'y',-5.6,5.6,233);
    const a=1.7, b=1.5*k.tall, n=Math.hypot(a,b);
    on(k,[8.65,0,8.95],right,[-a/n,0,b/n],()=>{
        k.box([-5.2,-1.25,0],[5.2,1.25,up(.12)],41,.1);
        k.box([-4.8,-.95,0],[-1.2,.95,up(.25)],134,.12);
        k.moving({kind:'screen'},()=>picture(k,1.5,.7,['aab','bcc'],{a:224,b:225,c:7},.35));
        for (let i=0;i<6;i++) key(k,.9+i%3*1.5,i<3 ? .55 : -.55,.42,[230,230,151,230,230,216][i],.45);
    });
    // Two paper cassettes, each with a grip pocket under a lip.
    k.at([0,0],-90,()=>{
        k.box([-5.95,8.5,4.95],[5.95,8.68,7.25],41);
        for (const [z,Z] of [[5.05,6.05],[6.15,7.15]]) {
            relief(k,[-5.8,z],[5.8,Z],[[0,8.55],[0,8.7],[.1,8.78],[.3,8.78],[.4,8.74]],232);
            k.box([-1.7,8.7,z+.15],[1.7,8.84,z+.5],41);
            k.box([-1.85,8.7,z+.48],[1.85,8.95,z+.68],232,.08);
        }
    });
    // Angled louvers in a dark recess on the far side.
    on(k,[-8.7,0,6.2],left,above,()=>{
        k.box([-4.2,-1.5,up(-.05)],[4.2,1.65,up(.02)],52);
        for (let i=0;i<4;i++) k.prism([[-1.45+i*.82,0],[-1.15+i*.82,up(.3)],[-.95+i*.82,up(.3)]],'x',-4,4,231);
    });
    // Copies slide out of a dark mouth past two rollers.
    k.box([-5.2,7,6.1],[5.2,7.45,9.2],134);
    on(k,[0,7.35,7.65],over,above,()=>{
        frame(k,5.8,2.9,.9,.6,.5,232,2);
        frame(k,5.1,2.2,.5,.3,.25,134);
    });
    for (const z of [7.3,8.4]) k.tube([[-5,7.5,z],[5,7.5,z]],.35,24,8);
    // The output tray has a rolled lip and a stack of copies.
    slope(k,[11.6,7.3],[7.2,6.1],n=>{
        k.box([-4.7,-n,up(-.35)],[4.7,n,0],129,.12);
        for (const s of [-1,1]) k.box([s*4.5-.22,-n,0],[s*4.5+.22,n,up(.55)],129,.12);
        k.tube([[-4.5,-n+.1,up(.1)],[4.5,-n+.1,up(.1)]],.28,129,8);
        k.box([-3.8,-n+.5,0],[3.8,n,up(.3)],230,.1);
        for (let i=0;i<3;i++) quad(k,-3.4+i*.05,-n+.9+i*.12,3.6-i*.05,n-i*.05,17,.33+i*.04);
    });
    // Originals wait in the raised tray, held by two sliding guides.
    slope(k,[-6.6,10.7],[-11.4,13.6],n=>{
        k.box([-4.6,-n,up(-.15)],[4.6,n,up(.15)],36,.1);
        k.box([-3.8,-n,up(-.4)],[3.8,n-.8,up(-.15)],230);
        for (const s of [-1,1]) {
            k.box([s*4.3-.2,-n,up(-.8)],[s*4.3+.2,n*.3,up(-.15)],24,.08);
            k.box([s*3.9-.3,-n*.3,up(-.65)],[s*3.9+.3,n*.1,up(-.15)],24,.08);
        }
        for (const x of [-2.5,2.5]) k.box([x-.6,n-.25,up(-.05)],[x+.6,n+.1,up(.25)],36,.08);
    });
}

// The body fills most of the tile, so the trays at each end are short.
export const sizedCopier=k=>k.within(([x,y,z])=>[x*1.15,Math.sign(y)*(Math.min(Math.abs(y),7.4)*1.28+Math.max(Math.abs(y)-7.4,0)*.55),z],()=>copier(k));

export default {
    name:'Photocopier',
    surface:pick({52:'matte',134:'matte',129:'matte',24:'chrome',41:'matte',17:'paper'},'plastic'),
    build:sizedCopier,
};

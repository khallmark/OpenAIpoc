import {rim, on, flat, turned, tip, oblong, circle, up, over, above} from '../machines.js';
import {ribs} from './parts.js';
import {all, pick} from './surface.js';

// A bolted base, a ribbed lamp housing with a cable gland, a yoke with
// knurled pivot knobs and a round wire guard.
function floodlight(k) {
    k.lathe([[3.7,0],[3.7,.3],[3.5,.42],[3.2,.5],[3,.72],[1.8,.9]],132,{sides:8});
    for (let i=0;i<4;i++) {
        const a=(i+.5)*Math.PI/2;
        k.lathe([[.32,.4],[.32,.58],[0,.62]],133,{at:[2.95*Math.cos(a),2.95*Math.sin(a)],sides:3});
    }
    k.lathe([[1.75,.7],[1.85,1.1],[1.85,3.7],[1.6,4],[1.1,4]],b=>b===2 || b===0 ? 101 : 'blue',{sides:8});
    k.lathe([[1.1,3.9],[1.1,10.9],[1.35,11],...ribs(1.55,11.1,11.8,1),[1.3,11.9],[0,11.9]],b=>b<1 ? 133 : 52,{sides:5});
    k.tube([[-5,0,14.7],[-5,0,12.6],[-4.9,0,12.2],[-4.5,0,11.95],[4.5,0,11.95],[4.9,0,12.2],[5,0,12.6],[5,0,14.7]],.42,134,5);
    // Pivot knobs with a washer and a knurled grip.
    for (const s of [-1,1]) k.within(([x,y,z])=>[s*(4.3+z*k.tall),y,14.6+up(x)],()=>
        k.lathe([[1.15,0],[1.15,.2],[.9,.25],...ribs(1,.3,.75,2),[0,.85]],134,{sides:4,phase:.5}));
    // A cable runs from the gland at the back down into the post.
    k.tube([[0,-5.3,14.3],[0,-5.9,13.6],[0,-5.6,12.5],[0,-3.4,11.75],[0,-1.4,11.55]],.3,52,5);
    tip(k,[0,14.6],-8,()=>{
        const size=[[-4.5,1.9,1.7,1.2],[-4.1,3,2.7,1.5],[-3,3.9,3.6,1.6],[-1,4.3,4,1.4],[2.4,4.3,4,1.1]];
        const ring=([y,w,h,r])=>oblong(w,h,r,2).map(([a,b])=>[a,y,up(b)]);
        k.loft(size.map(ring),230);
        // Cooling fins stand round the back half of the housing.
        for (const [y,w,h,r] of [[-3.55,3.4,3.1,1.6],[-2.75,3.9,3.6,1.6],[-1.95,4.1,3.8,1.5],[-1.15,4.27,3.97,1.4]])
            rim(k,[[0,0],[.6,.08],[.6,.22],[0,.3]].map(([d,e])=>ring([y+e,w+d,h+d,r+d])),230);
        turned(k,[0,0,0],[[0,-5],[.9,-4.98],[1.5,-4.85],[1.8,-4.3]],233,6);
        turned(k,[0,0,0],[[0,-5.35],[.45,-5.3],[.45,-4.95]],52,4);
        // Cooling slots across the top.
        for (let i=0;i<4;i++) k.face([[-2.8,-1.1+i*.9],[2.8,-1.1+i*.9],[2.8,-.65+i*.9],[-2.8,-.65+i*.9]].map(p=>[...p,2.52]),[0,0,0],52);
        rim(k,[[2.3,4.4,4.1,1],[2.6,4.7,4.4,1],[4.3,4.8,4.5,1],[4.3,4.1,3.8,.7],[3.2,3.9,3.6,.6]].map(ring),'blue');
        k.box([-4,2.2,up(-3.7)],[4,3.1,up(3.7)],101);
        k.moving({kind:'lamp'},()=>on(k,[0,3.2,0],over,above,()=>flat(k,oblong(3.9,3.6,.6),6,.05)));
        // A guard of round wires.
        for (let i=-2;i<=2;i++) k.tube([[-4.3,3.95,up(i*1.35)],[4.3,3.95,up(i*1.35)]],.12,'blue',5);
        for (const x of [-1.35,1.35]) k.tube([[x,3.85,up(-3.9)],[x,3.85,up(3.9)]],.14,101,5);
        k.moving({kind:'beam'},()=>{
            const [a,b]=[[4.45,3.5],[9.4,4.7]].map(([y,r])=>circle(r,12).map(([u,v])=>[u,y,up(v)]));
            a.forEach((p,i)=>{ const j=(i+1)%12; k.face([p,a[j],b[j],b[i]],[0,7,0],6,true); });
        });
    });
}

export default {
    name:'Floodlight',
    surface:pick(all('134 133 132 52','matte'),'paint'),
    build:floodlight,
};

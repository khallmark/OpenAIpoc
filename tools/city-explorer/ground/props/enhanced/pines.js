import {painted, random} from '../plants.js';
import {pick} from './surface.js';

const mix=(a,b,t)=>a+(b-a)*t;
// Capped rings of [radius,height] with few sides.
const turning=(k,profile,ink,sides)=>k.loft(profile.map(([r,z])=>
    Array.from({length:sides},(_,j)=>[r*Math.cos((j+.5)*2*Math.PI/sides),r*Math.sin((j+.5)*2*Math.PI/sides),z])),ink);

// A flared trunk, branches and more tiers of feathered, drooping boughs.
function pine(k,{leaf}) {
    const rnd=random(4711), patch=painted(leaf,rnd), h=17.9;
    turning(k,[[3.1,0],[2.9,.35],[2.1,.7],[1.55,1.1],[1.35,2],[1.2,3.6]],'trunk',9);
    k.tube([[0,0,3.5],[.15,-.1,9],[-.1,.1,14],[0,0,16.4]],[.95,.7,.4,.15],'trunk',4);
    // The dark core only shows between the boughs.
    turning(k,[[2,2.2],[7,2.8],[4.2,9],[.3,16.6]],85,9);
    const tiers=8;
    for (let i=0;i<tiers;i++) {
        const z=2.9+i*1.6, r=11.8-(z-2.9)*.745, n=Math.round(4+r*.9);
        for (let j=0;j<n;j++) {
            const a=(j+i*.43+rnd()*.35)*2*Math.PI/n, c=Math.cos(a), s=Math.sin(a);
            const l=r*mix(.86,1,rnd()), w=r*Math.PI/n*mix(1.15,1.4,rnd()), low=z-mix(.4,1.2,rnd());
            const p=(d,side,q)=>[c*d-s*side,s*d+c*side,Math.max(1.3,q)];
            // The lower boughs grow on a bare branch.
            if (i<3 && j%3===0) k.tube([p(.8,0,z+2.4),p(l*.45,0,z+1.2),p(l*.7,0,z+.4)],.15,'trunk',3);
            // Each bough rises from the trunk, arches over its spine and droops.
            // Its sprays fan out on both sides, so the edge is feathered.
            const spine=[p(r*.12,0,z+3),p(l*.38,0,z+2.1),p(l*.7,0,z+1),p(l*.99,0,low)];
            const under=p(l*.5,0,z-6);
            for (const side of [-1,1]) {
                const sprays=[[.24,.8,z+2.2],[.56,1,z+1.1],[.84,.65,low+.3]].map(([d,o,q])=>p(l*d,side*w*o,q-.35));
                for (let m=0;m<3;m++)
                    k.face([spine[m],sprays[m],spine[m+1]],under,patch(side<0 ? [[.5,0],[0,.6],[.5,1]] : [[.5,0],[.5,1],[1,.6]],5));
            }
            k.face([spine[0],p(l*.58,-w,z+.4),spine[3],p(l*.58,w,z+.4)],p(l*.5,0,z+12),85);
        }
    }
    // The leader and its last upright sprays.
    for (let j=0;j<6;j++) {
        const a=j*2*Math.PI/6+.3, b=a+2*Math.PI/6, ring=(t,r,z)=>[Math.cos(t)*r,Math.sin(t)*r,z];
        k.face([ring(a,2,15.4),ring((a+b)/2,1.2,15.9),[0,0,h]],[0,0,15],patch([[0,1],[.5,1],[.5,0]],5));
        k.face([ring((a+b)/2,1.2,15.9),ring(b,2,15.4),[0,0,h]],[0,0,15],patch([[.5,1],[1,1],[.5,0]],5));
    }
}

export default {
    name:'Pines',
    surface:pick({trunk:'wood'},'leaf'),
    soft:true,
    build:pine,
};

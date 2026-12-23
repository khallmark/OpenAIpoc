// A very tall ladder-back chair with a rush seat. The sprite stands taller than
// a floor, so it is drawn a little smaller.
import {ring} from '../seating.js';
import {pair, sized, stick} from './chair-parts.js';
import {pick} from './surface.js';

const w=3, d=3, seat=7;
function chair(k) {
    pair(s=>{
        stick(k,[[s*w,d,0],[s*w,d,seat]],1,1,'wood');
        stick(k,[[s*w,-d,0],[s*w,-d,19.7]],1,1,'wood');
        k.lathe([[.5,19.7],[.62,19.95],[.4,20.2],[0,20.25]],'wood',{at:[s*w,-d],sides:4});
        for (const z of [2,4.2]) stick(k,[[s*w,-d,z],[s*w,d,z]],.5,.5,'rung');
    });
    for (const [y,z] of [[d,2.6],[-d,3.2]]) stick(k,[[-w,y,z],[w,y,z]],.5,.5,'rung');
    // Eight slats bow back between the posts.
    for (let i=0;i<8;i++) {
        const z=9+i*1.42;
        k.loft([[-w,0],[-1.4,.55],[1.4,.55],[w,0]].map(([x,bow])=>
            [[-.2,-.32],[.2,-.32],[.2,.32],[-.2,.32]].map(([y,h])=>[x,-d-bow+y,z+h])),'slat');
    }
    // Rush wrapped round four rails meets along the diagonals.
    const pad=(size,z)=>ring(16,(w+.55)*size,(d+.55)*size,.2).map(([x,y])=>[x,y,z]);
    k.loft([[.9,seat-.65],[1,seat-.45],[1,seat-.1],[.9,seat+.15]].map(p=>pad(...p)),'weave');
    // Four panels of rush, each wound the other way to its neighbors.
    const rim=pad(.9,seat+.15);
    for (let i=0;i<16;i++) k.face([rim[i],rim[(i+1)%16],[0,0,seat-.05]],[0,0,0],((i+2)>>2)%2 ? 'rush' : 'weave');
}

export default {
    name:'Tall ladder-back chair',
    placed:8,
    copies:[{cells:{'06F18':[0,0,0]},at:[14.75,16.25]},{cells:{'06F19':[0,0,0]},at:[16.25,15.75],yaw:-90}],
    look:{wood:174,rung:91,slat:91,rush:90,weave:162},
    surface:pick({rush:'fabric',weave:'fabric'},'wood'),
    build:k=>sized(k,.88,()=>chair(k)),
};

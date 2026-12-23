import {pull, relief} from './parts.js';
import {pick} from './surface.js';

// One drawer, with its bottom at z.
export function drawer(k,z) {
    const Z=z+4.95;
    // A dark gap runs round each drawer.
    k.box([-5.95,5.9,z-.08],[5.95,6.14,Z+.08],241);
    relief(k,[-5.75,z],[5.75,Z],[[0,6],[0,6.6],[.18,6.78],[.75,6.78],[1.05,6.55]],'front');
    // The card sits in a chrome holder with typed lines on it.
    k.box([-2,6.5,z+3.05],[2,6.74,z+4.2],240,.1);
    k.box([-1.7,6.6,z+3.2],[1.7,6.8,z+4.05],230);
    for (const [x,X,h] of [[-1.35,1.2,3.75],[-1.35,.5,3.45]])
        k.face([[x,6.82,z+h],[X,6.82,z+h],[X,6.82,z+h+.12],[x,6.82,z+h+.12]],[0,0,z],41);
    pull(k,-2.1,2.1,6.45,z+1.75,.7,.24,240);
    for (const x of [-2.1,2.1]) k.box([x-.45,6.5,z+1.4],[x+.45,6.7,z+2.1],240,.1);
}

// A steel cabinet with pressed panels, card holders and a lock.
function cabinet(k) {
    for (const x of [-5.3,5.3]) for (const y of [-5.1,5])
        k.lathe([[0,0],[1,0],[1.05,.25],[.7,.6]],241,{at:[x,y],sides:12});
    k.box([-6.1,-6,.4],[6.1,5.9,1],241);
    k.box([-6.45,-6.25,.8],[6.45,6.1,17.1],'paint',.6);
    k.box([-6.6,-6.4,16.75],[6.6,6.35,17.65],'paint',.45);
    // Pressed panels stiffen the sides and the back.
    for (const [yaw,reach,wide] of [[90,6.45,5.3],[-90,6.45,5.3],[180,6.25,5.4]]) k.at([0,0],yaw,()=>{
        for (const [z,Z] of [[1.9,8.5],[9.4,16]])
            relief(k,[-wide,z],[wide,Z],[[0,reach-.1],[0,reach+.02],[.35,reach+.16],[.8,reach+.16],[1.15,reach+.03]],'paint');
    });
    for (const z of [1.25,6.45,11.65]) drawer(k,z);
    k.tube([[4.3,6.5,15.6],[4.3,7,15.6]],.5,236,12);
    k.box([4.22,6.95,15.4],[4.38,7.04,15.8],241);
}

export default {
    name:'Filing cabinet',
    surface:pick({41:'steel',230:'paper',240:'chrome',236:'chrome',241:'matte'},'paint'),
    // The leaning copies only just fit their cells. Nothing on the front may
    // stand farther out than the drawer pulls, about 7.4 before this scale.
    build:k=>k.within(([x,y,z])=>[x*.99,y*.99,z*.99],()=>cabinet(k)),
};

// A high round seat on four thin black rods. The back pair carry a curved rest.
import {pair} from './chair-parts.js';
import {pick} from './surface.js';

const w=2.8, d=2.8, seat=9.2, top=13.9;
function chair(k) {
    pair(s=>{
        k.tube([[s*w,d,0],[s*w,d,seat-.5]],.36,'rod',3);
        k.tube([[s*w,-d,0],[s*w,-d,top-.8]],.36,'rod',3);
    });
    k.lathe([[0,seat-.6],[3.9,seat-.6],[4.25,seat-.35],[4.25,seat-.1],[3.9,seat+.12],[0,seat+.2]],'pad',{sides:10});
    // The rest curves round the sitter, outside the rods.
    const arc=[-1,-.7,-.35,0,.35,.7,1].map(t=>[t*3.9,-d-.1-1.1*(1-t*t)]);
    k.loft(arc.map(([x,y],i)=>{
        const h=i%6 ? 1.05 : .75;
        return [[-.42,-h*.7],[.42,-h*.7],[.45,0],[.36,h*.8],[0,h],[-.36,h*.8],[-.45,0]].map(([u,z])=>[x,y+u,top-1+z]);
    }),'pad');
}

export default {
    name:'Wire bar chair',
    placed:15,
    copies:[
        {cells:{'15F35':[0,0,0]},at:[16.75,16.25]},{cells:{'15F37':[0,0,0]},at:[15.25,15.75],yaw:180},
        {cells:{'15F38':[0,0,0]},at:[15.75,15.25],yaw:90},{cells:{'15F39':[0,0,0]},at:[17,16],yaw:-135},
    ],
    look:{pad:225,rod:70},
    surface:pick({pad:'plastic'},'steel'),
    soft:true,
    build:chair,
};

// A molded seat and back on one chrome tube bent like a Z. The port has it in
// orange, and the Megapol tubes a smaller one in tan.
import {ring} from '../seating.js';
import {dish, sized} from './chair-parts.js';
import {pick} from './surface.js';

function chair(k) {
    // The foot is under the back of the seat; the tube leans forward to the
    // front edge, returns beneath the seat and climbs behind the back pad.
    k.tube([[0,-.4,.45],[0,.6,.7],[0,7,4.4],[0,7.7,4.95],[0,7.2,5.35],[0,-1,5.6],[0,-1.8,6],[0,-2.1,6.8],[0,-2.5,11.4]],.55,'chrome',4);
    k.loft([[.75,0],[1,.12],[1,.3],[.6,.62]].map(([size,z])=>ring(12,1.6*size,2.3*size,.6).map(([x,y])=>[x,y-.4,z])),'chrome');
    // Both pads are dished and roll over at the rim.
    const rings=[[0,-.3],[.9,-.3],[1,0],[.93,.3],[.5,.26],[0,.24]];
    dish(k,ring(18,5,4.9,.55),rings,(x,y,h)=>[x,y+4.6,5.95+h+.02*x*x-.012*y*(y<0 ? -y : 2*y)],'pad');
    dish(k,ring(18,4.9,2.05,.5),rings,(x,z,h)=>[x,-2-.12*z+.04*x*x+h*1.3,z+11],'pad');
}

const tan={pad:129,chrome:83};
export default {
    name:'Cantilever Z-chair',
    placed:28,
    copies:[
        {cells:{'08F122':[0,0,0]},at:[11.25,13.75],yaw:180},{cells:{'08F123':[0,0,0]},at:[12.25,12.75],yaw:90},{cells:{'08F124':[0,0,0]},at:[14,14]},
        {cells:{'35F19':[0,0,0]},at:[12,14],yaw:-90,shape:'small',look:tan},{cells:{'35F20':[0,0,0]},at:[12.75,12.25],shape:'small',look:tan},
    ],
    look:{pad:114,chrome:234},
    surface:pick({pad:'plastic'},'chrome'),
    soft:true,
    build:(k,shape)=>sized(k,shape ? .9 : 1,()=>chair(k)),
};

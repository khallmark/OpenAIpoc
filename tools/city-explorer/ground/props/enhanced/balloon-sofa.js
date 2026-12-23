// Overstuffed blue leather in a thin pipe frame: a chair, and a loveseat drawn
// down a little so that it fits its one tile.
import {bend} from './cantilever-chair.js';
import {pipe, roll, rounded, slab} from './sofa-parts.js';

function balloon(k,shape='chair') {
    const half=shape==='chair' ? 7.7 : 10.9, arm=half-2.2;
    slab(k,rounded([-5.6,1.6],[6.6,4.5],1.5),[-half+.3,half-.3],'leather',{ease:1.3});
    slab(k,[[-6.8,2],[-3.6,2],[-3.6,8.4],[-6.8,8.4]],[-half+1.2,half-1.2],'leather',{ease:1});
    // One roll goes round the seat as arms and lower back. A fatter one tops the back.
    const side=[[arm,5.2,5.6],[arm-.1,-1.2,5.8],[arm-1.7,-3.8,6.1]];
    roll(k,[...side,...side.slice().reverse().map(([x,...p])=>[-x,...p])],2.15,'leather');
    roll(k,[[.3-arm,-4.5,8.7],[0,-5.1,9.1],[arm-.3,-4.5,8.7]],2.4,'leather');
    const tube=s=>[[s*(half-1.5),5.2,1.8],[s*(half+.3),6.4,.45,1],[s*(half+.3),-8,.45,1.6],[s*(half+.3),-8,8.9,2.4]];
    pipe(k,bend([...tube(-1),...tube(1).reverse()],2),.42,'pipe');
}
const seat=(tag,yaw,at,shape)=>({cells:{[tag]:[0,0,0]},yaw,at,shape});
export default {
    name:'Balloon sofa',
    placed:146,
    copies:[seat('12F95',0,[15,15.5],'chair'),seat('12F96',270,[11.5,15],'chair'),seat('14F95',270,[9.2,12],'sofa'),seat('14F96',0,[12,10.4],'sofa')],
    look:{leather:100,pipe:119},
    soft:true,
    surface:key=>key==='pipe' ? 'steel' : 'leather',
    build:balloon,
};

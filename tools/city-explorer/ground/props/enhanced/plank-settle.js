// A high-backed settle built from planks. It fills its tile, and rows of them
// stand end to end.
import {each, slab} from './sofa-parts.js';

function settle(k) {
    each(s=>{
        const x=[s*11.95,s*9.9].sort((a,b)=>a-b);
        slab(k,[[-8,0],[-4.4,0],[-4.4,12.6],[-5.1,13.2],[-7.3,13.2],[-8,12.6]],x,'end',{ease:.45});
        slab(k,[[-4.4,0],[6.6,0],[7.9,5],[7.4,6.8],[-4.4,7]],x,'end',{ease:.45});
    });
    for (let i=0;i<5;i++) k.prism([[-7.2,.6],[-5.9,.6],[-6.3,12.1],[-7.4,12.1]],'x',-9.9+i*3.96+.12,-9.9+(i+1)*3.96-.12,i%2 ? 'plank' : 'light');
    k.prism([[-8,11.9],[-5.5,11.9],[-5.5,12.7],[-8,12.7]],'x',-9.9,9.9,'light');
    for (let i=0;i<4;i++) k.prism([[-5.9+i*3.2,3.5],[-2.95+i*3.2,3.5],[-2.95+i*3.2,4.4],[-5.9+i*3.2,4.4]],'x',-9.9,9.9,i%2 ? 'light' : 'plank');
}
export default {
    name:'Plank settle',
    placed:96,
    copies:[{cells:{'03F207':[0,0,0]},yaw:0,at:[12,8.2]},{cells:{'03F208':[0,0,0]},yaw:270,at:[8.4,12]}],
    look:{end:178,plank:177,light:174},
    surface:()=>'wood',
    build:settle,
};

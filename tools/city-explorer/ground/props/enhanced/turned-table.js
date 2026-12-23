// A round wooden table on one turned foot, bare or with a telephone and a picture.
import {disc} from './table-parts.js';
import {pictureFrame, telephone} from './table-wares.js';

const T=8.8;
const things={
    phone:k=>k.at([.9,-.7,T],-40,()=>k.within(([x,y,z])=>[x*1.35,y*1.35,z*1.45],()=>telephone(k))),
    picture:k=>{
        k.at([2.4,1.6,T],-65,()=>k.within(([x,y,z])=>[x*1.15,y*1.15,z*1.2],()=>telephone(k)));
        k.at([-5.2,-2.4,T],-35,()=>pictureFrame(k,2.7,8.2,.2));
    },
};
function turned(k, item) {
    k.lathe([[0,7.4],[7.8,7.4],[8.9,7.6],[9.4,8],[9.4,8.4],[8.9,8.7],[8.5,T]],b=>b<2 ? 'under' : 'edge',{sides:24});
    disc(k,8.5,T,24,'top');
    k.lathe([[4.9,0],[5,.5],[4.5,1.3],[3,2.1],[1.7,2.5],[1.9,2.9],[1.9,3.3],[1.4,3.6],[1.4,4.5],[1.9,4.8],[1.9,5.2],[1.5,5.5],[1.7,6.3],[3,7.4]],
        b=>[4,5,8,9].includes(b) ? 'ring' : 'foot',{sides:4});
    things[item]?.(k);
}

const brown={top:180,edge:174,under:78,foot:174,ring:181,phone:233,dial:230,handset:225,frame:114,picture:132};
export default {
    name:'Turned wood table',
    placed:24,
    copies:[
        {cells:{'05F15':[0,0,0]},look:brown}, {cells:{'26F36':[0,0,0]},look:{...brown,top:119,edge:116,foot:119,ring:66}},
        {cells:{'04F197':[0,0,0]},at:[12,12,0],shape:'phone',look:brown},
        {cells:{'04F198':[0,0,0]},at:[12,12,0],shape:'picture',look:{...brown,handset:132}},
    ],
    surface:key=>({phone:'glaze',dial:'glaze',handset:'plastic',picture:'glaze'})[key] ?? 'wood',
    build:turned,
};

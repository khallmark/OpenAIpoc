// A long blue sofa between two curved wooden ends, each edged with a thick
// mottled trim. Its two tiles always stand together.
import {each, leaned, rounded, slab, wing} from './sofa-parts.js';

const half=17.4;
function sofa(k) {
    const curve=[[-7,8.6],[-6,8.3],[-4.4,6.9],[-2,5.4],[1,4.4],[4,3.9],[6,3.2],[6.8,2]];
    each(s=>{
        wing(k,curve.map(([y,z])=>[y,z-.1]),[s*(half-2.1),s*(half-.5)].sort((a,b)=>a-b),'end');
        k.box([s*(half-1.3)-1.2,-7.9,0],[s*(half-1.3)+1.2,-6.2,9],'trim',.5);
        k.tube([...curve,[6.6,.9],[6.2,.6]].map(([y,z])=>[s*(half-1.3),y,z]),1.25,'trim',4);
    });
    const x=[1.8-half,half-1.8], ease={ease:.05};
    k.prism([[-5.8,0],[4.6,0],[4.6,1.2],[-5.8,1.2]],'x',...x,'under');
    slab(k,rounded([-6,1],[6.2,3.6],1.1),x,'cloth',ease);
    slab(k,leaned(rounded([-6.4,1.4],[-3.4,5.6],.9),-.06,2),x,'cloth',ease);
    slab(k,leaned(rounded([-6.5,5],[-4,7.4],1),-.06,2),x,'cloth',ease);
}
export default {
    name:'Spaceport sofa',
    placed:34,
    copies:[
        {cells:{'10F44':[0,0,0],'10F43':[1,0,0]},yaw:0,at:[24,14.5]},
        {cells:{'10F46':[0,0,0],'10F45':[0,1,0]},yaw:270,at:[15.5,26]},
        {cells:{'10F47':[0,0,0],'10F48':[1,0,0]},yaw:180,at:[24,13]},
        {cells:{'10F50':[0,0,0],'10F49':[0,1,0]},yaw:90},
    ],
    look:{cloth:205,end:181,trim:93,under:78},
    surface:key=>key==='end' ? 'wood' : key==='under' ? 'matte' : 'fabric',
    build:sofa,
};

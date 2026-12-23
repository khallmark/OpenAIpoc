// A giant leaf that people walk up. It lies on a root stump at the height of the
// next floor and droops over three more tiles to the ground. Other maps mix the
// stump with other middle tiles, so each tile is a piece whose ends meet.
import {clamp, corner, finish, inside, mix, rib, skin, turned} from './alien-parts.js';
import {smooth} from './parts.js';
import {stump} from './alien-roots.js';

// [distance from the stump's end, height of the surface, half width]
const line=[[0,17.6,10.2],[1.2,18.8,11.2],[3.5,19.35,11.7],[8,19.45,11.8],[16,19.4,11.8],[24,18.8,11.8],[32,16.1,11.6],[40,12.8,11.5],[48,9.7,11.5],[56,6.9,11.6],[64,4.6,11.7],
    [72,3.5,11.2],[80,3.3,10],[86,3.2,8.2],[91,3,5.6],[94.5,2.7,2.6],[95.8,2.4,.5]];
const across=[1,.9,.66,.36,.07,0,-.07,-.36,-.66,-.9,-1];
const at=(s,j)=>{
    const [,h,w]=smooth(line,s), edge=Math.abs(j);
    return [s,12+w*j,h-1.7*edge**2.6*(w/11.8)+(j===0 ? .4 : 0)-.12*Math.sin(s*.8+j*2)*edge];
};

function leaf(k,{piece}) {
    const from=piece*24, steps=[0,1.2,3.5,8,12,16,20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80,84,88,91,94.5,95.8].filter(s=>s>=from && s<=from+24);
    const local=([x,y,z])=>[x-from,y,Math.max(2.03,z)];
    const rings=steps.map(s=>{
        const top=across.map(j=>local(at(s,j))), under=across.slice(1,-1).reverse().map(j=>{
            const [x,y,z]=at(s,j), thick=1.1*(1-Math.abs(j)**3)*(smooth(line,s)[2]/11.8);
            return local([x,y,z-(j===0 ? .4 : 0)-thick]);
        });
        return [...top,...under];
    });
    const n=across.length;
    skin(k,rings,(b,j)=>j<0 || j>=n-1 ? 'under' : piece===0 && b<2 ? 'lip' : j===4 || j===5 ? 'rib' : j===0 || j===n-2 ? 'edge' : 'leaf',{ends:[true,true]});
    // Side veins run from the midrib toward the tip.
    for (let s=Math.max(from+1,5);s<Math.min(from+20,88);s+=5.5) for (const m of [-1,1]) {
        const w=[0,.3,.6,.85].map(t=>at(Math.min(s+t*4,from+24),m*t)).map(local);
        rib(k,w,w.map(()=>[0,0,1]),[.4,.35,.3,.08],[.3,.26,.2,.04],'vein');
    }
    if (piece===0) stump(k,17.9,4,[12,12]);
}

const copies=(yaw,piece,tags,lip=142)=>tags.split(' ').map(tag=>({cells:{[tag]:corner},shape:{piece},...turned(yaw),...(piece===0 ? {look:{...look,lip}} : {})}));
const look={leaf:145,edge:145,vein:247,rib:159,under:133,lip:142,body:145,root:117,tip:51,cut:190};
// `vein` also nets the stump.
export default {
    name:'Alien leaf ramp',
    placed:318,
    copies:[
        ...copies(0,0,'39F119',170),...copies(0,0,'42F119 53F145'),...copies(0,1,'39F120'),...copies(0,2,'39F121'),...copies(0,3,'39F122'),
        ...copies(90,0,'39F123',170),...copies(90,0,'42F123 53F149'),...copies(90,1,'39F124'),...copies(90,2,'39F125 42F125'),...copies(90,3,'39F126'),
        ...copies(270,0,'39F130',170),...copies(270,0,'42F130 51F154 53F156 55F152 56F152 57F125'),...copies(270,1,'39F129 51F153'),...copies(270,2,'39F128 51F152'),...copies(270,3,'39F127 51F151'),
        ...copies(180,0,'39F134',170),...copies(180,0,'42F134 53F160 54F160 57F129'),...copies(180,1,'39F133'),...copies(180,2,'39F132'),...copies(180,3,'39F131 42F131')],
    look,
    surface:finish({leaf:'leaf',edge:'leaf',rib:'leaf',vein:'leaf',under:'leaf',lip:'leaf'}),
    soft:true,
    build:(k,shape)=>inside(k,k=>leaf(k,shape)),
};

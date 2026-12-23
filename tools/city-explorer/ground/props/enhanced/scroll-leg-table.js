// The fern stand's table without its plant, and a larger one on the same scrolled
// legs. A wrecked copy of the large one leans on its rim.
import {disc} from './table-parts.js';
import {pedestalTable, scrollLeg} from './table-ferns.js';

function large(k, broken) {
    const top=()=>{
        k.lathe([[0,-1.1],[9.4,-1.1],[10.4,-.9],[10.95,-.5],[10.9,-.2],[10.3,0],[9.8,.05]],b=>b<1 ? 78 : 'edge',{sides:28});
        disc(k,9.8,.05,28,'top');
    };
    const base=()=>{
        k.lathe([[0,2.8],[1.3,2.9],[1.5,3.7],[1,4.3],[1,6.8],[1.6,7.2],[3,8],[0,8]],78,{sides:5});
        for (const yaw of [20,110,200,290]) k.at([0,0],yaw,()=>k.within(([x,y,z])=>[x*1.05,y,z*.82],()=>scrollLeg(k)));
    };
    const lean=(degrees,[x,y,z],draw)=>{
        const a=degrees*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
        k.within(([u,v,w])=>[x+u*c+w*k.tall*s,y+v,z+w*c-u*s/k.tall],draw);
    };
    if (!broken) { k.within(([x,y,z])=>[x,y,z+9.1],top); base(); return; }
    lean(31,[1.4,-.6,5.2],top);
    // The foot has snapped off and lies crushed under the top.
    k.within(([x,y,z])=>[x*.85-2,y*.85+.6,Math.min(z,4.6)*.62+.1],base);
}

export default {
    name:'Scroll-legged table',
    placed:50,
    copies:[
        {cells:{'06F2':[0,0,0]},look:{}},
        {cells:{'05F173':[0,0,0]},shape:'large',look:{top:177,edge:115}},
        {cells:{'33F209':[0,0,0]},shape:'broken',at:[12,12,2],look:{top:90,edge:203}},
    ],
    surface:()=>'wood',
    build:(k,shape)=>{
        if (shape) return large(k,shape==='broken');
        pedestalTable(k);
        disc(k,7.2,9.17,24,117);
    },
};

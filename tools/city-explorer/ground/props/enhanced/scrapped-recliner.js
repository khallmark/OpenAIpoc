// A red swivel recliner with worn padding, thrown out in the scrapyard: still
// upright, slumped with its back broken, or lying on its back.
import {each, leaned, rounded, slab} from './sofa-parts.js';
import {tall} from '../../shapes.js';

function seat(k,broken) {
    slab(k,rounded([-5.4,4.1],[6.4,5.4],.8),[-6.2,6.2],'shell',{ease:.8});
    slab(k,rounded([-4.4,5.2],[5.9,6.5],.9),[-5,5],'pad',{ease:.8});
    // The back narrows to a headrest.
    const back=()=>{
        const rows=[[4.6,6,1.7],[8,5.9,1.7],[12.2,4.9,1.5],[14.4,3,1]], at=([z,w,t],y,by)=>[[-w+by,z],[w-by,z]].map(([x,h])=>[x,-5.2-(h-5)*.16+y*t,h]);
        const wrap=rows.map(r=>[...at(r,-1,1),...at(r,.6,0).reverse()]);
        k.loft(wrap,'shell');
        const pad=rows.slice(0,3).map((r,i)=>[...at([r[0]+(i ? -.1 : 1),r[1]-1.1,r[2]],.5,0),...at([r[0]+(i ? -.1 : 1),r[1]-1.1,r[2]],1.4,.7).reverse()]);
        k.loft(pad,'pad');
    };
    if (broken) k.within(([x,y,z])=>{
        // Snapped at the hinge: it hangs back and to one side.
        const h=(z-5)*tall, a=.75;
        return [x+h*.12,Math.max(-9.5,-5+(y+5)*Math.cos(a)-h*Math.sin(a)*.42),5+(h*Math.cos(a)*.72+(y+5)*Math.sin(a)*.5)/tall];
    },back);
    else back();
    each(s=>{
        if (broken && s<0) return;
        k.tube([[s*6.2,3.6,4.8],[s*7.1,3.9,6.6],[s*7,3.4,8]],.55,'shell',3);
        k.tube([[s*7,4.8,8.1],[s*7,-4.8,8.4]],.8,'arm',3);
    });
}
function base(k) {
    k.tube([[0,0,1.3],[0,0,4.4]],[1.1,.8],'post',4);
    for (let i=0;i<4;i++) {
        const a=(i+.5)*Math.PI/2, [c,s]=[Math.cos(a),Math.sin(a)];
        k.tube([[0,0,1.7],[c*4,s*4,1.4],[c*7.4,s*7.4,.6]],[.8,.65,.5],'leg',3);
        k.tube([[c*6.6,s*6.6,.4],[c*8.2,s*8.2,.4]],.6,'tip',3);
    }
}
function recliner(k,shape='upright') {
    if (shape!=='fallen') {
        base(k);
        return k.within(([x,y,z])=>shape==='upright' ? [x,y,z] : [x,y,z-.6+x*.05],()=>seat(k,shape!=='upright'));
    }
    // Tipped over backward, so the legs point forward.
    k.within(([x,y,z])=>{
        const h=z*tall, a=1.36, c=Math.cos(a), s=Math.sin(a);
        return [x,(y+5)*c-(h-8)*s*.8+.5,Math.max(.05,((y+7.6)*s+(h-7)*c*.8)/tall)];
    },()=>{
        base(k);
        seat(k,false);
    });
}
const seatAt=(tag,yaw,at,shape)=>({cells:{[tag]:[0,0,0]},yaw,at,shape});
export default {
    name:'Scrapped recliner',
    placed:159,
    copies:[seatAt('33F184',270,[14.5,15.8],'upright'),seatAt('33F180',0,[15.5,15],'upright'),seatAt('33F183',270,[13.5,15],'slumped'),seatAt('33F185',205,[13,11.6],'fallen')],
    look:{shell:164,pad:171,arm:135,post:75,leg:239,tip:222},
    surface:key=>({shell:'leather',pad:'fabric',arm:'plastic',post:'matte'})[key] ?? 'steel',
    build:recliner,
};

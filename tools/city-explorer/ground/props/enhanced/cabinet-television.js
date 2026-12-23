// A television in a wooden cabinet on turned feet, with a glazed blue horse's
// head on top. The sprites show the screen, the top and one end.
import {frame, flat, on, over, above} from '../machines.js';
import {circle, limb} from './parts.js';

function horse(k) {
    k.lathe([[0,0],[3.2,0],[3.3,.25],[2.9,.6],[2.3,1.1]],'blue',{sides:5});
    limb(k,[[.2,0,1.2,2.3],[.6,0,3,1.8],[1,0,5,1.6],[1,0,7,1.65],[.6,0,8.4,1.45]],6,'blue',8);
    limb(k,[[.8,0,8.5,1.45],[-.8,0,7.9,1.3],[-2.6,0,6.6,.95],[-3.6,0,5.9,.9]],6,'blue',8);
    limb(k,[[2.4,0,2,.6],[2.9,0,4.4,1],[2.8,0,7,1.15],[1.8,0,9.3,1],[.2,0,10,.6]],7,'mane',6);
    for (const y of [-.75,.75]) k.loft([[8.9,.5],[9.9,.4],[10.7,.06]].map(([h,r],i)=>
        [[-r,-r],[r,-r],[r,r],[-r,r]].map(([a,b])=>[.2+a,y*(1+i*.12)+b*.7,h/k.tall])),'blue');
}

function television(k) {
    for (const x of [-8.7,8.7]) for (const y of [-3.7,3.7])
        k.loft([[.45,0],[.75,.9],[.75,1.3]].map(([r,z])=>circle(6,a=>[x+r*Math.cos(a),y+r*Math.sin(a),z])),'side');
    k.box([-9.9,-4.9,9.2],[9.9,4.95,10.1],'case',.22);
    k.box([-9.9,-4.9,1.2],[9.9,4.95,1.95],'case',.2);
    for (const s of [-1,1]) k.box([s*9.5-.35,-4.8,1.9],[s*9.5+.35,4.75,9.25],'side');
    k.box([-9.2,-4.75,1.9],[9.2,-4.2,9.25],'side');
    const h=3.68*k.tall;
    on(k,[0,4.2,5.57],over,above,()=>{
        frame(k,9.2,h,.5,.7,.6,'case',2);
        frame(k,8.6,h-.6,1,.5,.42,'trim',3);
        // A blue picture with a slanting reflection.
        const [w,t]=[8.2,h-1];
        flat(k,[[-w,-t],[w,-t],[w,t],[-w,t]],101,.2);
        flat(k,[[1.2,-t],[w,-t],[w,t*.55]],102,.24);
        flat(k,[[4,-t],[w,-t],[w,-t*.1]],104,.28);
        flat(k,[[-w,t],[-w,t*.35],[-1.6,-t],[1.6,-t],[-4.4,t]],99,.24);
        flat(k,[[-3.2,t],[-1.9,t],[4.1,-t*.45],[3.1,-t*.7]],98,.28);
    });
    k.at([-1,-.2,10.1],-45,()=>horse(k));
}

const copy=(tag,x,y,look)=>({cells:{[tag]:[0,0,0]},at:[x,y],look});
export default {
    name:'Cabinet television',
    placed:16,
    copies:[copy('14F61',12.3,13.3,{case:95,side:180}),copy('15F114',13.6,15.4,{case:170,side:167})],
    look:{trim:222,blue:101,mane:64},
    surface:key=>({case:'wood',side:'wood',trim:'plastic'})[key] ?? 'glaze',
    build:television,
};

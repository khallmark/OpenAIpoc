// A green globe under a blue-topped glass dome, on a wooden stand with four
// corner posts. Props have no see-through material, so thin ribs mark the glass
// and leave the globe in view.
import {circle} from './parts.js';

function lamp(k) {
    k.box([-5,-5,.2],[5,5,8.4],'dark');
    for (const x of [-1,1]) for (const y of [-1,1]) k.within(([u,v,z])=>[x*u,y*v,z],()=>{
        k.box([2.9,2.9,0],[7.3,7.3,8.7],'wood',.25);
    });
    for (const s of [-1,1]) k.box([-.7,Math.min(s*4.9,s*5.4),.4],[.7,Math.max(s*4.9,s*5.4),8.2],'strip');
    k.lathe([[6.9,8.3],[6.95,8.9],[6.7,9.15],[6.1,9.15],[5.9,8.7],[0,8.6]],band=>band<4 ? 'rim' : 'dark',{sides:14});
    k.ball([0,0,10.4],[5.3,5.3,5.3/k.tall],'globe',{sides:22,rows:12});
    const arc=a=>[6.5*Math.cos(a),13.8+6.5*Math.sin(a)/k.tall];
    const cap=[62,70,80,90].map(d=>arc(d*Math.PI/180));
    k.lathe(cap,'cap',{sides:10});
    k.face(circle(20,a=>[cap[0][0]*Math.cos(a),cap[0][0]*Math.sin(a),cap[0][1]]),[0,0,19],'cap');
    for (let i=0;i<8;i++) k.at([0,0],i*45+22.5,()=>
        k.tube([[6.5,0,9],[6.5,0,13.8],...[20,42,62].map(d=>{ const [r,z]=arc(d*Math.PI/180); return [r,0,z]; })],.13,'rib',4));
}

export default {
    name:'Domed lamp',
    placed:15,
    copies:[{cells:{'15F246':[0,0,0]},at:[13,13]},{cells:{'21F162':[0,0,0]},at:[13,13,0]}],
    look:{wood:173,dark:134,strip:200,rim:99,globe:226,cap:199,rib:110},
    surface:key=>({wood:'wood',dark:'matte'})[key] ?? 'glass',
    build:lamp,
};

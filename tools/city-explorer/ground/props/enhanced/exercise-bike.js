// A gym bicycle that stands still: a black housing on bronze legs, a saddle at
// one end and handlebars at the other. The rider faces along -x. The sprites round
// the housing at the saddle for one facing and at the handlebars for the other.
import {turned} from '../machines.js';
import {block, mirror} from './gym-parts.js';

function housing(k) {
    // The housing is round behind and square in front, as wide as its flywheel.
    const line=[[-6.4,.9],[-6.6,1.4],[-6.6,5.6],[-5.6,6.7],[-2,6.8],[2.6,6.6],[4.7,5.9],[6.1,4.3],[6.5,2.7],[6,1.3],[5.4,.8]];
    const ring=(y,inset)=>line.map(([x,z])=>[x-Math.sign(x)*inset,y,z+(z>3 ? -inset : inset)/k.tall]);
    k.loft([ring(-3.1,.5),ring(-2.6,0),ring(2.6,0),ring(3.1,.5)],'body');
    mirror(s=>{
        // A steel rail follows the top edge, and the legs stand outside it.
        k.tube([[-6.3,s*3,6.2],[1.8,s*3.1,6.1],[5.6,s*3,3.6]],.35,'rail',3);
        for (const x of [-4.9,4.3]) {
            k.lathe([[1.22,.5],[1.18,4.6],[0,5.2]],'bronze',{at:[x,s*3.3],sides:3});
            k.lathe([[1.4,0],[1.22,.5]],'foot',{at:[x,s*3.3],sides:3});
        }
        turned(k,[-.6,s*3.2,3.5],s>0 ? [[1.45,-.4],[1.45,.6],[0,.8]] : [[0,-.8],[1.45,-.6],[1.45,.4]],'bronze',4);
        // Cranks point opposite ways.
        k.tube([[-.6,s*4,3.5],[-.6+s*1.2,s*4.1,3.5-s*1.3]],.3,'rail',3);
        block(k,[-1.4+s*1.2,Math.min(s*4,s*5.4),3.25-s*1.3],[.2+s*1.2,Math.max(s*4,s*5.4),3.7-s*1.3],'foot');
    });
}

function bike(k,round='saddle') {
    const s=round==='saddle' ? 1 : -1;
    k.within(([x,y,z])=>[s*x,y,z],()=>housing(k));
    // Handlebars on a raked stem.
    k.tube([[-2.6,0,6.6],[-4.3,0,9.2],[-5.4,0,11.4]],[.6,.5,.45],'rail',4);
    k.tube([[-4.6,-5.6,11.5],[-5.4,-4.2,11.5],[-5.4,4.2,11.5],[-4.6,5.6,11.5]],.45,'rail',3);
    mirror(s=>k.tube([[-4.9,s*5.1,11.5],[-4.2,s*6.3,11.5]],.6,'grip',3));
    k.lathe([[.6,6.5],[.55,8.8]],'rail',{at:[3.7,0],sides:3});
    // The saddle is broad behind and narrow in front.
    const seat=[[-.2,.5],[.6,.8],[2.4,1.3],[4.4,2.5],[5.9,2.6],[6.6,1.7]];
    const loop=(z,g)=>[...seat.map(([x,w])=>[3.4+(x-3.4)*g,w*g,z]),...[...seat].reverse().map(([x,w])=>[3.4+(x-3.4)*g,-w*g,z])];
    k.loft([loop(8.7,.7),loop(9.2,1),loop(9.7,1),loop(10.1,.75)],'seat');
}

export default {
    name:'Exercise bike',
    placed:58,
    copies:[{cells:{'02F73':[0,0,0]},at:[12.5,17.2]},{cells:{'04F48':[0,0,0]},at:[14.5,15.6]},
        {cells:{'02F74':[0,0,0]},at:[12.5,17.2],yaw:180,shape:'handlebars'},{cells:{'04F49':[0,0,0]},at:[14.5,15.6],yaw:180,shape:'handlebars'},{cells:{'10F170':[0,0,0]},at:[12,13],yaw:180,shape:'handlebars'}],
    look:{body:208,rail:221,bronze:162,foot:120,grip:41,seat:24},
    surface:key=>({body:'paint',rail:'chrome',bronze:'gold',foot:'plastic',grip:'plastic',seat:'leather'})[key],
    build:bike,
};

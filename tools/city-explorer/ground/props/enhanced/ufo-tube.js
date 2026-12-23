// Broken lengths of the glass tubes around the landed UFOs, and slatted ramps.
import {tall} from '../../shapes.js';
import {patch} from './ufo-parts.js';

// The tube is a circle over three tiles, so each tile holds a different arc of
// it. The arc runs in the x direction, with the tube's middle at `mid`.
const R=33, H=35.2, E=11.98;
function shell(k,mid,floor,from,to,steps,{limit=[-E,E,0,19.99],bands=[]}) {
    const [l,r,b,t]=limit, clamp=(v,a,c)=>Math.max(a,Math.min(c,v));
    const at=(i,d)=>{
        const a=from+(to-from)*i/steps;
        return [clamp(mid+(R+d)*Math.sin(a),l,r),clamp((H-(R+d)*Math.cos(a))/tall-floor,b,t)];
    };
    for (let i=0;i<steps;i++) {
        const ink=bands.includes(i) ? 'rust' : 'glass', [p,q,P,Q]=[at(i,.6),at(i+1,.6),at(i,-.6),at(i+1,-.6)];
        const a=from+(to-from)*(i+.5)/steps, out=[Math.sin(a),0,-Math.cos(a)/tall];
        // Rust-colored hoops mark the joints at both ends of the tile.
        for (const [y,Y,tone] of [[-E,-10.8,'rust'],[-10.8,10.8,ink],[10.8,E,'rust']]) {
            patch(k,[[p[0],y,p[1]],[p[0],Y,p[1]],[q[0],Y,q[1]],[q[0],y,q[1]]],out,tone);
            patch(k,[[P[0],y,P[1]],[P[0],Y,P[1]],[Q[0],Y,Q[1]],[Q[0],y,Q[1]]],out.map(v=>-v),tone);
        }
        for (const y of [-E,E]) patch(k,[p,q,Q,P].map(([x,z])=>[x,y,z]),[0,y,0],'rust');
    }
    for (const [i,way] of [[0,-1],[steps,1]]) {
        const [p,P]=[at(i,.6),at(i,-.6)], a=from+(to-from)*i/steps, s=way*Math.sign(to-from);
        patch(k,[[p[0],-E,p[1]],[p[0],E,p[1]],[P[0],E,P[1]],[P[0],-E,P[1]]],[s*Math.cos(a),0,s*Math.sin(a)/tall],'rust');
    }
}
const lean=x=>-Math.asin(x/R), climb=z=>-Math.acos((H-z*tall)/R);

function tube(k,{part}) {
    if (part==='foot') {
        shell(k,24,0,lean(12),climb(19.6),8,{bands:[7]});
        k.box([-E,-E,0],[E,E,.8],'metal');
        k.box([10.4,-E,.8],[E,E,2.4],'rust');
        for (const y of [-11.9,11.1]) k.prism([[-7.4,.8],[10.4,.8],[10.4,2.6],[3,3.9],[-3.4,7.6]],'y',y,y+.8,'metal');
    }
    if (part==='floor') shell(k,0,0,lean(12),lean(-12),4,{});
    if (part==='side') shell(k,24,20,climb(20),-Math.PI+Math.asin(12/R),7,{});
    if (part==='crown') shell(k,0,40,-Math.PI+Math.asin(12/R),-Math.PI-Math.asin(12/R),4,{});
}

// Two tiles long, climbing 19 units toward -y.
function ramp(k) {
    const z=y=>9.6-y*.4, slats=15, step=47/slats;
    k.loft([-23.9,23.9].map(y=>[[-11.9,y,z(y)-1.05],[11.9,y,z(y)-1.05],[11.9,y,z(y)-.45],[-11.9,y,z(y)-.45]].map(p=>[p[0],p[1],Math.max(0,p[2])])),'gap');
    for (let i=0;i<slats;i++) {
        const y=-23.5+i*step, Y=y+step*.62;
        k.loft([[y,-.6],[y+.15,.1],[Y-.15,.1],[Y,-.6]].map(([v,h])=>[[-11.9,v,Math.max(0,z(v)+h-.5)],[11.9,v,Math.max(0,z(v)+h-.5)],[11.9,v,Math.max(.05,z(v)+h)],[-11.9,v,Math.max(.05,z(v)+h)]]),'slat');
    }
    for (const x of [-11.9,11.1]) k.loft([-23.9,23.9].map(y=>[[x,y,Math.max(0,z(y)-1.2)],[x+.8,y,Math.max(0,z(y)-1.2)],[x+.8,y,z(y)+.25],[x,y,z(y)+.25]]),'gap');
}

const look={glass:14,rust:182,metal:78}, bright={...look,glass:225};
const piece=(tag,part,yaw,tint=look)=>({cells:{[tag]:[0,0,0]},shape:{part},at:[12,12,0],yaw,look:tint});

export default [
    {name:'Broken people tube',placed:182,look,surface:key=>key==='glass' ? 'glass' : key==='rust' ? 'paint' : 'steel',build:tube,copies:[
        piece('51F210','foot',0),piece('51F209','foot',180),piece('51F207','side',0),piece('51F208','side',180),
        piece('51F205','crown',0),piece('51F206','floor',0),piece('57F211','foot',90,bright),piece('57F210','foot',270,bright)]},
    {name:'Slatted ramp',placed:8,look:{slat:28,gap:45},surface:()=>'steel',build:ramp,copies:[
        {cells:{'57F215':[0,0,0],'57F216':[0,1,0]},at:[12,24,0]},{cells:{'57F214':[0,0,0],'57F213':[0,1,0]},at:[12,24,0],yaw:180}]},
];

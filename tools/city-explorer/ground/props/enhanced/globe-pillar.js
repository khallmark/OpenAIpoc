// An eight-sided stone pillar with rippled faces, under a bronze globe or a
// spire. The sprites are two different tiles: the church stands the spire on
// the globe's roof, but the globe also stands alone in the Senate.
import {circle} from './parts.js';

// Each face is its own strip, a hair wider than its side, so that the edges
// between them stay sharp.
export function pillar(k,r,profile) {
    for (let side=0;side<8;side++) {
        const a=side*Math.PI/4, half=Math.tan(Math.PI/8);
        const point=([q,z],s)=>{ const d=r+q, w=s*(d*half+.015); return [d*Math.cos(a)-w*Math.sin(a),d*Math.sin(a)+w*Math.cos(a),z]; };
        for (let i=1;i<profile.length;i++)
            k.face([point(profile[i-1],-1),point(profile[i-1],1),point(profile[i],1),point(profile[i],-1)],[0,0,(profile[i-1][1]+profile[i][1])/2],'stone');
    }
    const [q,z]=profile.at(-1);
    k.face(circle(8,(a,i)=>{ const b=a+Math.PI/8, d=(r+q)/Math.cos(Math.PI/8); return [d*Math.cos(b),d*Math.sin(b),z]; }),[0,0,0],'stone');
}
// Ripples from the floor up to `top`.
export const ripples=(n,top,deep)=>Array.from({length:n*4+1},(_,i)=>[deep*(Math.cos(i*Math.PI/2)-1)/2,top*i/(n*4)]);

function globe(k) {
    pillar(k,7.15,ripples(3,10.7,.75));
    k.lathe([[6.2,10.65],[6.2,11],[5.4,11.2]],'metal',{sides:20});
    const r=7, sides=20, rows=11;
    k.loft(Array.from({length:rows-1},(_,i)=>{
        const t=(-.42+(i+.6)/(rows-1)*.92)*Math.PI;
        return circle(sides,a=>[r*Math.cos(t)*Math.cos(a),r*Math.cos(t)*Math.sin(a),13.6+r*Math.sin(t)/k.tall]);
    }),'metal');
}

export default {
    name:'Globe pillar',
    placed:240,
    copies:[{cells:{'01F94':[0,0,0]},at:[12,12]}],
    look:{stone:18,metal:246},
    surface:key=>key==='metal' ? 'gold' : 'matte',
    soft:true,
    build:globe,
};

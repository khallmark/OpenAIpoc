// Things that stand on the tables. Each stands on z=0 around the origin and
// faces +y. The desk fan and the closed book come from the office desks.
import {book, items} from '../tables.js';
import {block, board, molding, rect} from './table-parts.js';
import {circle} from './parts.js';

export {book};
export const deskFan=k=>k.at([0,0,-13],25,()=>k.within(([x,y,z])=>[x+1,y+4.2,z],()=>items.fan(k)));

// A squat telephone with its handset across the top.
export function telephone(k) {
    molding(k,rect([-2.5,-2.4],[2.5,2.9],.7),[[0,0],[0,.45],[.35,.8],[1,1.5],[1.35,2.9],[1.6,3.1]],'phone',{top:'phone'});
    // The dial leans back on the front of the body.
    k.within(([x,y,z])=>[x,2.35-z*.35+y*.87,1.65+z*.55+y*.1],()=>k.within(([x,y,z])=>[x,z,y],()=>
        k.lathe([[1.45,0],[1.45,.3],[1.2,.42],[.55,.42],[0,.42]],b=>b===3 ? 'handset' : 'dial',{sides:4})));
    for (const s of [-1,1]) block(k,[s*1.1-.3,-.7,3],[s*1.1+.3,.9,3.7],'phone');
    k.tube([[-3.1,.1,2.95],[-2.9,.1,3.65],[-1.9,.1,4.25],[0,.1,4.5],[1.9,.1,4.25],[2.9,.1,3.65],[3.1,.1,2.95]],[.75,.72,.5,.45,.5,.72,.75],'handset',4);
}

// A framed picture on a strut.
export function pictureFrame(k, w=2.3, h=5.2, lean=.42) {
    k.within(([x,y,z])=>[x,y-z*lean,z],()=>{
        block(k,[-w,-.25,0],[w,.2,h],'frame');
        k.face([[-w+.55,.24,.4],[w-.55,.24,.4],[w-.55,.24,h-.4],[-w+.55,.24,h-.4]],[0,0,h/2],'picture');
    });
    const back=-h*lean*.7-.2;
    k.sheet([[-.4,back,h*.7],[.4,back,h*.7],[.4,back-1.9,0],[-.4,back-1.9,0]],'frame');
}

// A filter coffee machine: a tower at the back, a head over a steel flask, one foot.
export function coffeeMaker(k) {
    molding(k,[[-2.9,-5.5],[2.9,-5.5],[2.9,3.4],[1.9,5.4],[-1.9,5.4],[-2.9,3.4]],[[0,0],[0,.9],[.3,1.15]],'trim',{top:'trim'});
    board(k,[-2.6,-5.2],[2.6,-.9],[1.1,9.4],'machine',{ease:.4});
    // The head slopes down to the front over the flask.
    k.prism([[-5.2,7.6],[2.8,7.3],[4.2,7.6],[4.2,8.2],[.6,9.9],[-4.8,9.9]],'x',-2.6,2.6,'trim');
    for (const [x,y] of [[-1.2,-3.4],[1.2,-3.4],[0,-1.3]]) k.lathe([[.62,9.85],[.55,10.05],[0,10.05]],'dark',{at:[x,y],sides:3});
    k.lathe([[1.9,1.15],[2.15,1.4],[2.15,5.6],[1.7,6.5],[1.3,6.7],[1.3,7],[0,7.05]],'steel',{at:[0,2.4],sides:6});
    k.tube([[2.1,2.6,5.4],[3.1,2.9,5.2],[3.1,2.9,2.7],[2.1,2.6,2.3]],.3,'dark',3);
}

export function kettle(k) {
    k.lathe([[3.1,0],[3.35,.25],[3.3,1],[2.5,4.2],[1.95,5.4],[1.9,5.7]],'enamel',{sides:8});
    k.lathe([[2,5.6],[1.75,6],[.7,6.4],[.35,6.5],[.55,6.8],[0,7]],'enamel',{sides:8});
    k.tube([[-2.6,0,2.1],[-3.7,0,3.4],[-4.6,0,4.7]],[.8,.6,.42],'enamel',4);
    k.tube([[1.8,0,5.2],[2.35,0,6.6],[1.5,0,8.2],[0,0,8.7],[-1.5,0,8.2],[-2.1,0,6.6],[-1.7,0,5.3]],.24,'dark',3);
}

// A copper pot, open at the top.
export function pot(k, r, h, at, ink='copper') {
    k.lathe([[0,.02],[r*.93,.02],[r,.2],[r,h-.15],[r+.18,h],[r-.15,h],[r-.25,h-.2],[r-.3,.5],[0,.5]],ink,{at,sides:5});
}

export function printer(k) {
    molding(k,rect([-5.6,-7.2],[5.6,5.8],.8),[[.5,0],[.2,.25],[0,.6],[0,2.1],[.3,2.4]],'case',{top:'case'});
    molding(k,rect([-5.2,-7],[5.2,3.6],1),[[0,3.1],[0,4.3],[.5,5.1],[1.5,5.5]],'case',{top:'case'});
    // A dark slot runs between the two halves, with paper lying in the front tray.
    block(k,[-4.9,-6.7,2.3],[4.9,3.1,3.2],'dark');
    block(k,[-3.9,3.4,2.42],[3.9,7.4,2.62],'dark');
    block(k,[-3.2,2.6,2.7],[3.2,6.9,2.85],'page');
    k.within(([x,y,z])=>[x,-4.6-z*1.25+y,4.9+z*.75],()=>block(k,[-3.8,-.2,0],[3.8,.15,3.1],'tray'));
    block(k,[2.6,4.1,2.4],[4.6,5.3,2.65],'dark');
}

// Letters standing in a rack on a leather blotter, with a desk pen.
export function letterRack(k) {
    block(k,[-5.2,-4.6,0],[5.2,4.6,.22],'blotter');
    k.at([-2.3,.6,.2],0,()=>k.within(([x,y,z])=>[x*1.2,y*1.3,z*1.2],()=>{
        block(k,[-2.7,-2.6,0],[2.7,2.4,.35],'rack');
        block(k,[-2.7,2.1,.35],[2.7,2.4,1.9],'rack');
        ['page','rack','page','card','page','rack'].forEach((ink,i)=>k.within(([x,y,z])=>[x,y-z*.12,z],()=>
            block(k,[-2.4,1.5-i*.72,.35],[2.4,1.75-i*.72,3.9+(i%3)*.35],ink)));
    }));
    k.lathe([[1,.2],[.8,.7],[.35,.85],[0,.85]],'dark',{at:[3,-1.6],sides:4});
    k.tube([[3,-1.6,.8],[3.5,-1.1,3.8]],[.26,.16],'dark',3);
}

// A flat folder with a sheet showing.
export function folder(k, ink, w=2.6, d=3.4) {
    block(k,[-w,-d,0],[w,d,.12],ink);
    block(k,[-w+.25,-d+.2,.12],[w-.15,d-.25,.28],'page');
    block(k,[-w,-d,.28],[w,d,.4],ink);
}

// A carved roast on an oval dish.
export function roast(k, at, yaw) {
    k.at(at,yaw,()=>{
        const row=(s,z)=>circle(10,a=>[2.7*s*Math.cos(a),1.9*s*Math.sin(a),z]);
        k.lathe([[2,.02],[2.8,.25],[2.6,.3],[1.8,.14]],'plate',{sides:4,squash:[1,.72]});
        k.loft([row(.72,.12),row(.76,.6),row(.55,1.15),row(.2,1.32)],'meat');
        for (const [x,y] of [[-1.9,.5],[1.85,-.6],[.3,1.4]]) k.lathe([[.42,.2],[.36,.6],[0,.75]],'garnish',{at:[x,y],sides:3});
    });
}
export const plate=(k,x,y,r=1.8)=>k.lathe([[0,.02],[r*.6,.02],[r,.25],[r*.94,.3],[r*.6,.12],[0,.12]],'plate',{at:[x,y],sides:4});
export const goblet=(k,x,y,ink='crystal')=>k.lathe([[.7,0],[.62,.1],[.14,.25],[.14,1.1],[.55,1.5],[.62,2.4],[.5,2.4],[0,1.45]],ink,{at:[x,y],sides:3});

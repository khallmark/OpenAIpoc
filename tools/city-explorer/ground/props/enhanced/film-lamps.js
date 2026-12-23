// Studio lamps on castored stands: a boxy one with red barn doors and a round one
// with amber doors, tipped at the floor. Heads face +y. The sprites are taller than
// a storey, so the poles are shorter here. The backs are inferred.
import {oblong, circle, rim, tip, turned, up} from '../machines.js';
import {rod, plain, stand} from './film-parts.js';

// A barn door hinged at distance `out` from the lens axis, `turn` degrees round it
// and `open` degrees away from straight ahead.
function door(k,turn,open,y,out,wide,far,long) {
    const a=turn*Math.PI/180, b=open*Math.PI/180;
    k.within(([u,v,w])=>{
        const r=out+v*Math.sin(b)+w*Math.cos(b), f=y+v*Math.cos(b)-w*Math.sin(b);
        return [r*Math.cos(a)-u*Math.sin(a),f,up(r*Math.sin(a)+u*Math.cos(a))];
    },()=>{
        const edge=[[-wide,0],[wide,0],[far,long],[-far,long]];
        k.face(edge.map(p=>[...p,0]),[0,long/2,1],'inside');
        k.face(edge.map(p=>[...p,.22]),[0,long/2,-1],'door');
        k.loft([0,.22].map(w=>edge.map(p=>[...p,w])),'door',{caps:false});
    });
}

function lens(k,y,r) {
    turned(k,[0,0,0],[[r+.5,y-.5],[r+.5,y],[r-.1,y-.3]],'rubber',4);
    turned(k,[0,0,0],[[r-.1,y-.3],[0,y+.15]],'lens',4);
}

function boxy(k) {
    stand(k,{reach:9.2,hub:3.1,top:10.6});
    // A fork holds the head by two knobs.
    rod(k,[[-4.1,0,13],[-4.1,0,10.8],[4.1,0,10.8],[4.1,0,13]],.42,'metal');
    for (const s of [-1,1]) rod(k,[[s*3.4,0,13],[s*4.8,0,13]],.8,'rubber',5,true);
    tip(k,[0,13],-12,()=>{
        const ring=([y,w,h,r])=>oblong(w,h,r,1).map(([a,b])=>[a,y,up(b)]);
        k.loft([[-4.4,2.2,2.1,.8],[-3.4,3.4,3.3,.9],[2.2,3.4,3.3,.6]].map(ring),'body');
        rim(k,[[-1.8,3.4,3.3,.8],[-1.8,3.7,3.6,.8],[-1.2,3.7,3.6,.8],[-1.2,3.4,3.3,.8]].map(ring),'body');
        const square=([y,w,h])=>[[-w,-h],[w,-h],[w,h],[-w,h]].map(([a,b])=>[a,y,up(b)]);
        rim(k,[[2,3.3,3.2],[2,3.9,3.8],[2.9,3.9,3.8],[2.9,2.8,2.7],[2.3,2.8,2.7]].map(square),'door');
        lens(k,2.9,2.4);
        rod(k,[[-1.2,-4.2,up(1)],[-1.2,-5.3,up(1)],[1.2,-5.3,up(1)],[1.2,-4.2,up(1)]],.25,'metal',3);
        door(k,0,68,2.9,3.6,3.2,2.9,4.6);
        door(k,180,68,2.9,3.6,3.2,2.9,4.6);
        door(k,90,50,2.9,3.6,3.1,3.6,3.4);
        door(k,270,42,2.9,3.6,3.1,2.8,5);
    });
}

function round(k) {
    stand(k,{reach:8.2,hub:3,top:11.6,turn:40});
    plain(k,[-.7,-.7,11.4],[.7,.7,12.6],'rubber');
    tip(k,[0,13.6],-38,()=>{
        turned(k,[0,0,0],[[0,-3.9],[2,-3.5],[3.2,-1.7],[3.35,1.4]],'body',4);
        turned(k,[0,0,0],[[3.2,-1.2],[3.7,-1.1],[3.7,-.5],[3.3,-.4]],'body',4);
        const ring=([y,r])=>circle(r,12).map(([a,b])=>[a,y,up(b)]);
        rim(k,[[1.3,3.3],[1.3,3.8],[2,3.8],[2,2.9]].map(ring),'door');
        lens(k,2,2.5);
        door(k,0,62,2,3.4,2.5,3,4.4);
        door(k,180,62,2,3.4,2.5,3,4.4);
        door(k,90,55,2,3.4,2.5,2.9,3);
        door(k,270,28,2,3.4,2.5,2.7,4.6);
    });
}

const amber={body:41,door:162,inside:249,lens:158,metal:233,rubber:134}, red={...amber,body:135,door:216,inside:162};
export default {
    name:'Film studio lamp',
    placed:44,
    copies:[
        {cells:{'50F225':[0,0,0]},shape:'round',look:amber},
        {cells:{'50F229':[0,0,0]},shape:'round',yaw:-90,look:amber},
        {cells:{'50F235':[0,0,0]},shape:'boxy',yaw:-90,look:red},
        {cells:{'50F236':[0,0,0]},shape:'boxy',look:red},
    ],
    surface:key=>({metal:'chrome',rubber:'matte',lens:'glaze'})[key] ?? 'paint',
    build:(k,shape)=>shape==='boxy' ? boxy(k) : round(k),
};

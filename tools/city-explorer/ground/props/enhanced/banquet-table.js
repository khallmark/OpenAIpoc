// Laid dinner tables under a white cloth that hangs in folds: a round one, and a
// square one that covers four tiles.
import {block, corners} from './table-parts.js';
import {goblet, plate, roast} from './table-wares.js';

// Walk an outline of [x, y, outward x, outward y]. The folds deepen toward the hem.
function cloth(k, outline, top) {
    const ring=(z,fold,out)=>outline.map(([x,y,u,v],i)=>{ const f=out+fold*(i%2 ? -1 : 1); return [x+u*f,y+v*f,z]; });
    k.loft([ring(.25,.42,0),ring(top-1.3,.22,-.1),ring(top-.25,0,-.15),ring(top,0,-.55)],'cloth',{caps:false});
    k.face(ring(top,0,-.55),[0,0,0],'cloth');
}

const cover=(k,[x,y],yaw)=>k.at([x,y],yaw,()=>{
    roast(k,[0,0],0);
    for (const s of [-1,1]) block(k,[s*3.6-.16,-1.6,.02],[s*3.6+.16,1.6,.12],'silver');
});

function round(k) {
    const n=52, T=6.4;
    cloth(k,Array.from({length:n},(_,i)=>{ const a=i*2*Math.PI/n; return [11*Math.cos(a),11*Math.sin(a),Math.cos(a),Math.sin(a)]; }),T);
    corners(7,7,([x,y])=>block(k,[x-.7,y-.7,0],[x+.7,y+.7,1],'leg'));
    k.at([0,0,T],0,()=>{
        roast(k,[-3.4,4.2],-45);
        roast(k,[4.6,-4.6],-45);
        plate(k,-5.3,-4.2); plate(k,4.8,3.4);
        goblet(k,-1.8,-3.6); goblet(k,1.2,1);
        k.lathe([[0,0],[.85,0],[.85,1.5],[.35,2.1],[.35,2.9],[0,2.9]],'bottle',{at:[-5.6,-7.4],sides:4});
    });
}

function square(k) {
    const T=6.7, h=16, n=13, side=Array.from({length:n},(_,i)=>-h+1+(i+.5)*(2*h-2)/n);
    const outline=[[1,0],[0,1],[-1,0],[0,-1]].flatMap(([u,v])=>[...side.map(t=>[u*h-v*t,v*h+u*t,u,v]),
        [u*(h-.3)-v*(h-.3),v*(h-.3)+u*(h-.3),(u-v)*.7,(u+v)*.7]]);
    cloth(k,outline,T);
    corners(13,13,([x,y])=>block(k,[x-.8,y-.8,0],[x+.8,y+.8,1],'leg'));
    k.at([0,0,T],0,()=>{
        for (const [x,y,yaw] of [[10,0,90],[0,10,0],[-10,0,90],[0,-10,0]]) cover(k,[x,y],yaw);
        for (const [x,y] of [[6,6],[-6,6],[-6,-6],[6,-6]]) goblet(k,x,y);
        // A candlestick in the middle.
        k.lathe([[0,0],[1.5,0],[1.5,.2],[.5,.5],[.3,.9],[.3,4],[.8,4.3],[.8,4.5],[0,4.5]],'gilt',{sides:5});
        k.lathe([[.4,4.5],[.4,6.2],[0,6.25]],'cloth',{sides:3});
        k.lathe([[0,6.2],[.3,6.6],[0,7.5]],'flame',{sides:3});
    });
}

const look={cloth:230,leg:117,plate:17,meat:203,garnish:158,crystal:223,silver:234,bottle:173,gilt:169,flame:213};
export default {
    name:'Banquet table',
    placed:70,
    copies:[
        {cells:{'15F187':[0,0,0]},look}, {cells:{'50F126':[0,0,0]},look:{...look,meat:181}},
        {cells:{'15F199':[0,0,0],'15F197':[1,0,0],'15F198':[0,1,0],'15F196':[1,1,0]},shape:'square',look},
    ],
    surface:key=>({cloth:'fabric',leg:'wood',plate:'glaze',meat:'leather',garnish:'leaf',crystal:'glass',silver:'chrome',bottle:'glass',gilt:'gold',flame:'plastic'})[key],
    build:(k,shape)=>shape ? square(k) : round(k),
};

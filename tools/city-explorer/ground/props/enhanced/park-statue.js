// A marble figure two floors tall, hands on hips, looking over one shoulder.
// The sprite faces the camera, so the back and the far side of the head are
// inferred. x runs across the figure and y points out of its chest. Heights are
// true lengths, up to 60.
import {limb, smooth} from './parts.js';
import {rows, skin} from './marble-bust.js';

// [height, middle across, half width, front, back]
const torso=[[23.6,-.3,1.6,1.4,1.4],[24.6,-.3,4.4,2.6,2.9],[26.4,-.3,6.3,3.3,4],[28.4,-.4,6.6,3.4,4.2],[30.4,-.7,6.1,3.2,3.6],
    [32.6,-1,5.4,3,2.9],[34.6,-1.1,5.2,3,2.7],[36.8,-1,5.6,3.2,2.9],[39.4,-.8,6.4,3.7,3.4],[42,-.6,7,4.1,3.8],
    [44.4,-.5,7.1,4,3.9],[46.4,-.5,6.5,3.3,3.5],[47.8,-.5,4.8,2.6,2.8],[49,-.6,2.9,2.2,2.4],[50.6,-.7,2.3,2,2.2]];
// Muscle pushed out or in: [across, height, spread across, spread up, depth].
// Pairs mirror about the middle.
const chest=[[3.1,42.6,2.5,2,.8],[0,42.4,1,3,-.35],[1.6,37.4,1.3,1.1,.25],[1.6,34.7,1.3,1.1,.22],[0,36,.9,4,-.2],[4,31.5,1.5,3,-.25]];
const back=[[3.2,44,2,2.4,.5],[0,38,.8,7,-.6],[2.8,27,2.2,2.2,.8],[0,27,.5,2.4,-.7]];

// The bust's rings that this smaller head can do without.
const coarse=new Set([8.6,9.5,10.3,16.5,17.4,18.5,19.7,20.9,22.4]);

const bump=(list,x,h)=>list.reduce((n,[x0,h0,sx,sh,d])=>n+d*Math.exp(-(((Math.abs(x)-x0)/sx)**2)-((h-h0)/sh)**2),0);

export function body(k) {
    const cut=18*k.tall, heights=[...new Set([...Array.from({length:21},(_,i)=>23.6+i*27/20),cut])].sort((a,b)=>a-b), sides=28;
    const ring=h=>{
        const [,middle,w,front,rear]=smooth(torso,h);
        return Array.from({length:sides},(_,j)=>{
            const u=j/sides*2*Math.PI, s=Math.sin(u), q=Math.cos(u), x=w*Math.sign(s)*Math.abs(s)**.85;
            const push=Math.abs(q)*bump(q>0 ? chest : back,x,h);
            return [middle+x,Math.sign(q)*((q>0 ? front : rear)*Math.abs(q)**.85+push),h/k.tall];
        });
    };
    k.loft(heights.map(ring),'stone');
    // Closes the waist when the floor above is cut away.
    k.face(ring(cut).map(([x,y,z])=>[x,y,z-.004]),[0,0,0],'stone');
}

function foot(k,ankle,toe) {
    const [x,y]=ankle, d=[toe[0]-x,toe[1]-y], length=Math.hypot(...d), way=d.map(v=>v/length);
    k.within(([u,v,w])=>[x+way[0]*v-way[1]*u,y+way[1]*v+way[0]*u,Math.max(0,w)],()=>{
        limb(k,[[0,-1.5,1.4,1.4],[0,.5,2.3,1.6],[0,length*.55,1.2,1.7],[0,length-.6,.6,1.3]],7,'stone',12);
    });
}

function statue(k) {
    k.at([0,0],-45,()=>{
        body(k);
        // Weight on the leg to the right of the sprite, the other set wide.
        limb(k,[[-3.3,-.3,27,3.5],[-4.1,.2,23,3.45],[-5,.6,18.6,2.6],[-5.4,.7,16,2.25],[-5.9,-.1,12,2.35],[-6.7,-.7,7.4,1.65],[-7.2,-.9,4,1.4],[-7.3,-.8,1.8,1.45]],15,'stone',13);
        limb(k,[[2.9,-.3,27,3.5],[3.7,.3,23,3.45],[4.7,.7,18.4,2.6],[5.1,.8,15.8,2.25],[5.7,-.1,11.8,2.4],[6,-.8,7,1.65],[5.9,-1,4,1.4],[5.9,-.9,1.8,1.45]],15,'stone',13);
        foot(k,[-7.3,-.8],[-11,4]);
        foot(k,[5.9,-.9],[4.6,5.2]);
        // Shoulders, then both arms bent with the hands on the hips.
        limb(k,[[-5,0,46.4,2.2],[-7.4,0,46,2.7],[-9.4,-1,43.8,2.25],[-12,-2.4,39.6,1.75],[-12.7,-2.6,37.4,1.6],[-11.4,-1.3,35.4,1.65],[-8.9,.3,32.4,1.2],[-7.4,.9,30.9,1.15]],17,'stone',12);
        limb(k,[[4.2,0,46.2,2.2],[6.6,0,45.6,2.7],[8.7,-.7,43,2.25],[11.7,-1.4,39,1.75],[12.5,-1.1,37,1.6],[11,.8,35.2,1.65],[7.9,2.7,32.6,1.2],[6.2,3.3,31.4,1.15]],17,'stone',12);
        // The fingers stay above the cut, so none are left behind on the floor below.
        for (const [s,x,y,h] of [[-1,-7.2,1.2,30.8],[1,5.9,2.7,31]]) for (let i=0;i<4;i++)
            limb(k,[[x-s*.2,y-.7+i*.5,h+.6-i*.2,.55],[x-s*1.4,y+.1+i*.6,h+.3-i*.3,.45],[x-s*2.8,y+.5+i*.6,h+.1-i*.35,.32]],3,'stone',5);
        // The head turns toward the left of the sprite.
        const size=.7, base=49.3-7.3*size;
        k.within(([x,y,z])=>[x*size-.7,y*size+.1,(z-2.5)*size+base/k.tall],()=>k.at([0,0],38,()=>skin(k,rows.filter(h=>h>=7.3 && !coarse.has(h)),32)));
    });
}

export default {
    name:'Park statue',
    placed:6,
    copies:[{cells:{'35F148':[0,0,0],'35F149':[0,0,1]},at:[12.9,12]}],
    look:{stone:230},
    surface:()=>['marble',230],
    soft:true,
    build:statue,
};

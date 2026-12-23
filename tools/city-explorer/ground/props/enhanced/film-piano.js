// A grand piano over five tiles, its lid propped open. One map swaps two of its
// tiles, so each tile holds its own part of the whole rather than the set being
// one object. The far side, the tail leg and the underside are inferred.
import {build, clip} from '../../shapes.js';

const tiles={'50F199':[0,0],'50F198':[0,1],'50F197':[1,1],'50F196':[0,2],'50F195':[1,2]};
const LOW=8, RIM=12.4, SLOPE=.143;

// Outlines from the tail to the keyboard as [y, straight side, bent side]. The bent
// side stays out of the tile beside the tail, which holds no part of the piano.
const sides=[[12.6,9.5,13.5],[13,6.6,16.2],[14,4.4,18.6],[16,2.6,20.8],[19,1.5,22.4],[23,1.2,23.4],[27,1.2,25],[31,1.2,27.4],[35,1.2,30.2],
    [39,1.2,33.2],[42,1.2,36.2],[45,1.2,39.6],[48,1.2,42.8],[51,1.2,45.2],[54,1.2,46.4],[57,1.2,46.8]];
const loop=rows=>[...rows.map(([y,a])=>[a,y]),...[...rows].reverse().map(([y,,b])=>[b,y])];
// Move every point of a closed outline inward by d.
const inset=(points,d)=>points.map((p,i)=>{
    const a=points.at(i-1), b=points[(i+1)%points.length], n=Math.hypot(b[0]-a[0],b[1]-a[1]);
    return [p[0]+(b[1]-a[1])/n*d,p[1]-(b[0]-a[0])/n*d];
});

function piano(k) {
    const outer=loop(sides), n=outer.length, half=n/2, inner=inset(outer,1.1);
    // The ends at the keyboard are square corners.
    inner[half-1]=[2.3,57];
    inner[half]=[45.7,57];
    const strips=(points,z,below,ink)=>{
        for (let i=1;i<half;i++) {
            const q=[points[i-1],points[i],points[n-1-i],points[n-i]].map(([x,y])=>[x,y,z(x)]);
            k.face(q,[q[0][0]+1,q[0][1],q[0][2]+(below ? 5 : -5)],ink);
        }
    };
    // The case: a bent rim round a dark bed with the sounding board and strings.
    // `into` points from an edge toward the inside of the outline.
    const into=(a,b)=>{ const m=Math.hypot(b[0]-a[0],b[1]-a[1]); return [(b[1]-a[1])/m,(a[0]-b[0])/m]; };
    for (let i=0;i<n;i++) {
        const j=(i+1)%n, [a,b,c,d]=[outer[i],outer[j],inner[j],inner[i]], [x,y]=into(a,b);
        const wall=[(a[0]+b[0])/2+x*.4,(a[1]+b[1])/2+y*.4,LOW+2], lining=[(c[0]+d[0])/2-x*.4,(c[1]+d[1])/2-y*.4,LOW+3];
        k.face([[...a,LOW],[...b,LOW],[...b,RIM-.15],[...a,RIM-.15]],wall,'case');
        k.face([[...a,RIM-.15],[...b,RIM-.15],[...c,RIM],[...d,RIM]],wall,'edge');
        if (i!==half-1) k.face([[...d,10],[...c,10],[...c,RIM],[...d,RIM]],lining,'case');
    }
    strips(outer,()=>LOW,true,'under');
    strips(inner,()=>10,false,'board');
    // The iron frame crosses the board, with the strings fanned over it.
    for (let i=0;i<13;i++) {
        const x=5+i*3, end=Math.max(15.5,...sides.filter(([,,b])=>b<x+3).map(([y])=>y+2.5));
        k.face([[x-.12,end,10.9],[x+.12,end,10.9],[x+.12,54,10.9],[x-.12,54,10.9]],[x,40,9],'string');
    }
    for (const [x,y] of [[8,17],[20,24],[30,37]]) k.tube([[x,y,10.7],[x+2,54,10.7]],.55,'frame',3);
    k.box([3,52.6,10],[45.5,54.4,11.5],'frame');

    // The key bed with its cheeks, white keys and black keys.
    k.box([1.2,57,7.4],[46.8,71.4,9],'case',.25);
    k.box([1.2,70,8.9],[46.8,71.5,9.6],'edge',.2);
    for (const [x,X] of [[1.2,3.6],[44.4,46.8]]) k.box([x,57,8.9],[X,70.2,11.6],'case',.4);
    k.box([1.4,56.4,9],[46.6,59.6,RIM],'case',.25);
    k.box([3.6,62,8.9],[44.4,69.6,9.75],'key',.12);
    for (let i=1;i<28;i++) {
        const x=3.6+i*40.8/28;
        k.face([[x-.07,62,9.77],[x+.07,62,9.77],[x+.07,69.5,9.77],[x-.07,69.5,9.77]],[x,65,9],'gap');
        if ([0,3].includes(i%7)) continue;
        const ring=(z,e)=>[[x-.42+e,62],[x+.42-e,62],[x+.42-e,66.6-e*3],[x-.42+e,66.6-e*3]].map(p=>[...p,z]);
        k.loft([ring(9.75,0),ring(10.25,.1)],'gap');
    }
    // The music desk and two sheets.
    k.within(([x,y,z])=>[x,59-(z-12.4)*.45+y,z],()=>{
        k.box([9,-.2,12.2],[37,.15,15.6],'edge',.1);
        k.box([8.4,-.2,12.2],[37.6,1,12.6],'edge');
        for (const x of [11,24]) k.box([x,.2,12.6],[x+10.5,.3,17.2],'paper');
    });

    // The lid climbs from its hinge on the straight side. Its top has a gray panel.
    const lid=inset(outer,-.35).map(([x,y])=>[Math.max(.6,x),Math.min(57,y)]), t=.5;
    const put=([x,y],h)=>[1+(x-1)*.969,y,RIM+.35+(x-1)*SLOPE+h];
    for (let i=0;i<n;i++) {
        const a=lid[i], b=lid[(i+1)%n], [x,y]=into(a,b);
        k.face([put(a,0),put(b,0),put(b,t),put(a,t)],put([(a[0]+b[0])/2+x*.3,(a[1]+b[1])/2+y*.3],t/2),'edge');
    }
    const panel=inset(lid,3);
    for (const [points,h,side,ink] of [[lid,0,1,'under'],[lid,t,-1,'edge'],[panel,t+.05,-1,'panel']]) for (let i=1;i<half;i++) {
        const q=[points[i-1],points[i],points[n-1-i],points[n-i]].map(p=>put(p,h));
        k.face(q,[q[0][0]+1,q[0][1],q[0][2]+side*6],ink);
    }
    for (const y of [22,38,53]) k.tube([[1,y-1.2,RIM+.2],[1,y+1.2,RIM+.2]],.35,'brass',4);
    k.tube([[43,51.5,RIM-.4],put([38.5,51],.05)],.4,'brass',4);

    // Three turned legs on brass wheels, and the pedals.
    for (const [x,y] of [[6,62],[42,62],[11.5,19]]) {
        k.lathe([[2.1,8.1],[2.1,7.5],[1.5,7.2],[1.7,6.6],[1.1,4.2],[1.5,3.8],[1.1,3.5],[0,3.4]].reverse(),'leg',{at:[x,y],sides:5});
        k.tube([[x-.5,y,2.75],[x+.5,y,2.75]],1.15,'brass',5);
    }
    for (const x of [22.4,25.6]) k.tube([[x,59,8],[x,59.6,3.6]],.35,'leg',4);
    k.box([20.8,58.4,3.1],[27.2,60.8,4],'leg',.2);
    for (const x of [22.2,24,25.8]) k.box([x-.45,60.6,3.1],[x+.45,63.2,3.45],'brass');
}

// Draw the part of the whole inside one tile.
let faces;
function part(k,tag) {
    faces ??= build(piano,null,true)[0].faces;
    const [X,Y]=tiles[tag];
    for (const {points,normal,ink} of faces) {
        const p=[[0,X*24,1],[0,X*24+24,-1],[1,Y*24,1],[1,Y*24+24,-1]].reduce((q,[axis,limit,sign])=>q.length ? clip(q,axis,limit,sign) : q,points)
            .map(([x,y,z])=>[x-X*24,y-Y*24,z]);
        if (p.length>2) k.face(p,p[0].map((v,i)=>p.reduce((m,q)=>m+q[i]/p.length,0)-normal[i]/(i===2 ? k.tall : 1)),ink);
    }
}

export default {
    name:'Film grand piano',
    placed:20,
    copies:Object.keys(tiles).map(tag=>({cells:{[tag]:[0,0,0]},shape:tag,at:[0,0,0]})),
    look:{case:135,edge:167,under:168,board:100,string:234,frame:169,key:230,gap:244,paper:230,panel:28,leg:167,brass:233},
    surface:key=>({case:'glaze',edge:'wood',under:'wood',leg:'wood',board:'paint',string:'chrome',frame:'gold',brass:'chrome',paper:'paper',key:'plastic'})[key] ?? 'paint',
    build:part,
};

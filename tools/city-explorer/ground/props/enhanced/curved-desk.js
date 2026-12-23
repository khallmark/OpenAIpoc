// Half-ring desks on two curved pedestals, joined by chrome rails. The long one
// spans three tiles, but its tip is missing in many rooms, so it is its own piece.
import {cap, only, snug, sweep} from './counter-runs.js';

const top=10, under=8.2;

// The open side faces y+. `t` goes from the left end round the back to the right.
function ring({middle:c,wide,inner,power}) {
    const at=(rx,ry,p)=>t=>{
        const a=Math.PI*(1-t), bend=v=>Math.sign(v)*Math.abs(v)**(2/p);
        return [c+rx*bend(Math.cos(a)),12-ry*bend(Math.max(0,Math.sin(a)))];
    };
    const far=at(wide,24,power), near=at(...inner,2.2);
    return (t,f)=>{ const a=near(t), b=far(t); return a.map((v,i)=>v+(b[i]-v)*f); };
}
const range=(from,to,n)=>Array.from({length:n+1},(_,i)=>from+(to-from)*i/n);

function desk(k,shape) {
    const long=shape!=='short', point=ring(long ? {middle:shape==='tip' ? 32 : -4,wide:28,inner:[12,9],power:2.5} :
        {middle:0,wide:24,inner:[8,11],power:3});
    // The tip lies in the tile left of the other two.
    const draw=long ? only(k,shape==='tip' ? 12 : -24,shape==='tip' ? -1 : 1) : k;
    const rings=(ts,profile)=>ts.map(t=>profile.map(([f,z])=>[...point(t,f),z]));
    const solid=(ts,profile,ink)=>{
        const r=rings(ts,profile);
        sweep(draw,r,ink);
        for (const [i,j] of [[0,1],[r.length-1,r.length-2]]) {
            const way=[0,1].map(n=>r[i][0][n]-r[j][0][n]);
            cap(draw,r[i],way,typeof ink==='function' ? 'edge' : ink);
        }
    };
    solid(range(0,1,20),[[.02,under],[.98,under],[1,under+.3],[1,top-.3],[.98,top],[.02,top],[0,top-.3],[0,under+.3]],j=>j===4 ? 'top' : 'edge');
    if (shape==='tip') return;
    // The long desk's left leg stays clear of the tip's tile.
    for (const [a,b,f,F] of [[.03,.25,...(long ? [.04,.46] : [.14,.72])],[.75,.97,.14,.72]])
        solid(range(a,b,4),[[f,0],[F,0],[F,under],[f,under]],'leg');
    for (const z of [6.3,3.3]) sweep(draw,range(.2,.8,10).map(t=>{
        const [a,b]=[point(t,.3),point(t,.6)], n=Math.hypot(b[0]-a[0],b[1]-a[1]), way=[0,1].map(i=>(b[i]-a[i])/n), mid=point(t,.45);
        return Array.from({length:6},(_,i)=>{
            const u=i*Math.PI/3;
            return [mid[0]+way[0]*.55*Math.cos(u),mid[1]+way[1]*.55*Math.cos(u),z+.55*Math.sin(u)/k.tall];
        });
    }),'rail');
    // A sawn end shows where the tip is missing.
    if (long) {
        // The top's outer side is made of 20 flat strips; the cut crosses one of them.
        const n=range(0,1,20).findIndex(t=>point(t,1)[0]>-24), [[x,Y],[X,Z]]=[n-1,n].map(i=>point(i/20,1)), y=Y+(Z-Y)*(-24-x)/(X-x);
        cap(k,[[-24,y,under],[-24,12,under],[-24,12,top-.02],[-24,y,top-.02]],[-1,0],'edge');
    }
}

const senate={top:116,edge:179,leg:64,rail:234}, corp={top:117,edge:118,leg:66,rail:234};
export default {
    name:'Curved desk',
    placed:92,
    copies:[
        {cells:{'01F135':[0,0,0],'01F134':[0,1,0]},yaw:90,shape:'short',look:senate},
        {cells:{'07F73':[0,0,0],'07F72':[0,1,0]},yaw:90,shape:'short',look:corp},
        {cells:{'01F132':[0,0,0],'01F131':[1,0,0]},yaw:0,shape:'long',look:senate},
        {cells:{'07F70':[0,0,0],'07F69':[1,0,0]},yaw:0,shape:'long',look:corp},
        {cells:{'01F133':[0,0,0]},yaw:0,shape:'tip',look:senate},
        {cells:{'07F71':[0,0,0]},yaw:0,shape:'tip',look:corp},
    ],
    look:senate,
    surface:key=>key==='rail' ? 'chrome' : 'wood',
    build:snug((k,shape='short')=>desk(k,shape)),
};

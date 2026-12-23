// Mounds, trunks and lamps that grow out of a skirt of roots, and the horns and
// balls that sit on the same roots. The sprites hide the far side of each; the
// net of veins and the ring of roots go on round it.
import {ball, circle, clamp, corner, finish, growth, inside, limb, mix, net, panel, radius, random, reach, rib, roots, skin, turned} from './alien-parts.js';

const lamp=(k,draw)=>k.moving({kind:'lamp'},draw);
// A wrinkled outline, so no trunk looks turned on a lathe.
const uneven=(a,i)=>1+.05*Math.sin(3*a+i*1.7)+.035*Math.sin(5*a-i*2.3);

const mounds={
    plain:[[1.6,10],[2.2,9.6],[3.2,8.6],[4.8,7.4],[7.2,6],[9.6,4.8],[11.8,3.5],[13.2,2],[13.9,.4]],
    lit:[[1.6,10],[2.2,9.6],[3.2,8.6],[4.8,7.4],[7.2,6],[9.6,4.8],[11.8,3.5],[12.6,2.6]],
};
function mound(k,{balls,seed=2,smooth}) {
    const rows=mounds[balls ? 'lit' : 'plain'];
    growth(k,rows,13,'body',{lobes:uneven});
    if (!smooth) net(k,rows,[4.2,balls ? 12.2 : 12.8],{around:6,levels:4,width:[.45,.45],height:.4,seed,lobes:a=>uneven(a,3)});
    roots(k,rows,{count:smooth ? 16 : 11,top:smooth ? 12.4 : 7,seed,width:smooth ? .62 : .9,fork:false});
    if (balls) {
        ball(k,[12,12,12.9],2.5,'ball',{sides:12,rows:6});
        ball(k,[17.6,12.6,4.6],1.9,'ball',{sides:9,rows:5});
    }
}

// A trunk on roots, closed by a lamp or finial, or cut off at the ceiling.
function trunk(k,{top,seed=5}) {
    const skirt=[[1.6,9.4],[2.2,9],[3.2,8.1],[4.8,6.9],[7,5.8],[9,5.1]];
    if (top==='cut') {
        const rows=[...skirt,[12,4.6],[14.6,4.6],[17,5.2],[19.99,6.4]];
        growth(k,rows,16,(b,j)=>j<0 ? 'cut' : 'body',{lobes:(a,i)=>i>8 ? 1 : uneven(a,i),ends:[false,true]});
        net(k,rows,[5,19.5],{around:7,levels:7,seed});
        roots(k,rows,{count:15,top:8,seed});
        return;
    }
    const neck=[...skirt,[11,4.7],[12.2,4.5]];
    growth(k,neck,16,'body',{lobes:uneven,ends:[false,false]});
    net(k,neck,[4.5,11.4],{around:7,levels:4,seed});
    roots(k,neck,{count:15,top:7.5,seed});
    if (top==='lamp') {
        // A glowing ball gripped by the tips of the roots.
        lamp(k,()=>ball(k,[12,12,15.3],6.1,'lamp',{sides:18,rows:11,h:7.2}));
        growth(k,[[10.8,4.4],[11.8,4.9],[12.8,5.6],[13.2,5]],14,'body',{ends:[false,false]});
        for (let i=0;i<7;i++) {
            const a=(i+.3)*2*Math.PI/7, o=[Math.cos(a),Math.sin(a),0], z=[10.5,11.8,13.4,15.3,16.8].map((v,j)=>[v,[4.7,5,6.05,6.2,5.9][j]]);
            rib(k,z.map(([h,r])=>[12+r*o[0],12+r*o[1],h]),z.map(()=>o),[.6,.6,.5,.35,.05],[.5,.5,.45,.3,.05],'vein');
        }
    } else {
        // A smooth bullet with folded lips under it.
        growth(k,[[11.8,5],[12.6,5.3],[14.4,5.4],[16.2,4.9],[17.8,3.8],[19,2.3],[19.8,.4]],18,'finial');
        for (const [z,r] of [[11.2,5.2],[12.3,5.6]]) growth(k,[[z-.5,r-.9],[z-.2,r],[z+.25,r],[z+.5,r-.9]],16,'vein',{lobes:a=>1+.035*Math.sin(4*a+z),ends:[false,false]});
    }
}

const shafts={
    plain:[[0,6.4],[5,6],[10,5.8],[15,6],[19.99,6.4]],
    waist:[[7.4,5.3],[8.6,5.15],[10.4,5],[13,4.9],[16.5,5.5],[19.99,6.4]],
    funnel:[[0,6.5],[5,5.9],[9.5,5.8],[13,6.6],[16,8.3],[18.4,10.2],[19.99,10.8]],
    pod:[[1.7,2.6],[2.4,4.9],[4,6.2],[6.6,6.6],[9.2,6.1],[11.4,6.2],[14.2,6.6],[16.4,6.3],[18.2,5],[19.3,3],[19.8,.5]],
    hooded:[[1.7,2.6],[2.4,4.9],[4,6.2],[6.6,6.6],[9.2,6.1],[13.4,6]],
};
// A bright tube in a frame, standing on the trunk.
function strip(k,a,r,from,to,half) {
    const c=Math.cos(a), s=Math.sin(a), at=(u,o,z)=>[12+c*(r+o)-s*u,12+s*(r+o)+c*u,z];
    const rows=(w,o,e)=>[[from-e,w*.35],[from+.6-e,w],[to-.6+e,w],[to+e,w*.35]].map(([z,q])=>[at(-q,-.4,z),at(-q*.8,o*.75,z),at(0,o,z),at(q*.8,o*.75,z),at(q,-.4,z)]);
    const cover=(g,ink)=>{
        for (let i=1;i<g.length;i++) for (let j=1;j<5;j++) panel(k,[g[i-1][j-1],g[i-1][j],g[i][j],g[i][j-1]],ink);
        panel(k,[...g[0]].reverse(),ink);
        panel(k,g.at(-1),ink);
    };
    cover(rows(half*1.45,.75,.35),'frame');
    lamp(k,()=>cover(rows(half,1.25,0),'lamp'));
}
function shaft(k,{form,lights,seed=8}) {
    const rows=shafts[form], ends=form==='pod' ? [true,true] : [false,form!=='hooded'];
    growth(k,rows,16,(b,j)=>j<0 && form!=='pod' ? 'cut' : 'body',{ends,lobes:(a,i)=>i===rows.length-1 || i===0 ? 1 : 1+.025*Math.sin(3*a+i*1.9)});
    const low=rows[0][0]+(form==='pod' || form==='hooded' ? 1.4 : .8);
    net(k,rows,[Math.max(2,low),form==='pod' ? 18.8 : form==='hooded' ? 13.2 : 19.7],{around:7,levels:form==='waist' ? 6 : 7,seed});
    if (form==='funnel') {
        // The rim bursts into flat spikes.
        const rnd=random(77), n=26;
        for (let i=0;i<n;i++) {
            const a=i*2*Math.PI/n, b=Math.PI/n, p=(r,t,z)=>[12+r*Math.cos(t),12+r*Math.sin(t),z], far=reach(a,14.6)*mix(.9,1,rnd());
            panel(k,[p(10.7,a-b,19.98),p(far,a,19.6),p(10.7,a+b,19.98)],'cut');
            panel(k,[p(10.6,a-b,19.1),p(10.6,a+b,19.1),p(far,a,19.55)],'body');
            panel(k,[p(10.7,a-b,19.98),p(10.6,a-b,19.1),p(far,a,19.55)],'cut');
            panel(k,[p(10.7,a+b,19.98),p(far,a,19.55),p(10.6,a+b,19.1)],'cut');
        }
    }
    if (lights==='tubes') for (let i=0;i<5;i++) strip(k,Math.PI/4+i*2*Math.PI/5,5.7,5.4,17,1.25);
    if (lights==='foot') {
        // The trunk hangs from the ceiling and ends in a glowing bulb.
        lamp(k,()=>ball(k,[12,12,5.1],5,'lamp',{sides:18,rows:10}));
        for (let i=0;i<9;i++) {
            const a=i*2*Math.PI/9, o=[Math.cos(a),Math.sin(a),0], q=[[8.4,5.2],[6.9,5.1],[5.4,5.1],[4.2,4.75]];
            rib(k,q.map(([z,r])=>[12+r*o[0],12+r*o[1],z]),q.map(()=>o),[1.3,1.1,.7,.05],[.4,.4,.3,.02],'cup');
        }
    }
    if (lights==='bands') for (const z of form==='pod' ? [6.4,14.6] : [6.4]) {
        growth(k,[[z-2.1,6.35],[z-1.7,7.05],[z-1.45,6.6]],18,'frame',{ends:[false,false]});
        growth(k,[[z+1.45,6.6],[z+1.7,7.05],[z+2.1,6.35]],18,'frame',{ends:[false,false]});
        for (let i=0;i<7;i++) {
            const a=Math.PI/4+i*2*Math.PI/7;
            lamp(k,()=>k.within(([x,y,h])=>[12+Math.cos(a)*(6.1+x)-Math.sin(a)*y,12+Math.sin(a)*(6.1+x)+Math.cos(a)*y,z+h],()=>
                skin(k,[[.1,1],[.8,.85],[1.15,.45]].map(([o,q])=>circle(10,t=>[o,2.05*q*Math.cos(t),1.5*q*Math.sin(t)])),'lamp',{ends:[false,true]})));
        }
    }
    if (form==='hooded') {
        // A thick cap with an arm that droops to either side, over one eye of light.
        growth(k,[[12.6,6],[13,7.3],[14.6,7.7],[16.6,6.8],[18.3,4.8],[19.3,2.6],[19.7,.5]],20,'cap',{ends:[false,true]});
        for (const [z,r] of [[17.4,6.05],[18.8,4]]) {
            const ring=Array.from({length:17},(_,i)=>i*Math.PI/8);
            rib(k,ring.map(a=>[12+r*Math.cos(a),12+r*Math.sin(a),z]),ring.map(a=>[Math.cos(a)*.7,Math.sin(a)*.7,.7]),.35,.3,'ring');
        }
        for (const s of [-1,1]) {
            const d=s*Math.SQRT1_2;
            const path=[[4,16,3.6],[7.4,15.8,3.5],[10,14.8,3.2],[11.8,13.2,2.9],[12.7,11.4,2.7]], turn=[.1,.35,.8,1.15,1.35];
            const loop=(w,q,z,r,b)=>circle(12,t=>{
                const [n,m]=[Math.cos(t)*r*w,Math.sin(t)*r*w];
                return [12+d*(q+m*Math.sin(b))+Math.SQRT1_2*n,12-d*(q+m*Math.sin(b))+Math.SQRT1_2*n,z+m*Math.cos(b)/k.tall];
            });
            const rings=path.map(([q,z,r],i)=>loop(1,q,z,r,turn[i]));
            skin(k,s<0 ? rings.map(r=>[...r].reverse()) : rings,(b,j)=>j<0 ? 'frame' : 'cap',{ends:[false,true]});
            for (const i of [1,2,3]) {
                const edge=[...circle(12,t=>t),2*Math.PI], [q,z,r]=path[i], b=turn[i], p=loop(1,q,z,r,b);
                rib(k,edge.map((_,j)=>p[j%12]),edge.map(t=>{ const m=Math.sin(t)*Math.sin(b); return [d*m+Math.SQRT1_2*Math.cos(t),-d*m+Math.SQRT1_2*Math.cos(t),Math.sin(t)*Math.cos(b)]; }),.35,.3,'ring');
            }
        }
        strip(k,Math.PI/4,6.3,10.6,13.8,1.9);
    }
}

// Stumps with bark and purple root ends. `cut` ones are sawn off level with the
// ceiling; a horn lies across the others.
const stumpRows=[[1.6,8.6],[2.3,7.7],[3.4,6.5],[5.4,5.4],[8,4.8],[11,4.5]];
export function stump(k,high,seed=4,at=[12,12]) {
    const rows=[...stumpRows.filter(r=>r[0]<high),[high,4.7]];
    growth(k,rows,14,(b,j)=>j<0 ? 'cut' : 'body',{lobes:uneven,ends:[false,true],at});
    net(k,rows,[4,high-.3],{around:6,levels:Math.round(high/2.6),seed,at});
    roots(k,rows,{count:13,top:7,seed,tip:'tip',at,fork:false});
}
function column(k,{form}) {
    if (form==='stump') return stump(k,19.99);
    const rows=[[0,5],[5,4.8],[10,4.6],[15,4.7],[19.99,5]];
    growth(k,rows,14,(b,j)=>j<0 ? 'cut' : 'body',{lobes:(a,i)=>i===0 || i===4 ? 1 : uneven(a,i),ends:[false,true]});
    net(k,rows,[1.4,19.7],{around:6,levels:7,seed:12});
}
// An open horn. It runs down the y axis and shows its pink throat at that end.
function horn(k) {
    stump(k,10.6,9);
    const path=[[-11.7,14.6,2.8],[-10.8,14.8,5],[-8,14.9,6.3],[-5,14.4,6.2],[-2.4,13.8,5.4],[0,13.3,5.3],[3,12.9,5.7],[6,13.1,6.4],[9,13.8,7.3],[12,14.2,8]];
    const loop=([y,z,r])=>circle(12,a=>[12+r*Math.cos(a),12+y,z+r*Math.sin(a)/k.tall]).reverse();
    skin(k,path.map(loop),'horn',{ends:[true,false]});
    // Its open end meets the first ring of an alien tube in the next tile: twelve
    // points on the tile's edge, 14.2 up, 8 across outside and 7.1 inside.
    skin(k,[[12,14.2,8],[12,14.2,7.1]].map(loop),'horn',{ends:[false,false]});
    skin(k,[[12,14.2,7.1],[7.5,13.3,5.8],[4,12.8,3.8],[2,13,1.4]].map(loop),(b,j)=>j<0 || b===2 ? 'deep' : 'throat',{ends:[false,true]});
    for (const [y,z,r] of [[-6.6,14.7,6.35],[-3.6,14.1,5.85],[-1.2,13.5,5.4]]) {
        const ring=Array.from({length:15},(_,i)=>i*2*Math.PI/14);
        rib(k,ring.map(a=>[12+r*Math.cos(a),12+y+.5*Math.sin(3*a),z+r*Math.sin(a)/k.tall]),ring.map(a=>[Math.cos(a),0,Math.sin(a)]),.35,.3,'vein');
    }
}

// Shiny balls heaped on roots: [x, y, height, radius].
const heaps={
    pile:[[11.6,11.6,16,5.2],[7,16.2,10,5.4],[18.4,14.2,7.4,5.3],[14.2,19.2,4.9,4.4],[15.8,8.2,10.8,4.8],[7.6,20.4,4.8,3],[3,20.8,4.6,1.9],[7.6,8.8,8.6,4.8],[19.6,20,4.4,2.4]],
    stems:[[9.6,14,17,4.7],[14.8,9.2,15.6,4],[20,13.6,7.6,5],[7.4,18.2,7.6,3],[14.8,19.2,4.7,2.6],[12.6,8.4,10.6,1.6]],
};
function heap(k,{form,lit}) {
    const rows=[[1.6,9.2],[2.6,8.2],[4.4,6.2],[6.6,4.2],[8.6,2.4],[10,.8]];
    growth(k,rows,11,'body',{lobes:uneven});
    roots(k,rows,{count:10,top:6,seed:21,fork:false});
    for (const [x,y,z,r] of heaps[form]) {
        const draw=()=>ball(k,[clamp(x,r,24-r),clamp(y,r,24-r),Math.min(z,19.9-r/k.tall)],r,'ball',{sides:r>3 ? 10 : 7,rows:r>3 ? 6 : 4});
        if (lit) lamp(k,draw); else draw();
        if (form==='stems' && z>8.5) limb(k,[[12,12,3,1.9],[mix(12,x,.35),mix(12,y,.35),z*.5,1.2],[x,y,z-r*.7/k.tall,1.5]],8,'root');
        else if (lit) growth(k,[[z-r*1.05/k.tall,r*.3],[z-r*.75/k.tall,r*.75],[z-r*.4/k.tall,r*1.04],[z-r*.3/k.tall,r*.93]],10,'cup',{at:[x,y],ends:[true,false]});
    }
}

const builds={mound,trunk,shaft,column,horn,heap};
const green={body:145,vein:117,root:117,cut:187,lamp:158,frame:246,cup:151}, brown={...green,body:75,vein:179,root:179};
const surface=finish({ball:'glaze',lamp:'glaze',finial:'glaze',horn:'plastic',throat:'plastic',deep:'matte',cut:'leather',cup:'leaf',frame:'plastic',ring:'plastic'});
const kind=(name,placed,build,copies)=>({name,placed,surface,soft:true,build:(k,shape)=>inside(k,k=>builds[build](k,shape)),
    copies:copies.map(([tag,shape,look,yaw])=>({cells:{[tag]:corner},shape,look,...turned(yaw ?? 0)}))});
const bark={body:145,vein:115,root:117,tip:51,cut:190};
export default [
    kind('Alien root mound',63,'mound',[
        ['40F61',{balls:true},{body:141,vein:117,root:117,ball:158}],['41F61',{},green],['42F61',{},green],
        ['43F61',{smooth:true,seed:6},{body:219,root:219}],['46F61',{smooth:true,seed:6},{body:246,root:170}]]),
    kind('Alien rooted trunk',82,'trunk',[
        ['41F140',{top:'lamp'},green],['42F62',{top:'finial'},{...green,finial:246}],['43F62',{top:'finial'},{body:219,vein:219,root:219,finial:246}],
        ['46F62',{top:'finial'},{body:246,vein:170,root:170,finial:246}],['42F139',{top:'cut'},green],['47F70',{top:'cut'},brown]]),
    kind('Alien column',167,'shaft',[
        ['41F142',{form:'plain'},green],['41F143',{form:'plain',lights:'tubes'},green],['41F145',{form:'funnel'},green],['41F146',{form:'waist',lights:'foot'},green],
        ['47F74',{form:'plain'},brown],['47F72',{form:'plain',lights:'tubes'},brown],['47F75',{form:'funnel'},brown],['47F71',{form:'pod',lights:'bands'},brown],
        ['47F73',{form:'hooded',lights:'bands'},{...brown,cap:145,ring:219}]]),
    kind('Alien stump',12,'column',[['39F212',{form:'stump'},bark],['39F214',{form:'shaft'},bark]]),
    kind('Alien horn',16,'horn',[['39F210',{},{...bark,horn:169,throat:190,deep:51}],['39F215',{},{...bark,horn:169,throat:51,deep:63},270]]),
    kind('Alien ball heap',77,'heap',[['40F62',{form:'pile'},{body:117,root:141,ball:158}],
        ['47F61',{form:'pile',lit:true},{body:145,root:145,ball:158,cup:246}],['47F80',{form:'stems',lit:true},{body:145,root:145,ball:158,cup:246}]]),
];

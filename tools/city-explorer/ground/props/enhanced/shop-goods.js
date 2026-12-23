// The small goods on the shop tables. Each stands on z=0 at the origin and faces
// +y; heights are shape units. The tables stand in rows, so each good
// spends its few faces on its outline. A turned piece has three times `sides`.
import {circle} from './parts.js';
import {rows, skin} from './marble-bust.js';

const slab=(k,w,d,z,Z,ink)=>k.prism([[-w,-d],[w,-d],[w,d],[-w,d]],'z',z,Z,ink);
const turn=(k,profile,ink,sides=3,more)=>k.lathe(profile,ink,{sides,...more});
export const blob=(k,at,size,ink,sides=8,rows=5)=>k.loft(Array.from({length:rows+1},(_,i)=>{
    const t=(i/rows-.5)*Math.PI;
    return circle(sides,a=>[at[0]+size[0]*Math.cos(t)*Math.cos(a),at[1]+size[1]*Math.cos(t)*Math.sin(a),at[2]+size[2]*Math.sin(t)]);
}),ink,{caps:false});

// A box with its lid shut.
const giftBox=(k,{w=3.1,d=3.1,h=3.6,body=216,lid=161})=>{
    slab(k,w-.15,d-.15,0,h-.9,body);
    slab(k,w,d,h-1.1,h,lid);
};
// An open casket: a hollow tray and a lid leaning back on its hinge.
const casket=(k,{w=3.6,d=2.6,h=1.9,wood=176,lining=163,gems=true})=>{
    const ring=(e,z)=>[[e-w,e-d,z],[w-e,e-d,z],[w-e,d-e,z],[e-w,d-e,z]];
    k.loft([ring(0,0),ring(0,h)],wood,{caps:false});
    const outer=ring(0,h), inner=[ring(.45,h),ring(.6,.7)];
    for (let i=0;i<4;i++) {
        const n=(i+1)%4;
        k.face([outer[i],outer[n],inner[0][n],inner[0][i]],[0,0,-60],wood);
        k.face([inner[0][i],inner[0][n],inner[1][n],inner[1][i]],[[0,-9,1],[9,0,1],[0,9,1],[-9,0,1]][i],lining);
    }
    k.face(inner[1],[0,0,-1],lining);
    if (gems) blob(k,[-.3,-.1,.8],[w*.66,d*.6,1],169,7,3);
    k.within(([x,y,z])=>[x,y-d+.35-z*.42,h+z],()=>{
        const y=(z,o)=>[[-w,o,z],[w,o,z]];
        const plate=(o,e,ink,from)=>k.face([[e-w,o,e/1.6],[w-e,o,e/1.6],[w-e,o,3.6-e/1.6],[e-w,o,3.6-e/1.6]],[0,from,1.8],ink);
        k.loft([y(0,-.45).concat(y(0,0).reverse()),y(3.6,-.45).concat(y(3.6,0).reverse())],wood);
        plate(.05,.5,lining,-1);
    });
};
// A round-topped chest with brass bands.
const chest=k=>{
    const top=[[-2.9,0],[-2.9,3.4],[-2.5,4.6],[-1.4,5.5],[0,5.8],[1.4,5.5],[2.5,4.6],[2.9,3.4],[2.9,0]], grow=e=>top.map(([y,z])=>[y*(1+e/3),z*(1+e/6)]);
    k.prism(top,'x',-4,4,163);
    for (const x of [-4.1,-1.6,.8,3.3]) k.prism(grow(.12),'x',x,x+.8,249);
    slab(k,4.12,3.02,3.1,3.6,249);
    slab(k,4.12,3.02,0,.5,249);
    k.box([-.6,3,2.5],[.6,3.3,3.9],169);
};
const vase=(k,{ink=105,band=230,r=1.6,h=4,flare=.8})=>turn(k,
    [[r*.6,0],[r,h*.32],[r*.9,h*.55],[r*.47,h*.8],[r*flare,h],[0,h*.85]],i=>i===1 || i===3 ? band : ink);
const urn=(k,{ink=126,lip=124,r=2.6,h=8})=>turn(k,
    [[r*.62,0],[r*.55,h*.08],[r,h*.4],[r*.86,h*.58],[r*.48,h*.76],[r*.88,h],[0,h*.85]],i=>i>3 ? lip : ink,h>8 ? 4 : 3);
const bottle=(k,{ink=230,cap=169,r=.75,h=3.4})=>turn(k,[[r,0],[r,h*.55],[r*.4,h*.75],[r*.6,h*.8],[r*.6,h*.97],[0,h]],i=>i>1 ? cap : ink,2);
// A porcelain figure: a skirt, a bust, arms and a head.
const figure=(k,{dress=99,body=230,h=4.4,arm=1})=>{
    const s=h/4.4;
    turn(k,[[1.05*s,0],[.95*s,.5*s],[.42*s,2.3*s],[.62*s,2.9*s],[.2*s,3.4*s]],i=>i<2 ? dress : body,2);
    blob(k,[0,0,3.85*s],[.56*s,.56*s,.44*s],body,6,3);
    for (const t of [-1,1]) k.tube([[t*.5*s,0,3*s],[t*1.25*s,.25*s,(t===arm ? 3.3 : 2.4)*s],[t*(t===arm ? 1.5 : .7)*s,.6*s,(t===arm ? 4.1 : 2)*s]],.14,body,3);
};
const candle=(k,{h=8,r=.9,wax=216,holder=241,ribs=false})=>{
    turn(k,[[r*1.6,0],[r,.6],[r,h*.62],[r*1.3,h*.67],[0,h*.7]],holder,2);
    if (ribs) for (let i=0;i<5;i++) { const a=i*Math.PI/2.5; k.box([r*Math.cos(a)-.2,r*Math.sin(a)-.2,.6],[r*Math.cos(a)+.2,r*Math.sin(a)+.2,h*.62],234); }
    turn(k,[[r*.9,h*.69],[r*.9,h*.9],[0,h]],wax,2);
};
// A thrush on a twist of branch.
const bird=(k,{back=165,front=230})=>{
    turn(k,[[1,0],[.9,.35],[.25,.6],[.25,1.2]],118,2);
    k.loft([[1,.3,0],[1.6,.9,.1],[2.6,1,.15],[3.5,.5,.45]].map(([z,r,y])=>circle(6,a=>[r*Math.cos(a),y+r*Math.sin(a),z])),(b,j)=>j>=0 && j<3 ? front : back);
    blob(k,[0,.6,3.7],[.65,.7,.48],back,6,3);
    k.loft([[1.2,.18],[1.75,.02]].map(([y,r])=>circle(4,a=>[r*Math.cos(a),y,3.65+r*Math.sin(a)/k.tall])),249);
    k.sheet([[-.4,-.4,1.7],[.4,-.4,1.7],[.3,-1.6,.7],[-.3,-1.6,.7]],back);
};
// A four-legged ornament.
const beast=(k,{ink=249,mane=ink})=>{
    k.loft([[-1.9,.4],[-1.4,.78],[1.1,.8],[1.7,.45]].map(([x,r])=>circle(6,a=>[x,r*Math.cos(a),2+r*Math.sin(a)/k.tall*1.1])),ink);
    for (const x of [-1.4,1.2]) for (const y of [-.4,.4]) k.box([x-.22,y-.22,0],[x+.22,y+.22,1.8],ink);
    k.tube([[1.4,0,2.2],[2.1,0,3.1],[2.2,0,3.5]],[.5,.42,.4],mane,3);
    blob(k,[2.6,0,3.5],[.85,.45,.4],ink,6,3);
    k.tube([[-1.8,0,2.2],[-2.3,0,1.8],[-2.4,0,1]],.14,mane,3);
};
// A carved post with a face, a brow and wings.
const totem=(k,{ink=161,dark=66})=>{
    turn(k,[[1,0],[1,.55],[.75,.6],[.75,2],[.98,2.1],[.98,3.2],[.7,3.4],[.9,4.3],[0,5]],i=>i%4<2 ? ink : dark,2);
    k.box([-1.7,-.15,3.3],[1.7,.15,3.9],ink);
    k.box([-.35,.7,2.3],[.35,1.15,2.8],ink);
};
// A covered canister with a ribbed waist.
const canister=(k,{r=1.9,h=7,body=120,metal=234})=>{
    turn(k,[[r,0],[r,h*.24],[r*.88,h*.26],[r*.88,h*.66],[r,h*.68],[r,h*.8],[r*.7,h*.95],[0,h]],i=>i===2 ? body : metal);
    for (let i=0;i<9;i++) k.at([0,0],i*40+20,()=>k.face([[r*.85,-.2,h*.26],[r*.85,.2,h*.26],[r*.85,.2,h*.66],[r*.85,-.2,h*.66]],[0,0,h/2],metal));
};
// Cream china with a painted rose on its side.
const china=(k,{part='jug',s=1})=>{
    const rose=(r,z)=>{ for (const yaw of [0,180]) k.at([0,0],yaw,()=>k.face(circle(6,a=>[.5*s*Math.cos(a),r+.05,z+.36*s*Math.sin(a)]),[0,0,z],216)); };
    const profile={jug:[[.9,0],[.8,.3],[1.55,1.3],[1.5,2.4],[.85,4.2],[1.1,5.1],[0,4.4]],
        pot:[[1,0],[.9,.25],[1.75,1.2],[1.65,2],[1.2,2.7],[.6,3.3],[.3,3.4],[0,3.9]],
        cup:[[1,0],[1.7,.25],[.6,.35],[1.1,1.2],[1.2,2],[0,1.4]],
        tulip:[[.8,0],[.35,.4],[.35,1.6],[1,2.8],[.6,4.4],[0,3.4]]}[part];
    turn(k,profile.map(([r,z])=>[r*s,z*s]),i=>part==='jug' && i===5 || part==='pot' && i===4 || part==='cup' && i===1 ? 169 : 120);
    if (part==='jug' || part==='pot') {
        rose(part==='jug' ? 1.55*s : 1.7*s,(part==='jug' ? 2 : 1.6)*s);
        const h=part==='jug' ? 4.3 : 2.5;
        k.tube([[-1*s,0,h*s],[-2.1*s,0,h*.9*s],[-2.1*s,0,h*.45*s],[-1.4*s,0,h*.3*s]],.15,120,3);
        k.tube([[1.2*s,0,h*.55*s],[1.9*s,0,h*.8*s],[2.2*s,0,(h+.3)*s]],[.4*s,.26*s,.18*s],120,3);
    } else if (part==='cup') { rose(1.05*s,1.4*s); k.tube([[-1.1*s,0,1.7*s],[-1.7*s,0,1.5*s],[-1*s,0,.9*s]],.14,120,3); }
};
// A potted conifer: ragged tiers on a trunk.
const conifer=(k,{h=8,r=2,leaf=154,pot=173,p=1.5})=>{
    turn(k,[[p*.75,0],[p,1.7],[p*1.1,1.75],[p*1.1,2.2],[0,2.1]],i=>i>2 ? 66 : pot,2);
    k.tube([[0,0,1.8],[0,0,h*.6]],.15,118,3);
    for (let i=0;i<4;i++) {
        const z=2.6+(h-3)*i/4, w=r*(1-i*.2), n=6;
        const edge=circle(n*2,(a,j)=>[w*(j%2 ? .55 : 1)*Math.cos(a+i),w*(j%2 ? .55 : 1)*Math.sin(a+i),z+(j%2 ? .25 : -.35)]), tip=[0,0,z+(h-3)*.38];
        edge.forEach((e,j)=>{ const q=edge[(j+1)%(n*2)]; k.face([e,q,tip],[0,0,z-1],(i+j>>1)%3 ? leaf : 84); k.face([e,q,[0,0,z+.2]],[0,0,z+2],84); });
    }
};
// A low bush of arching leaves in a dish.
const bush=(k,{r=2.6,h=3.4,leaf=152,shade=13,pot=126})=>{
    turn(k,[[r*.4,0],[r*.55,.9],[0,.8]],pot,2);
    for (let i=0;i<12;i++) {
        const a=i*2.4, t=i/11, l=r*(1-.55*t), z=.9+(h-1)*(.35+.65*t), c=Math.cos(a), s=Math.sin(a), w=.65+.2*(i%3);
        const p=(d,o,q)=>[c*d-s*o,s*d+c*o,q];
        k.sheet([p(.1,0,.8),p(l*.55,w,z*.92),p(l*.6,0,z),p(l*.55,-w,z*.92)],i%3 ? leaf : shade);
        k.sheet([p(l*.55,w,z*.92),p(l,0,z*.72),p(l*.55,-w,z*.92),p(l*.6,0,z)],i%2 ? leaf : shade);
    }
};
// Two leaning rods of colored glass on a wooden foot.
const rods=(k,{h=6})=>{
    turn(k,[[1.4,0],[1.3,.5],[0,.7]],116,2);
    k.tube([[-.4,.3,.5],[-.7,.2,h*.8],[-.5,0,h]],[.42,.4,.3],200,3);
    k.tube([[.5,-.2,.5],[.8,-.2,h*.7],[.5,-.1,h*.95]],[.4,.36,.28],219,3);
};
// A trumpeter in terracotta.
const trumpeter=k=>{
    turn(k,[[1.3,0],[1.3,.5],[.65,.7],[.55,2.4],[.95,3.4],[.9,4.3],[.3,4.7]],172);
    blob(k,[0,0,5.4],[.75,.8,.7],172,8,4);
    blob(k,[0,0,6],[1,1,.28],173,8,3);
    k.tube([[0,.6,5.2],[0,2.4,4.6],[0,4.2,4],[0,4.8,3.8]],[.14,.18,.3,.75],234,3);
    for (const s of [-1,1]) k.tube([[s*.85,0,4.2],[s*1.1,1,3.9],[s*.15,2.1,4.6]],.28,172,3);
};
// A dome on a fluted drum, and a column with a gilt flower.
const drum=k=>{
    k.loft([[0,1.9],[.5,1.8],[3.6,2],[3.7,2.6],[4.2,2.6]].map(([z,r],i)=>circle(14,(a,j)=>{ const q=r-(i>0 && i<3 && j%2 ? .22 : 0); return [q*Math.cos(a),q*Math.sin(a),z]; })),i=>i===1 ? 236 : 238);
    turn(k,[[2.5,4.2],[2.2,5],[1.3,5.7],[0,6]],238);
};
const column=k=>{
    turn(k,[[0,0],[1.7,0],[1.7,.7],[1.2,.9],[1.05,1.1],[1.05,5],[1.4,5.3],[1.4,5.7],[0,5.7]],i=>i<3 ? 170 : 220);
    for (let i=0;i<6;i++) { const a=i*Math.PI/3, c=Math.cos(a), s=Math.sin(a); k.sheet([[.2*c,.2*s,5.6],[1.4*c-.5*s,1.4*s+.5*c,6.7],[2*c,2*s,6.9],[1.4*c+.5*s,1.4*s-.5*c,6.7]],249); }
};
// A horned skull in polished silver.
const skull=k=>{
    turn(k,[[0,0],[1.5,0],[1.3,.4],[.5,.6],[.5,1.2]],243,2);
    blob(k,[0,0,3],[1.4,1.6,1.4],232,8,4);
    blob(k,[0,1.3,2],[.85,1,.8],232,6,3);
    for (const s of [-1,1]) { blob(k,[s*.6,1.35,3],[.4,.35,.35],244,6,3); k.tube([[s*1.1,0,3.7],[s*2.1,-.1,4],[s*2.5,.2,4.9]],[.35,.25,.06],234,3); }
};
// The marble bust in small, with the rings it can do without left out.
const bust=k=>{
    turn(k,[[0,0],[9.4,0],[9.4,.6],[8.4,1.1],[6.6,1.7],[5.8,2],[6.1,2.4],[0,2.5]],i=>i<3 ? 174 : 176);
    skin(k,rows.filter((h,i)=>i%2===0 || h>22.5),22);
};
// A record player: a plinth, a lit deck and an arm. Its clear lid is left off.
export const player=k=>{
    slab(k,6.6,6.4,0,3.4,241);
    slab(k,6.75,6.55,3.4,5.1,14);
    for (const s of [-1,1]) for (const [a,b,c,d] of [[-6.75,s>0 ? 5.95 : -6.55,6.75,s>0 ? 6.55 : -5.95],[s>0 ? 6.15 : -6.75,-5.95,s>0 ? 6.75 : -6.15,5.95]])
        k.prism([[a,b],[c,b],[c,d],[a,d]],'z',5.1,5.9,98);
    turn(k,[[5.1,5.1],[5.1,5.35],[4.9,5.5],[0,5.5]],226,5);
    turn(k,[[4.6,5.5],[4.5,5.66],[1.6,5.66],[1.5,5.72],[0,5.72]],i=>i<2 ? 243 : 224,5);
    turn(k,[[.8,5.1],[.8,6],[0,6.05]],234,2,{at:[5,-4.8]});
    k.tube([[5,-4.8,5.9],[4.9,1.4,6],[3.2,3.2,5.85]],.2,232,3);
    for (const x of [-5,-3.6]) turn(k,[[.45,3.95],[.45,4.6],[0,4.6]],234,2,{at:[x,6.1]});
};

// Each entry is [how to draw it, its settings].
export const goods={giftBox,casket,chest,vase,urn,bottle,figure,candle,bird,beast,totem,canister,china,conifer,bush,rods,trumpeter,drum,column,skull,bust,player};

const by=(inks,material)=>inks.map(ink=>[ink,material]);
const finish=new Map([...by([169,249],'gold'),...by([232,234,236,238],'steel'),...by([176,116,118,161,170,173,174],'wood'),...by([163,164],'fabric'),
    ...by([154,152,13,84,155,151],'leaf'),...by([66,241,243,244],'plastic'),...by([172,126,124,125],'stone'),...by([230],'glaze')]);
export const goodsSurface=ink=>finish.get(ink) ?? 'glaze';

// Jet engines on the Launch Facility's assembly lines: a silver intake drum, a
// core wrapped in pipes, a riveted casing and a nozzle. The lines hold loose and
// repeated sections as well as whole engines, so each tile is closed on its own.
// The engine lies along x and is two tiles wide and two floors high.
import {block, piece, pieces} from './vat-parts.js';

const Y=28, Z=16.5, T=1.633;
// The cuts at y=24 and z=20 fall in the middle of a facet.
const angles=[2,32,62,88,115.6,148,178,208,244.4,272,302,332].map(a=>a*Math.PI/180);
const ring=(x,r)=>angles.map(a=>[x,Y+r*Math.cos(a),Z+r*Math.sin(a)/T]);
const at=(x,r,a)=>[x,Y+r*Math.cos(a),Z+r*Math.sin(a)/T];

const skin=[
    [.2,17.4],[.2,18.8,'drum'],[1.4,19.5,'drum'],[22.4,19.5,'drum'],[23.8,18.6,'dark'],
    [26,18.6,'steel'],[27,17.7,'core'],[46.8,17.7,'core'],[46.8,18.3,'brown'],[49,18.3,'brown'],[49,17.4,'core'],[69,17.2,'core'],
    [77,16.6,'dark'],[77,19.6,'steel'],[81,19.6,'steel'],[81,17.7,'dark'],[83,18.6,'casing'],[110,16.6,'casing'],
    [110,17.3,'dark'],[113.5,17.1,'dark'],[113.5,16,'casing'],[130,13.3,'casing'],[130,13.6,'silver'],[138,12.3,'silver'],[142.6,11.8,'dark'],[142.6,10.8,'dark'],[127,8.6,'dark'],
];
const radius=x=>{
    const i=Math.max(1,skin.findIndex(p=>p[0]>=x)), [[a,r],[b,s]]=[skin[i-1],skin[i]];
    return b===a ? s : r+(s-r)*(x-a)/(b-a);
};

function engine(k) {
    for (let i=1;i<skin.length;i++) {
        const [[x,r],[u,s,ink]]=[skin[i-1],skin[i]], a=ring(x,r), b=ring(u,s), size=Math.hypot(u-x,s-r);
        angles.forEach((_,j)=>{
            const n=(j+1)%angles.length, quad=[a[j],a[n],b[n],b[j]], mid=[0,1,2].map(m=>quad.reduce((sum,p)=>sum+p[m],0)/4);
            const way=Math.atan2((mid[2]-Z)*T,mid[1]-Y), out=(u-x)/size, along=(r-s)/size;
            k.face(quad,[mid[0]-along,mid[1]-out*Math.cos(way),mid[2]-out*Math.sin(way)/T],ink);
        });
    }
    // The hollow intake and the plug inside the nozzle.
    const [mouth,throat]=[ring(.2,17.4),ring(3.4,16.4)];
    mouth.forEach((p,i)=>{
        const n=(i+1)%mouth.length, m=(angles[i]+angles[n]+(n ? 0 : 2*Math.PI))/2;
        k.face([p,mouth[n],throat[n],throat[i]],at(1.8,30,m),'dark');
    });
    k.face(ring(3.4,16.5),[9,Y,Z],'dark');
    k.face(ring(127,8.7),[120,Y,Z],'dark');
    k.loft([[127,5],[132,3.6],[136,.4]].map(([x,r])=>angles.filter((_,i)=>i%2).map(a=>at(x,r,a))),'steel',{caps:false});
    // Bars and covers on the core: [angle, from, to, width, height, ink].
    for (const [deg,x,u,w,h,ink] of [[38,28,45,1.1,1.1,'steel'],[60,30,46,1.1,1.5,'dark'],[128,28,46,1.2,1.3,'steel'],[8,28,44,1.6,1,'brown'],[-28,29,46,1.4,1.2,'steel'],
        [70,51,63,6.4,1.7,'dark'],[36,50,68,1.2,1.4,'brown'],[12,50,68,2.6,1.2,'steel'],[142,50,67,3.4,1.5,'dark'],
        [50,69,77,1.5,1.8,'steel'],[130,69,77,1.5,1.8,'steel'],[8,69,77,1.5,1.8,'steel']]) {
        const a=deg*Math.PI/180, c=Math.cos(a), s=Math.sin(a), r=17;
        const p=(x,e,o)=>[x,Y+(r+o)*c-e*s,Z+((r+o)*s+e*c)/T], top=.6+h;
        const lid=[p(x,-w,top),p(u,-w,top),p(u,w,top),p(x,w,top)], foot=[p(x,-w,0),p(u,-w,0),p(u,w,0),p(x,w,0)], mid=p((x+u)/2,0,.3);
        k.face(lid,mid,ink);
        for (let i=0;i<4;i++) k.face([lid[i],lid[(i+1)%4],foot[(i+1)%4],foot[i]],mid,ink);
    }
    // Dark holes round the end of the nozzle.
    angles.forEach((a,i)=>{
        const b=(angles[(i+1)%12]+(i===11 ? 2*Math.PI : 0)), m=(a+b)/2;
        k.face([at(132,13.3,m-.13),at(132,13.3,m+.13),at(136,12.7,m+.13),at(136,12.7,m-.13)],at(134,5,m),'dark');
    });
    // The gearbox slung underneath, with two dials.
    block(k,[28,21,2.2],[90,45.5,9.4],'box');
    for (const x of [36,45.4]) for (const [r,out,ink] of [[4,.1,'steel'],[3.3,.2,'dark']])
        k.face(Array.from({length:8},(_,i)=>[x+r*.9*Math.cos((i+.5)*Math.PI/4),45.5+out,5.8+r/T*Math.sin((i+.5)*Math.PI/4)]),[x,40,5.8],ink);
    // Every tile is closed where it is cut, for sections that lie on their own.
    for (let n=1;n<6;n++) for (const way of [-1,1]) {
        const x=24*n+way*.02;
        k.face(ring(x,radius(x)),[x+way*5,Y,Z],'cut');
        if (x>28 && x<90) k.face([[x,21,2.2],[x,45.5,2.2],[x,45.5,9.4],[x,21,9.4]],[x+way*5,Y,5],'box');
    }
    const parts=[3.5,24,48,72,96,120,126.9];
    for (let i=1;i<parts.length;i++) for (const way of [-1,1]) {
        const ends=[parts[i-1]+.05,parts[i]-.05], half=d=>ends.map(x=>[x,Math.sqrt(Math.max(0,radius(x)**2-d*d))]);
        const [[x,a],[u,b]]=half(4), [[,c],[,d]]=half((20-Z)*T), y=24+way*.02, z=20+way*.02;
        k.face([[x,y,Z-a/T],[u,y,Z-b/T],[u,y,Z+b/T],[x,y,Z+a/T]],[x,y+way*5,Z],'cut');
        k.face([[x,Y-c,z],[u,Y-d,z],[u,Y+d,z],[x,Y+c,z]],[x,Y,z+way*5],'cut');
    }
}

// Four tags to a section, from the nozzle back: near and far, lower then upper.
const tags={};
for (let i=0;i<6;i++) for (const [n,tile] of [[155,[5-i,1,0]],[156,[5-i,0,0]]]) tags[`26F${n+2*i}`]={tile};
for (let i=0;i<6;i++) for (const [n,tile] of [[167,[5-i,1,1]],[168,[5-i,0,1]]]) tags[`26F${n+2*i}`]={tile};

export default {
    name:'Jet engine',
    placed:4213,
    copies:pieces(tags),
    look:{drum:222,silver:230,steel:235,core:39,brown:180,dark:243,casing:25,box:242,cut:52},
    surface:key=>({drum:'steel',silver:'steel',steel:'steel',casing:'steel',core:'steel'})[key] ?? 'matte',
    build:(k,{tile})=>piece(k,'engine',engine,tile),
};

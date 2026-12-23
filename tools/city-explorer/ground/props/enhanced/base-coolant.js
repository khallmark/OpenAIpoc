// The cooling plant of an X-COM base: a wound tank, floor pipes, a sunken fan
// and a pump. The maps use some of their tiles alone.
import {circle} from './parts.js';
import {arc,drawn,mirror,middle,piece,pieces,rod,slab,turned,upright} from './base-parts.js';

const Q=Math.PI/2;

// Two floors tall and two tiles square. Windings and tire-like rings take turns
// round it, and a bent pipe covers each seam.
function tank(k) {
    const at=[24,24], wound=[[18.8,0],[18.8,1.5],[17.4,1.9]], ringed=[[17,0]];
    for (let i=0;i<9;i++) wound.push([18.4,3.1+i*2.4],[17.4,4.3+i*2.4]);
    for (let i=0;i<7;i++) ringed.push([18.6,.7+i*3.45],[18.6,2.6+i*3.45],[17,3.3+i*3.45]);
    wound.push([18,24.6]);
    ringed.push([18,24.6]);
    for (let i=0;i<4;i++) {
        const from=Q/2+i*Q;
        arc(k,i%2 ? ringed : wound,[from,from+Q],6,band=>i%2 ? 'ring' : band<2 ? 'rim' : i ? 'back' : 'coil',at);
    }
    upright(k,at,[[18,24.6],[17.4,27],[14.6,29.4],[10,30.8],[7.4,31]],'dome',24);
    upright(k,at,[[7.4,29.8],[7.4,33.4],[6.2,34.4],[0,34.4]],'hub',12);
    arc(k,[[18.2,17.4],[19.1,17.6],[19.1,20.9],[18.2,21.1]],[-Q*.16,Q*.24],3,'label',at);
    for (let i=0;i<4;i++) k.within(([x,y,z])=>{
        const a=Q/2+i*Q;
        return [24+x*Math.cos(a)-y*Math.sin(a),24+x*Math.sin(a)+y*Math.cos(a),z];
    },()=>{
        const path=[[5,31.4,2.2],[20.6,31.4,2.2],[23.6,30.7,2.2],[25.4,28.9,2.2],[26,26.6,2.2],[26,24,2.2],[26,23.6,2.8]];
        for (const z of [22,19.6]) path.push([26,z+.3,2.8],[26,z,2.35],[26,z-.5,2.35],[26,z-.8,2.8]);
        path.push([26,17,2.8],[26,16.6,2.2],[25,14.4,2.2],[22.6,13.1,2.2],[17.6,12.9,2.2]);
        k.tube(path.map(([x,z])=>[x,0,z]),path.map(p=>p[2]),'pipe',4);
        // The pipe's head stands up beside the hub.
        k.tube([[4.4,0,33],[4.4,0,38],[4.4,0,39.2],[4.4,0,39.7]],[2.3,2.3,1.6,.4],'pipe',4);
    });
}

const height=3.1, r=2.2;
const elbows={
    // From a flange at the low x edge, turning to the high y edge.
    corner(k) {
        k.tube([[.4,3.6,height],[13.4,3.6,height],[16,4.6,height],[17,7.2,height],[17,24,height]],r,'pipe',5);
        turned(k,[0,3.6,height],[3,3.6,height],[[0,0],[3.5,0],[3.5,1.3],[2.9,1.5],[2.9,2.6],[2.2,2.8]],'flange',12);
        turned(k,[17,21.6,height],[17,24,height],[[2.2,0],[2.8,.2],[2.8,2.4],[0,2.4]],'flange',12);
    },
    // From the low y edge, turning to the high x edge.
    turn(k) {
        k.tube([[3.4,0,height],[3.4,3.4,height],[4.5,6,height],[7,7,height],[24,7,height]],r,'pipe',5);
        turned(k,[3.4,0,height],[3.4,2,height],[[0,0],[2.8,0],[2.8,1.6],[2.2,1.8]],'flange',12);
        turned(k,[22,7,height],[24,7,height],[[2.2,0],[2.8,.2],[2.8,2],[0,2]],'flange',12);
    },
    // Both pipes run into a box that feeds the fan.
    junction(k) {
        k.tube([[0,7,height],[7,7,height],[13,12.4,height]],r,'pipe',5);
        k.tube([[17,0,height],[17,12,height]],r,'pipe',5);
        turned(k,[17,7,height],[17,9.8,height],[[2.2,0],[3.2,.2],[3.2,2.8]],'flange',12);
        k.loft([[0,0],[4.6,0],[6.4,1.6]].map(([z,c])=>[[8+c,9.6+c],[21.4-c,9.6+c],[21.4-c,24],[8+c,24]].map(([x,y])=>[x,y,z])),'box');
        k.loft([21,23.9].map(y=>[[7,y,0],[22.4,y,0],[22.4,y,5.2],[20,y,7],[9.4,y,7],[7,y,5.2]]),'flange');
        for (const x of [11.5,17.9]) k.loft([[1.5,6.3],[1.5,7],[.9,7.3]].map(([s,z])=>circle(6,a=>[x+s*Math.cos(a),16+s*Math.sin(a),z])),'flange');
    },
};

// A fan sunk in a ring, two tiles square and ankle high.
function fan(k) {
    const at=[24,24];
    k.loft([[1,0],[1,.9],[2.2,1.4]].map(([c,z])=>[[c,c,z],[48-c,c,z],[48-c,48-c,z],[c,48-c,z]]),(band,side)=>band===0 && side>=0 ? 'edge' : 'plate');
    upright(k,at,[[19.6,1.3],[18.6,3.4],[17,4.7],[14.6,4.9],[13.6,4.4],[13.2,1.7],[0,1.7]],band=>band>4 ? 'pit' : 'ring',24);
    upright(k,at,[[3.4,1.7],[3.1,3.6],[1.8,4.3],[0,4.4]],'blade',12);
    for (let i=0;i<10;i++) {
        const a=i*Math.PI/5, put=([u,v,z])=>[24+u*Math.cos(a)-v*Math.sin(a),24+u*Math.sin(a)+v*Math.cos(a),z];
        k.sheet([[2.6,-.9,3.4],[12.7,-1.9,3.4],[12.7,1.3,2.5],[2.6,.7,2.7]].map(put),'blade');
    }
    for (let i=0;i<4;i++) k.within(([x,y,z])=>{
        const a=i*Q;
        return [24+x*Math.cos(a)-y*Math.sin(a),24+x*Math.sin(a)+y*Math.cos(a),z];
    },()=>{
        // A pair of clamps on each side, and a stop in each corner.
        mirror(s=>k.loft([[16.4,5],[18.6,5],[20.4,3.9],[22.2,1.6]].map(([x,z],n)=>[[x,s*7-3.2,1],[x,s*7+3.2,1],[x,s*7+2.6,z],[x,s*7-2.6,z]]),'clamp'));
        k.loft([[0,1],[.4,3.2],[1.2,4.3]].map(([c,z])=>[[15.6+c,15.6+c],[21-c,15.6+c],[21-c,21-c],[15.6+c,21-c]].map(([x,y])=>[x,y,z])),'clamp');
    });
    // Closes the near corner tile, which the maps also use alone.
    for (const turn of [p=>p,([x,y,z])=>[y,x,z]]) k.face([[24.02,24,.05],[24.02,46.8,.05],[24.02,46.8,1.2],[24.02,43.6,1.4],[24.02,41,4.7],[24.02,38.6,4.9],[24.02,37.2,1.7],[24.02,24,1.7]].map(turn),turn([30,34,2]),'pit');
}

// A pump on a bench, two tiles long: a hooded motor and a blue grille on one
// tile, a barred radiator and an outlet on the other.
function pump(k) {
    const spine=(y,Y,rows,ink)=>{
        const mid=rows.reduce((n,[x])=>n+x,0)/rows.length;
        rows.forEach(([x,z],i)=>{
            const [X,Z]=rows[(i+1)%rows.length];
            k.face([[x,y,z],[X,y,Z],[X,Y,Z],[x,Y,z]],[mid,(y+Y)/2,9],i<rows.length-1 ? ink : 'dark');
        });
    };
    // The bench, with an apron and four different feet.
    slab(k,[1,2,5.4],[46.8,18.6,7.6],'side');
    k.loft([[0,7.6],[0,8.8],[.7,9.3]].map(([c,z])=>[[13+c,1.6+c],[46.8-c,1.6+c],[46.8-c,19.2-c],[13+c,19.2-c]].map(([x,y])=>[x,y,z])),'deck');
    // Closes the bench where the maps use only its second tile.
    k.face([[24.02,2,5.5],[24.02,18.6,5.5],[24.02,18.6,8.8],[24.02,2,8.8]],[30,10,7],'side');
    slab(k,[1.2,18.4,.4],[4.6,22.8,8.8],'steel');
    slab(k,[1.2,2,.4],[4.6,5,5.4],'steel');
    k.loft([[17,22.6,18,0],[17,22.6,18,1.8],[18.4,21.2,17.6,5.4]].map(([x,X,y,z])=>[[x,y-4,z],[X,y-4,z],[X,23.4-(z>2)*4.6,z],[x,23.4-(z>2)*4.6,z]]),'steel');
    slab(k,[43.6,1.6,.4],[47.4,11.4,8.2],'steel');
    // The motor hood arches over and steps down to the bench.
    const hood=[[1.2,7.6],[1.2,15.4],[2.2,17.8],[4.2,19.2],[7,19.2],[9.2,17.6],[10,15],[10.4,13.4],[12.8,13],[14.6,11.8],[15.8,9.8],[16.2,7.6]];
    spine(1.4,8.8,hood,'hood');
    for (const [y,d] of [[1.4,1],[8.8,-1]]) {
        k.face([hood[0],...hood.slice(1,7),[10.4,7.6]].map(([x,z])=>[x,y,z]),[5,y+d,12],'hood');
        k.face([[10.2,7.6],...hood.slice(7)].map(([x,z])=>[x,y,z]),[13,y+d,10],'hood');
    }
    for (const [x,z,X,Z] of [[10.6,13.7,13,13.3],[13.4,13,15,11.9],[15.2,11.5,16.3,9.6]]) k.loft([1,9.2].map(y=>[[x,y,z-1.4],[X,y,Z-1.4],[X,y,Z],[x,y,z]]),'dark');
    k.face([[3,8.86,10],[8.4,8.86,10],[8.4,8.86,15.4],[3,8.86,16]],[5,5,12],'steel');
    slab(k,[1.4,9.6,7.6],[13,18.2,9.4],'steel');
    for (let i=0;i<6;i++) slab(k,[2+i*1.8,10.2,9.4],[3.1+i*1.8,17.6,9.95],'grille');
    // The radiator: an arch round four bright bars.
    const arch=(R,h)=>circle(12,a=>[37+R*Math.cos(a/2*12/11),0,h+R*.62*Math.sin(a/2*12/11)]);
    const [a,b]=[arch(8.4,14.3),arch(6,14.3)], outer=[[45.4,0,9.2],...a,[28.6,0,9.2]], inner=[[43,0,9.2],...b,[31,0,9.2]];
    for (let i=1;i<outer.length;i++) {
        const [p,q,P,R]=[outer[i-1],outer[i],inner[i-1],inner[i]], at=([x,,z],y)=>[x,y,z], mid=[(p[0]+R[0])/2,4,(p[2]+R[2])/2];
        k.face([at(p,1.8),at(q,1.8),at(q,6.6),at(p,6.6)],mid,'hood');
        k.face([at(P,1.8),at(R,1.8),at(R,6.6),at(P,6.6)],mid,'dark');
        for (const y of [1.8,6.6]) k.face([at(p,y),at(q,y),at(R,y),at(P,y)],mid,'hood');
    }
    for (const y of [2.6,5.4]) k.face([...inner].map(([x,,z])=>[x,y,z]),[37,4,12],'dark');
    for (let i=0;i<4;i++) for (const y of [5.6]) rod(k,[32.7+i*2.87,y,9.2],[32.7+i*2.87,y,i%3 ? 17.4 : 16.4],.75,'bar',5);
    // The outlet turns down to the floor between two clamps.
    upright(k,[36,20],[[3.8,0],[3.8,1],[3.2,1.3],[3.2,6.6],[3.8,7],[3.8,9],[2.6,9.7],[0,9.7]],'pipe',12);
    k.tube([[36,20,8],[36,14,10.2],[36,8,10]],2,'pipe',5);
    mirror(s=>k.loft([[17,10.2],[21,10],[23.4,7.4]].map(([y,z])=>[[36+s*3.8,y,z-3],[36+s*6.4,y,z-3],[36+s*6.4,y,z],[36+s*3.8,y,z]]),'steel'));
}

const tankLook={rim:120,coil:183,back:167,ring:205,dome:241,hub:205,label:159,pipe:127};
const paints=names=>key=>names[key] ?? 'steel';
const brown={...tankLook,coil:167};
export default [
    {name:'Base coolant tank half',placed:64,copies:[piece({'37F159':[0,0,1],'37F157':[1,0,1]}),piece({'37F158':[0,1,1],'37F156':[1,1,1]}),{...piece({'37F165':[0,1,1],'37F164':[1,1,1]}),look:brown},
        piece({'37F163':[0,0,0],'37F161':[1,0,0]}),piece({'37F162':[0,1,0],'37F160':[1,1,0]}),{...piece({'37F167':[0,1,0],'37F166':[1,1,0]}),look:brown}],
        look:tankLook,surface:paints({rim:'paint',ring:'plastic',hub:'plastic',label:'paint',pipe:'paint'}),build:pieces(tank)},
    {name:'Base floor pipe',placed:64,copies:[['37F196','corner'],['37F197','turn'],['37F198','junction']].map(([tag,shape])=>({cells:{[tag]:[0,0,0]},at:middle,shape})),
        look:{pipe:236,flange:234,box:239},surface:()=>'steel',build:drawn((k,shape)=>elbows[shape](k))},
    {name:'Base floor fan',placed:11,copies:[piece({'37F199':[0,0,0],'37F200':[1,0,0],'37F201':[0,1,0]}),piece({'37F202':[1,1,0]})],
        look:{edge:166,plate:240,ring:41,pit:68,blade:237,clamp:236},surface:paints({edge:'paint',plate:'paint',pit:'paint'}),build:pieces(fan)},
    {name:'Base pump tile',placed:11,copies:[piece({'37F194':[0,0,0]}),piece({'37F195':[1,0,0]})],
        look:{side:65,deck:92,steel:237,hood:239,dark:68,grille:102,bar:221,pipe:236},surface:paints({side:'paint',deck:'paint',hood:'paint',dark:'paint',bar:'chrome'}),build:pieces(pump)},
];

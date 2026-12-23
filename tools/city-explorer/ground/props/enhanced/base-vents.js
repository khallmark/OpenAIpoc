// Roof vents, tube frames and instrument pylons of an X-COM base.
import {drawn,middle,mirror,piece,pieces,slab,turned} from './base-parts.js';

// A gabled housing whose steep side looks down the x axis. A 'vent' has slats
// in it and a louvered front gable. A 'hatch' is open, and the other gable
// has the louvers.
function gable(k,shape) {
    const near=23.6, far=.4, side=[[.4,0],[.4,2.8],[8.6,17.3],[14.6,17.3],[23.6,4.6],[23.6,0]];
    for (let i=0;i<5;i++) {
        const [[x,z],[X,Z]]=[side[i],side[i+1]], quad=(a,b,c,d,ink)=>k.face([[x+(X-x)*c,a,z+(Z-z)*c],[x+(X-x)*c,b,z+(Z-z)*c],[x+(X-x)*d,b,z+(Z-z)*d],[x+(X-x)*d,a,z+(Z-z)*d]],[12,12,2],ink);
        if (i!==3) { quad(far,near,0,1,'case'); continue; }
        // The opening in the steep side.
        quad(far,3.4,0,1,'case');
        quad(20.6,near,0,1,'case');
        quad(3.4,20.6,0,.1,'case');
        quad(3.4,20.6,.84,1,'case');
    }
    for (const [y,d] of [[near,-1],[far,1]]) k.face(side.map(([x,z])=>[x,y,z]),[12,y+d,6],'end');
    // Along the steep side: a across it, b from its lower edge up, c out of it.
    const run=[-9,12.7*k.tall], size=Math.hypot(...run);
    k.within(([a,b,c])=>[23.6+(run[0]*b+run[1]*c)/size,a,4.6+(run[1]*b-run[0]*c)/size/k.tall],()=>{
        const low=.16*size, high=.9*size, deep=shape==='vent' ? -1.4 : -4.5, hole=[[3.4,low],[20.6,low],[20.6,high],[3.4,high]];
        hole.forEach(([a,b],i)=>{
            const [A,B]=hole[(i+1)%4], out=[(a+A)/2+((a+A)/2-12)*.2,(b+B)/2+((b+B)/2-(low+high)/2)*.2];
            k.face([[a,b,0],[A,B,0],[A,B,deep],[a,b,deep]],[...out,deep/2],'frame');
        });
        k.face(hole.map(p=>[...p,deep]),[12,8,deep-1],shape==='vent' ? 'dark' : 'glass');
        // A bright rim round the opening.
        for (const [a,b,A,B] of [[2.6,high-.8,21.4,high],[2.6,low,21.4,low+.8],[2.6,high,3.4,low],[20.6,high,21.4,low]])
            k.face([[a,b,.12],[A,b,.12],[A,B,.12],[a,B,.12]],[(a+A)/2,(b+B)/2,-1],'rim');
        if (shape==='vent') for (let i=0;i<7;i++) {
            const b=low+.3+i*(high-low)/7;
            k.face([[3.4,b,-1.2],[20.6,b,-1.2],[20.6,b+1.7,-.1],[3.4,b+1.7,-.1]],[12,b+1.2,-2],'slat');
        }
    });
    const louver=shape==='vent' ? near+.02 : far-.02, out=shape==='vent' ? .36 : -.36;
    for (let i=0;i<5;i++) {
        const z=1.6+i*3, Z=z+1.7, x=h=>Math.max(1.6,.4+(h-2.8)*8.2/14.5+1.4), X=h=>Math.min(22.6,23.6-(h-4.6)*9/12.7-1.6);
        k.face([[x(z),louver+out,z],[X(z),louver+out,z],[X(Z),louver,Z],[x(Z),louver,Z]],[12,12,z-4],'louver');
        k.face([[x(z),louver+out,z],[X(z),louver+out,z],[X(z),louver,z],[x(z),louver,z]],[12,louver,z+2],'dark');
    }
    // Small warning lights along the foot.
    for (let i=0;i<4;i++) k.face([[23.68,2.6+i*5.2,1.2],[23.68,5.8+i*5.2,1.2],[23.68,5.8+i*5.2,3],[23.68,2.6+i*5.2,3]],[20,4+i*5.2,2],'light');
}

// Bent tubes that rise from one foot to a bar at the wall. Rows of them stand side by side.
function frame(k) {
    const bow=(end,top,out)=>{
        const path=[[12,22,.8],[12+(end-12)*.35,20.6,top*.34],[12+(end-12)*.68,17,top*.66],[12+(end-12)*.88,11.6,top*.88],[end,6,top*.98],[end,1.6,top]];
        k.tube(path,out,'tube',3);
    };
    mirror(s=>{ bow(12+s*9.4,14.6,1.15); bow(12+s*4.4,9.4,.95); });
    slab(k,[1,.6,14],[23,2.6,15.6],'bar');
    slab(k,[6,.6,8.8],[18,2.4,10.2],'bar');
    for (const x of [2.6,21.4]) slab(k,[x-1,2.6,14.2],[x+1,6.4,15.6],'bar');
    slab(k,[9.8,20.4,0],[14.2,23.6,1.3],'foot');
}
// The padded end of a row: tubes that curl down from the next frame's bar.
function frameEnd(k) {
    for (const [y,r] of [[5,1.15],[19,1.15],[9.4,.95],[14.6,.95]]) {
        const inner=r<1, top=inner ? 10.6 : 14.8;
        k.tube([[23.7,y,top],[17,y,top+.5],[11,y,top-.4],[7.4,y,top-2.4],[6,y,top-5]],r,'tube',3);
    }
    for (const [x,z] of [[6,9],[6,4.8]]) turned(k,[x,z>6 ? 3 : 7.6,z],[x,z>6 ? 21 : 16.4,z],[[0,0],[2,0],[2.4,.6],[2.4,(z>6 ? 18 : 8.8)-.6],[2,z>6 ? 18 : 8.8],[0,z>6 ? 18 : 8.8]],'pad',12);
    slab(k,[14,4,13.6],[15.8,20,14.6],'bar');
}

// A tall cabinet, two floors by two tiles. The front half narrows to a waist
// and stands on an arched foot, with a pale lamp curving round each front corner.
function pylon(k) {
    // The rear half: a plain box with pale pilasters and a brace.
    slab(k,[2,.6,.6],[22,23.97,28.2],'case');
    mirror(s=>{
        const x=v=>12+s*v, quad=(p,ink,d=2)=>k.face(p.map(([v,y,z])=>[x(v),y,z]),[x(p[0][0]-d),p[0][1],p[0][2]],ink);
        for (const [y,Y] of [[2,6.4],[12.6,16.6]]) {
            const v=10.5;
            quad([[v,y,1.6],[v,Y,1.6],[v,Y,27.6],[v,y,27.6]],'pale');
            for (const e of [y,Y]) k.face([[x(10),e,1.6],[x(v),e,1.6],[x(v),e,27.6],[x(10),e,27.6]],[x(10),(y+Y)/2,14],'pale');
        }
        for (const y of [8,10]) quad([[10.06,y,1.6],[10.06,y+.9,1.6],[10.06,y+.9,27.6],[10.06,y,27.6]],'groove');
        // A flat arrow that points at the waist.
        const beam=(a,b,w)=>k.loft([a,b].map(([y,z])=>[[x(10.4),y,z-w],[x(11.4),y,z-w],[x(11.4),y,z+w],[x(10.4),y,z+w]]),'brace');
        beam([.8,17.4],[23.97,17.4],.8);
        beam([10,1.4],[26,16.4],1);
        beam([.8,1.2],[23.97,1.2],.8);
    });
    // The front half, as a rounded section that changes with height.
    const ring=(w,y,z,r=3)=>{
        const turn=(cx,cy,a)=>[0,1,2].map(i=>[cx+r*Math.cos(a+i*Math.PI/4),cy+r*Math.sin(a+i*Math.PI/4),z]);
        return [[12+w,24.01,z],...turn(12+w-r,y-r,0),...turn(12-w+r,y-r,Math.PI/2),[12-w,24.01,z]];
    };
    const body=[[9.4,42,1.8],[8.6,40.6,3.6],[7.2,38,7],[6.6,36.6,12],[7.2,37.6,17],[8.6,40.6,22],[10,43.4,26],[10.4,44.2,28.2]];
    k.loft(body.map(([w,y,z])=>ring(w,y,z,3.4)),'smooth',{caps:false});
    k.loft([[10.8,45.4,0],[10.8,45.4,1.2],[9.4,42,1.8]].map(([w,y,z])=>ring(w,y,z,2.6)),'case');
    // Buttress toes on each side of a lit arch.
    mirror(s=>k.loft([[4.6,10.4,46.4,.6],[4.9,9.6,43.6,6],[5.6,8,39,10.6]].map(([a,b,y,z])=>[[12+s*a,34,z],[12+s*b,34,z],[12+s*b,y,z],[12+s*a,y,z]]),'case'));
    k.prism([[7.6,.7],[16.4,.7],[16.4,2.8],[14.6,4.8],[12,5.6],[9.4,4.8],[7.6,2.8]],'y',38,44.6,'lamp');
    // The lamps: crescents that follow the front corners.
    mirror(s=>{
        const n=8, point=(t,low)=>{
            const u=t*2-1, bow=Math.sqrt(1-u*u*.999), z=24.8-low*4.6*bow+(1-low)*-1.2*bow, f=Math.max(0,Math.min(1,(z-17)/9)), w=7.4+2.6*f, y=38+5*f, r=3.4;
            const spread=t<.5 ? [w+.25,y-r-(0.5-t)*2*8] : [w-r-(t-.5)*2*3,y+.25], q=Math.min(1,Math.abs(u)*1.4);
            const corner=[w-r+(r+.35)*Math.cos(t*Math.PI/2),y-r+(r+.35)*Math.sin(t*Math.PI/2)];
            return [12+s*(corner[0]*(1-q)+spread[0]*q),corner[1]*(1-q)+spread[1]*q,z];
        };
        for (let i=0;i<n;i++) {
            const [a,b]=[i/n,(i+1)/n];
            k.face([point(a,1),point(b,1),point(b,0),point(a,0)],[12,34,point((a+b)/2,.5)[2]],'lamp');
        }
    });
    // A stepped lid overhangs all round.
    const lid=[[10.6,28.2,45],[11.4,28.6,46.4],[11.4,30.2,46.4],[10.8,30.6,45.6],[10.8,32,45.6],[10,32.5,44.6],[10,33.8,44.6],[8.6,35,42.6]];
    k.loft(lid.map(([w,z,y])=>{
        const r=3, back=12-w*.98;
        return [[12-w,back,z],[12+w,back,z],...[0,1,2].map(i=>[12+w-r+r*Math.cos(i*Math.PI/4),y-r+r*Math.sin(i*Math.PI/4),z]),...[2,3,4].map(i=>[12-w+r+r*Math.cos(i*Math.PI/4),y-r+r*Math.sin(i*Math.PI/4),z])];
    }),'lid');
    // Closes the front of the top tile, which the maps also use by itself.
    k.face([[3,24.02,20.02],[21,24.02,20.02],[21,24.02,28],[3,24.02,28]],[12,30,24],'case');
    k.face([[1.2,24.02,28.2],[22.8,24.02,28.2],[22.8,24.02,32],[20.6,24.02,34.6],[3.4,24.02,34.6],[1.2,24.02,32]],[12,30,30],'case');
    k.face([[5,24.02,20.02],[19,24.02,20.02],[19,36,20.02],[5,36,20.02]],[12,30,25],'case');
}
// Turned a quarter, the front looks along the x axis.
const quarter=k=>k.within(([x,y,z])=>[y,24-x,z],()=>pylon(k));

const paints=names=>key=>names[key] ?? 'paint';
export default [
    {name:'Base roof vent',placed:163,copies:[['37F140',0,'vent'],['37F141',90,'vent'],['37F146',0,'hatch'],['37F147',90,'hatch']].map(([tag,yaw,shape])=>({cells:{[tag]:[0,0,0]},at:middle,yaw,shape})),
        look:{case:240,end:128,frame:83,rim:234,dark:208,glass:208,slat:221,louver:21,light:167},surface:paints({slat:'steel',rim:'steel',glass:'glass',light:'plastic'}),build:drawn(gable)},
    {name:'Base tube frame',placed:9,copies:[{cells:{'37F142':[0,0,0]},at:middle},{cells:{'37F143':[0,0,0]},at:middle,yaw:-90}],
        look:{tube:221,bar:21,foot:68},surface:paints({tube:'chrome'}),build:drawn(frame)},
    {name:'Base tube frame end',placed:3,copies:[{cells:{'37F144':[0,0,0]},at:middle}],
        look:{tube:221,bar:21,pad:119},surface:paints({tube:'chrome',pad:'leather'}),build:drawn(frameEnd)},
    {name:'Base pylon',placed:2,copies:[piece({'37F139':[0,0,0],'37F138':[0,1,0],'37F137':[0,0,1],'37F136':[0,1,1]})],
        look:{case:240,smooth:239,lid:70,pale:120,groove:68,brace:41,lamp:20},surface:paints({smooth:'steel',lamp:'plastic'}),build:pieces(pylon)},
    {name:'Base pylon, turned',placed:3,copies:[piece({'37F135':[0,0,0],'37F134':[1,0,0],'37F133':[0,0,1]}),piece({'37F132':[1,0,1]})],
        look:{case:240,smooth:239,lid:70,pale:120,groove:68,brace:41,lamp:20},surface:paints({smooth:'steel',lamp:'plastic'}),build:pieces(quarter)},
];

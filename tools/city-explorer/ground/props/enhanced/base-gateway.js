// The great machine in the middle of an X-COM base: a drum on four posts over an
// open ring, on a platform with a round nozzle at each end and jointed yellow
// arms at its sides. It covers a cross of tiles 4 by 6, two floors tall. The maps
// also use its front nozzle and one of its arms alone.
import {circle} from './parts.js';
import {mirror,piece,pieces,rod,slab,turned,upright} from './base-parts.js';

// The nozzle in its saddle, two tiles wide. It faces up the y axis.
function nozzle(k) {
    const outer=[[.6,13.4],[4.6,13.7],[8.6,12.8],[12,10.2],[14.2,6.2],[15.2,0]], inner=[[.6,9.4],[4,9.6],[6.8,8.6],[9.2,6.6],[10.6,4],[11.2,0]];
    for (const [x,X] of [[1,14.6],[33.4,47]]) {
        for (let i=1;i<outer.length;i++) {
            const [a,b,c,d]=[outer[i-1],outer[i],inner[i-1],inner[i]], mid=[(x+X)/2,(a[0]+d[0])/2,(a[1]+d[1])/2];
            const rim=1.1, edge=(p,q,u,v)=>[[u,...p],[v,...p],[v,...q],[u,...q]], drop=([y,z])=>[y-(y>8 ? .7 : 0),Math.max(0,z-.55)];
            // Soft shoulders on both edges of the saddle.
            k.face(edge(a,b,x+rim,X-rim),mid,'shell');
            for (const [u,v] of [[x,x+rim],[X,X-rim]]) k.face([[u,...drop(a)],[v,...a],[v,...b],[u,...drop(b)]],mid,'shell');
            k.face(edge(c,d,x,X),mid,'under');
            for (const u of [x,X]) k.face([[u,...drop(a)],[u,...drop(b)],[u,...d],[u,...c]],mid,'side');
        }
        for (const [i,d] of [[0,1],[outer.length-1,1]]) {
            const [a,b]=[outer[i],inner[i]], low=[a[0]-(i ? .7 : 0),Math.max(0,a[1]-.55)];
            k.face([[x,...low],[x+1.1,...a],[X-1.1,...a],[X,...low],[X,...b],[x,...b]],[(x+X)/2,i ? (a[0]+b[0])/2 : 4,i ? 4 : 11],'side');
        }
    }
    k.loft([14.6,16].map(x=>[[x,.8,0],[x,14,0],[x,12,9.6],[x,8,12],[x,.8,12.8]]),'under');
    k.loft([32,33.4].map(x=>[[x,.8,0],[x,14,0],[x,12,9.6],[x,8,12],[x,.8,12.8]]),'under');
    k.loft([16,32].map(x=>[[x,.8,.4],[x,14.8,.4],[x,14.8,9.6],[x,12.6,12.6],[x,9,13.4],[x,.8,13.4]]),'face');
    const at=[24,14.8,5.9];
    turned(k,at,[24,20,5.9],[[7,0],[6.8,.9],[6.1,1]],'face',24);
    turned(k,at,[24,20,5.9],[[6.1,1],[5.9,1.25],[5.4,1.1],[5.3,.3]],'gilt',24);
    turned(k,at,[24,20,5.9],[[5.3,.3],[0,.05]],'bore',24);
    turned(k,at,[24,20,5.9],[[3.6,0],[3.1,.8],[1.8,1.35],[0,1.5]],'lens',12);
}

// One jointed arm that reaches down the x axis from its shoulder.
function arm(k) {
    const joints=[[16,6,2],[20.2,6,9],[15,6,14],[8.6,6,12.6],[6.2,6,8.2]], T=k.tall;
    for (let i=1;i<joints.length;i++) {
        const [[x,,z],[X,,Z]]=[joints[i-1],joints[i]], n=Math.hypot(X-x,(Z-z)*T), side=[-(Z-z)*T/n,(X-x)/n/T], w=i<3 ? 1.7 : 1.35;
        k.loft([[.12,.75],[.3,1],[.7,1],[.88,.75]].map(([t,s])=>[[1,1],[1,-1],[-1,-1],[-1,1]].map(([a,b])=>[x+(X-x)*t+a*side[0]*w*s,6+b*w*s,z+(Z-z)*t+a*side[1]*w*s])),i%2 ? 'arm' : 'glow');
    }
    joints.slice(0,-1).forEach(([x,,z],i)=>turned(k,[x,3.9,z],[x,8.1,z],[[0,0],[i<3 ? 1.7 : 1.4,0],[i<3 ? 1.7 : 1.4,4.2],[0,4.2]],'joint',9));
    upright(k,[16,6],[[2.4,0],[2.4,1.2],[1.5,2]],'joint',9);
    // Two fingers.
    mirror(s=>k.loft([[6.6,8.8,1.1],[5.2+(s>0)*2,6.6,.9],[5.6+(s>0)*1.2,4.8,.4]].map(([x,z,r])=>[[x-r,6-r+s*.1,z],[x+r,6-r+s*.1,z],[x+r,6+r+s*.1,z],[x-r,6+r+s*.1,z]]),'arm'));
}

const C=[48,72];
function machine(k) {
    const about=(turn,draw)=>k.within(([x,y,z])=>{
        const a=turn*Math.PI/2, c=Math.round(Math.cos(a)), s=Math.round(Math.sin(a));
        return [C[0]+x*c-y*s,C[1]+x*s+y*c,z];
    },draw);
    // The platform: a cut diamond with a round lobe at each tip.
    const deck=(c,z)=>[[36,8],[8,36],[-8,36],[-36,8],[-36,-8],[-8,-36],[8,-36],[36,-8]].map(([x,y])=>[C[0]+x*c,C[1]+y*c,z]);
    k.loft([deck(.97,11.8),deck(1,12.2),deck(1,13.8),deck(.985,14.1)],(band,side)=>band<2 && side>=0 ? 'edge' : 'deck');
    for (let i=0;i<4;i++) about(i,()=>{
        upright(k,[36,0],[[8.4,11.8],[9,12.2],[9,14],[8.6,14.4],[0,14.4]],band=>band<2 ? 'edge' : 'deck',18);
        // The posts stand between the lobes.
        upright(k,[16.2,16.2],[[3.4,14],[3.4,14.8],[2.7,15.2],[2.7,19.6],[1.6,20]],'foot',9);
        upright(k,[16.2,16.2],[[1.5,20],[1.5,33.6]],'post',9);
        upright(k,[16.2,16.2],[[1.3,33.6],[2.5,34.2],[2.9,35.2],[2.5,36.2],[1.3,36.8],[0,37]],'bronze',12);
    });
    upright(k,C,[[27.6,14.1],[27.4,15],[23.4,15.8],[22,17],[21.8,21.4],[20.8,21.9],[19.6,21.4],[19.6,16]],band=>band<2 ? 'plate' : band<6 ? 'ring' : 'inner',30);
    k.face(circle(24,a=>[C[0]+19.8*Math.cos(a),C[1]+19.8*Math.sin(a),16.2]),[...C,10],'inner');
    // What shows between the ring and the drum: a core, blue leads and small blocks.
    upright(k,C,[[12,16.2],[11.4,18],[8,19],[8,23.8]],'inner',12);
    for (let i=0;i<8;i++) {
        const a=(i+.35)*Math.PI/4, at=(r,b,z)=>[C[0]+r*Math.cos(a+b),C[1]+r*Math.sin(a+b),z];
        k.tube([at(8,0,22),at(12,.08,21.6),at(15,.2,19.4),at(17.6,.3,17)],.75,i%2 ? 'lead' : 'copper',3);
        if (i%2) k.loft([16.2,18.6,19].map((z,n)=>[[13.6,-.13],[17.4,-.1],[17.4,.1],[13.6,.13]].map(([r,b])=>at(r-(n===2)*.4,b-.35,z))),'plate');
    }
    // The drum, with ridges on its lid and a yellow core in its well.
    upright(k,C,[[0,23.8],[18.6,23.8],[20.4,24.6],[20.4,35.6],[20.8,36],[20.8,37],[20,38.2],[17.6,39],[17,38.5],[14.6,38.8],[14,38.2],[11.8,38.4],[11,37.4],[10.4,30.4],[0,30.4]],
        band=>band<3 ? 'drum' : band<12 ? 'lid' : 'well',30);
    for (let i=0;i<8;i++) {
        const a=(i+.5)*Math.PI/4, at=(b,z)=>[C[0]+20.75*Math.cos(a+b),C[1]+20.75*Math.sin(a+b),z];
        for (const b of [-.24,0]) k.face([at(b,26.4),at(b+.24,26.4),at(b+.24,34.4),at(b,34.4)],[...C,30],'panel');
    }
    k.face(circle(15,a=>[C[0]+9.4*Math.cos(a),C[1]+9.4*Math.sin(a),30.8]),[...C,20],'arm');
    upright(k,C,[[3.4,30.8],[3.4,36.6],[2.6,37.2],[0,37.2]],'arm',12);

    // Below the platform: a pillar, two copper pipes and jacks under the side lobes.
    k.loft([[17,0],[17,1.6],[14.6,2.4],[14.6,11.9]].map(([r,z])=>circle(8,a=>[C[0]+r*Math.cos(a+Math.PI/8),C[1]+r*Math.sin(a+Math.PI/8),z])),'foot');
    mirror(s=>{
        upright(k,[C[0]+s*17,C[1]+s*24],[[3.2,0],[3.2,1.6],[2.3,2],[2.3,11.9]],'copper',9);
        for (const [x,y] of [[33,-5],[33,5],[41,0]]) {
            rod(k,[C[0]+s*x,C[1]+y,3],[C[0]+s*x,C[1]+y,12],.85,'post',6);
            upright(k,[C[0]+s*x,C[1]+y],[[2.1,0],[2.1,3.4],[1.6,3.8],[0,3.8]],'foot',9);
        }
    });

    // A neck to each nozzle, and the far nozzle itself.
    mirror(s=>k.within(([x,y,z])=>[C[0]+s*x,C[1]+s*y,z],()=>{
        k.loft([26,49.4].map(y=>[[-15,y,8.6],[15,y,8.6],[15,y,11.8],[13.4,y,13.4],[-13.4,y,13.4],[-15,y,11.8]]),'deck');
        slab(k,[-9,17,0],[9,49.2,8.6],'foot');
        k.tube([[13.4,33,13],[13.4,33,16.4],[13.4,34.4,17.6],[13.4,41.6,17.6],[13.4,43,16.4],[13.4,43,13]],.9,'copper',3);
        // A round grating on the lobe.
        upright(k,[0,36],[[6.8,14.4],[6.8,14.9],[6.2,15.2],[0,15.2]],'plate',18);
        for (let i=0;i<8;i++) {
            const a=i*Math.PI/4, at=(r,b)=>[r*Math.cos(a+b),36+r*Math.sin(a+b),15.25];
            k.face([at(2,-.3),at(5.6,-.2),at(5.6,.2),at(2,.3)],[0,36,10],'inner');
        }
    }));
    k.within(([x,y,z])=>[72-x,23.4-y,z],()=>nozzle(k));

    // Arms on the side lobes. The fourth stands in its own tile.
    const seat=(x,y)=>{
        k.loft([[4.4,14.4],[4.4,15.4],[3.2,16.6]].map(([r,z])=>[[x-r,y-r,z],[x+r,y-r,z],[x+r,y+r,z],[x-r,y+r,z]]),'red');
        upright(k,[x,y],[[2,16.6],[2,19.98]],'arm',9);
    };
    for (const y of [66,78]) { seat(8,y); seat(88,y); }
    k.within(([x,y,z])=>[72+x,72-y,20+z],()=>arm(k));
    for (const s of [-1,1]) k.within(([x,y,z])=>[24-x,72+s*y,20+z],()=>arm(k));
}

const look={shell:227,side:70,under:208,face:237,gilt:169,bore:244,lens:235,edge:239,deck:227,foot:70,post:102,bronze:116,plate:126,ring:125,inner:78,lead:204,copper:89,drum:241,lid:83,well:129,panel:229,arm:159,glow:249,joint:247,red:216};
const steel=['shell','face','deck','ring','post'];
const surface=key=>steel.includes(key) ? 'steel' : key==='lens' ? 'chrome' : key==='gilt' || key==='bronze' ? 'gold' : key==='lead' ? 'plastic' : 'paint';
const far=Object.fromEntries([[168,1,0],[170,1,1],[173,1,2],[177,1,3],[180,1,4]].flatMap(([n,x,y])=>[[`37F${n}`,[x,y,0]],[`37F${n+1}`,[x+1,y,0]]]));
export default [
    {name:'Base great machine',placed:2,copies:[
        piece({...far,'37F175':[3,2,0],'37F179':[3,3,0],'37F185':[1,2,1],'37F186':[2,2,1],'37F187':[3,2,1],'37F189':[1,3,1],'37F190':[2,3,1]}),
        piece({'37F172':[0,2,0],'37F176':[0,3,0],'37F184':[0,2,1],'37F188':[0,3,1]})],look,surface,build:pieces(machine)},
    {name:'Base nozzle',placed:3,copies:[{cells:{'37F182':[0,0,0],'37F183':[1,0,0]},at:[0,0,0]}],look,surface,build:nozzle},
    {name:'Base jointed arm',placed:2,copies:[{cells:{'37F191':[0,0,0]},at:[0,0,0]}],look,surface,build:arm},
];

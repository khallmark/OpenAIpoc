// Tanks, jars, gas bottles, capsules and other round lab equipment.
import {up} from '../machines.js';
import {pick} from './surface.js';
import {circle} from './parts.js';
import {slab, onFront, onSide, patch, plate, lights, mirror, barrel, FRONT, SIDE, BACK, FAR} from './machine-parts.js';

const around=(n,r,draw,from=0)=>{ for (let i=0;i<n;i++) { const a=from+i*2*Math.PI/n; draw(r*Math.cos(a),r*Math.sin(a),a); } };

// A glass cylinder between a heavy foot with a control panel and a wide cap.
function specimenTank(k) {
    k.lathe([[8.8,0],[8.8,1.5],[7.8,1.8],[7.8,2.6],[8.8,3],[8.8,5.9],[6.2,6.9]],b=>b===2 ? 'seam' : 'shell',{sides:6});
    k.lathe([[6.2,6.8],[6.2,14.8]],'glow',{sides:6});
    k.lathe([[6.2,14.7],[8,15.2],[8,17.1],[7.2,17.8],[5.6,17.8]],'shell',{sides:6});
    k.face(circle(18,a=>[5.6*Math.cos(a),5.6*Math.sin(a),17.8]),[0,0,10],'lid');
    // The panel wraps a third of the foot.
    k.within(([x,y,z])=>{ const a=Math.PI/2-x/8.9; return [(8.9+y)*Math.cos(a),(8.9+y)*Math.sin(a),z]; },()=>{
        for (let i=0;i<4;i++) k.face([[-5+i*2.5,.1,3.3],[-2.5+i*2.5,.1,3.3],[-2.5+i*2.5,.1,5.5],[-5+i*2.5,.1,5.5]],[-4+i*2.5,-3,4],'panel');
        for (let i=0;i<6;i++) k.face([[-4.5+i*1.55,.2,3.8],[-3.6+i*1.55,.2,3.8],[-3.6+i*1.55,.2,5],[-4.5+i*1.55,.2,5]],[-4+i*1.55,-3,4],['one','two','three'][i%3]);
    });
}

// A green jar standing on a white instrument box.
function jarBox(k) {
    k.box([-5.6,-5.6,0],[5.6,5.6,7],'box',.4);
    k.lathe([[4.2,6.9],[4.2,7.4],[3.6,7.7]],'box',{sides:8});
    k.lathe([[3.7,7.5],[3.8,8],[3.8,13],[3.4,14],[2.4,14.6],[0,14.8]],b=>b<1 ? 'base' : 'jar',{sides:8});
    onFront(k,5.6,()=>{
        plate(k,[-3.6,1.6],[2.6,9.8],.2,'panel');
        lights(k,[-3.2,2],[2.2,9.4],['aba','www','bab','aaa'],{a:'one',b:'two',w:'white'},.26,.6);
    });
}

// A lit capsule held between the floor plate and the canopy of an open frame.
// The boxed one has solid sides with colored signs.
function capsule(k,{boxed}) {
    slab(k,[-5.8,-8,0],[5.8,7.6,1.4],'frame');
    slab(k,[-4.8,-7.2,1.4],[4.8,6.2,2.2],'frame');
    slab(k,[-5.8,-8.2,1.4],[5.8,-6.6,16.4],'back');
    k.prism([[-8.4,16.4],[7.6,16.4],[8.2,16.9],[7.8,17.5],[-8.4,17.9]],'x',-6.2,6.2,'canopy');
    k.lathe([[3.1,2.2],[3.7,2.8],[3.7,8.4],[4.1,8.5],[4.1,9.2],[3.7,9.3],[3.7,14.2],[4.4,14.6],[4.4,15.6],[3.9,16.4]],
        b=>b>5 ? 'collar' : b>1 && b<5 ? 'clamp' : 'glow',{sides:5,at:[0,boxed ? 3 : .8]});
    if (!boxed) { mirror(s=>slab(k,[Math.min(s*3.6,s*5.6),-6.6,8.5],[Math.max(s*3.6,s*5.6),-5.4,9.1],'clamp')); return; }
    mirror(s=>{
        slab(k,[Math.min(s*4.6,s*5.8),-6.6,1.4],[Math.max(s*4.6,s*5.8),6.8,16.4],'edge');
        onSide(k,s,5.8,()=>[['red',2,5.4],['amber',5.8,10],['green',10.4,15.8]].forEach(([ink,z,Z])=>patch(k,-6.2,z,6.2,Z,ink,.1)));
    });
}

// The bottles stand in a triangle, strapped twice, with a red valve in each gap.
function bottles(k) {
    k.lathe([[4.8,0],[4.8,2],[4.2,2.3],[0,2.3]],'strap',{sides:4});
    around(3,2.5,(x,y)=>k.lathe([[2.2,2],[2.2,8.4],[1.7,9.2],[0,9.5]],b=>b ? 'tip' : 'bottle',{at:[x,y],sides:3}));
    around(3,2.5,(x,y)=>k.tube([[x,y,9.3],[x,y,11]],.14,'strap',3));
    k.lathe([[0,6.4],[4.8,6.4],[4.8,7.3],[0,7.3]],'strap',{sides:4});
    around(3,4.3,(x,y)=>k.lathe([[1.1,0],[1.1,2.4],[.55,2.8],[.55,5.8],[0,5.9]],'valve',{at:[x,y],sides:1}),Math.PI/3);
}
function bottle(k) {
    k.lathe([[2.1,0],[2.1,6.4],[1.6,7.3],[.7,7.6],[0,7.6]],b=>b ? 'tip' : 'bottle',{sides:5});
}
function bottleTip(k) {
    k.ball([0,0,2.1],[3.4,3.4,up(3.4)],'tip',{});
    k.tube([[3,0,2.5],[8.6,0,2.5]],.4,'pin',4);
}

// The same ribbed canister as 03F149 in scenery.js, in blue plastic.
function ribbedCanister(k) {
    const rings=[1.6,3.9,6.2,8.5];
    k.lathe([[3.6,0],[4.6,.4],...rings.flatMap(z=>[[4.4,z-.6],[5.1,z],[5.1,z+.7],[4.4,z+1.3]]),[4.2,10],[2.4,10.7],[2,10.7],[2,11.6],[0,11.6]],
        b=>b>1 && b<18 && b%4===2 ? 'rib' : b>18 ? 'cap' : 'body',{sides:5});
    k.tube([[-2.2,0,10.9],[-2.2,0,12.2],[2.2,0,12.2],[2.2,0,10.9]],.35,'cap',4);
}

// The coil of 03F134 in scenery.js: four posts with red beads round a glowing core.
function coilFrame(k) {
    k.lathe([[4.4,0],[4.4,.6],[3.2,2],[1.8,3],[2.4,5],[2.4,9.6],[1.5,11.4],[.5,12.4]],'core',{sides:5});
    k.tube([[0,0,12.2],[0,0,15]],.5,'rod',3);
    k.lathe([[2,3.2],[5.6,3.2],[5.8,3.8],[5.6,4.3],[2,4.3]],'collar',{sides:5});
    k.lathe([[2.2,6.6],[3.9,6.6],[3.9,7.5],[2.2,7.5]],'collar',{sides:5});
    const bead=(x,y,z)=>k.loft([[.05,-.85],[1.25,0],[.05,.85]].map(([r,h])=>circle(6,a=>[x+r*Math.cos(a),y+r*Math.sin(a),z+h])),'bead',{caps:false});
    around(4,6.4,(x,y)=>{
        k.tube([[x,y,2.6],[x,y,17]],.75,'post',3);
        k.tube([[x,y,16.6],[0,0,15.2]],.4,'brace',3);
        k.tube([[x,y,3.8],[x*.8,y*.8,3.8]],.5,'collar',3);
        for (const z of [8.2,12.6,17]) bead(x,y,z);
    });
    bead(0,0,15.2);
}

// A white drum behind a round lens, in a gray cradle, with a finned blue cooler.
function drumPump(k,{fins}) {
    k.box([-7,-.6,.8],[7,7.4,9.6],'shell',1.5);
    k.within(([x,y,z])=>[x,7.3+z*k.tall,5.2+up(y)],()=>k.lathe([[5.5,0],[5.3,up(.7)],[4,up(1.5)],[0,up(1.8)]],b=>b ? 'lens' : 'shell',{sides:6}));
    // The cradle stands on two feet; the neck joins it to the cooler.
    k.box([-7.8,-2.6,1.6],[7.8,-.4,10.2],'cradle',1);
    mirror(s=>k.prism([[-3.4,0],[.8,0],[-.4,2.4],[-2.6,2.4]],'x',Math.min(s*5.6,s*8.2),Math.max(s*5.6,s*8.2),'cradle'));
    slab(k,[-6,-4.8,1.8],[6,-2.6,9],'neck');
    slab(k,[-5.6,-8,1.4],[5.6,-4.8,8.4],'cooler');
    k.within(([x,y,z])=>[-x,-8-y,z],()=>{ for (let i=0;i<fins;i++) slab(k,[-5,0,2.1+i*1.55],[5,.7,2.8+i*1.55],'fin'); });
}

// A length of insulated pipe, cut open to show the bundle of lines inside.
// It fills the tile from end to end, so lengths placed in a row join.
function pipeLength(k) {
    barrel(k,[0,8.2],[[6.3,-11.95],[6.3,11.95]],'skin',18);
    mirror(s=>{
        const disc=(r,y,x=0,z=8.2,n=12)=>circle(n,a=>[x+r*Math.cos(a),s*y,z+r*Math.sin(a)/k.tall]);
        k.face(disc(5.8,11.97),[0,0,8.2],'dark');
        [[0,0],[-2.9,1.5],[2.8,1.9],[-2.1,-2.7],[2.5,-2.3],[.2,3.7]].forEach(([x,z],i)=>k.face(disc(1.5,11.99,x,8.2+up(z),6),[0,0,8.2],i%2 ? 'wire' : 'core'));
    });
    slab(k,[-.6,-.6,0],[.6,.6,4],'post');
}
function pipePost(k,{foot}) {
    slab(k,[-.7,-.7,0],[.7,.7,17.9],'post');
    if (foot) k.lathe([[2.8,0],[2.8,.4],[.9,.8]],'foot',{sides:2});
}
// A low four-sided lid with bright seams that meet at a lifting post.
function seamedLid(k) {
    const ring=(r,z)=>[[-r,-r,z],[r,-r,z],[r,r,z],[-r,r,z]];
    k.loft([ring(6.4,0),ring(6.2,3),ring(.4,5)],'lid');
    for (const [x,y] of [[-1,-1],[1,-1],[1,1],[-1,1]]) k.tube([[x*6.4,y*6.4,.2],[x*6.2,y*6.2,3.1],[x*.3,y*.3,5.1]],.35,'seam',3);
    k.tube([[0,0,4.8],[0,0,8.4]],.5,'seam',4);
}

const drums={shell:230,lens:17,cradle:36,neck:221,cooler:102,fin:226}, bright={...drums,cooler:199,fin:106};
const gas={bottle:176,tip:138,strap:24,valve:216,pin:213};
const amber={frame:127,back:128,canopy:41,clamp:241,collar:105,glow:161,edge:127,red:165,amber:143,green:149};

export default [
    {
        name:'Specimen tank',placed:236,
        copies:[{cells:{'03F160':[0,0,0]},at:[12,12],yaw:-5}],
        look:{shell:233,seam:208,lid:122,glow:120,panel:244,one:110,two:213,three:224},
        surface:pick({glow:'glass',panel:'matte',seam:'matte',one:'glass',two:'glass',three:'glass'},'glaze'),
        build:specimenTank,
    },
    {
        name:'Specimen jar',placed:7,
        copies:[{cells:{'03F161':[0,0,0]},at:[12,12],yaw:FRONT}],
        look:{box:232,base:142,jar:140,panel:244,one:216,two:9,white:230},
        surface:pick({jar:'glass',panel:'matte',one:'glass',two:'glass',white:'glass'},'paint'),
        build:jarBox,
    },
    {
        name:'Lit capsule',placed:93,
        copies:[
            {cells:{'03F154':[0,0,0]},at:[8.6,12],yaw:SIDE,shape:{}},
            {cells:{'03F155':[0,0,0]},at:[12,8.6],yaw:FRONT,shape:{}},
            {cells:{'26F32':[0,0,0]},at:[12,14.6],yaw:SIDE,shape:{boxed:true}},
        ],
        look:amber,
        surface:pick({glow:'glass',collar:'glaze',clamp:'steel',red:'glass',amber:'glass',green:'glass'},'paint'),
        build:capsule,
    },
    {
        name:'Gas bottles',placed:143,
        copies:[{cells:{'02F88':[0,0,0]},at:[12,12],yaw:225},{cells:{'02F89':[0,0,0]},at:[12,12],yaw:45}],
        look:gas,
        surface:pick({tip:'gold',strap:'steel',valve:'paint'},'paint'),
        build:bottles,
    },
    {
        name:'Loose gas bottle',placed:10,
        copies:[{cells:{'02F90':[0,0,0]},at:[16,12]}],
        look:gas,surface:pick({tip:'gold'},'paint'),build:bottle,
    },
    {
        name:'Loose bottle tip',placed:5,
        copies:[{cells:{'02F91':[0,0,0]},at:[12,12],yaw:-45}],
        look:gas,surface:pick({},'gold'),build:bottleTip,
    },
    {
        name:'Blue ribbed canister',placed:17,
        copies:[{cells:{'04F86':[0,0,0]},at:[12,12],yaw:20}],
        look:{body:9,rib:110,cap:102},
        surface:pick({cap:'steel'},'plastic'),
        build:ribbedCanister,
    },
    {
        name:'Beaded coil',placed:53,
        copies:[
            {cells:{'05F46':[0,0,0]},at:[12,12],yaw:0},
            {cells:{'50F52':[0,0,0]},at:[12,12],yaw:0},
        ],
        look:{core:100,rod:102,post:105,brace:102,collar:177,bead:217,spark:213},
        surface:pick({core:'glass',bead:'glaze',spark:'glass',collar:'gold'},'steel'),
        build:coilFrame,
    },
    {
        name:'Drum pump',placed:405,
        copies:[
            {cells:{'02F82':[0,0,0]},at:[12,12],yaw:SIDE,shape:{fins:4},look:bright},
            {cells:{'02F83':[0,0,0]},at:[12,12],yaw:FRONT,shape:{fins:4},look:bright},
            {cells:{'02F84':[0,0,0]},at:[12,12],yaw:BACK,shape:{fins:4}},
            {cells:{'18F236':[0,0,0]},at:[12,12],yaw:BACK,shape:{fins:4}},
            {cells:{'02F85':[0,0,0]},at:[12,12],yaw:FAR,shape:{fins:4},look:bright},
        ],
        look:drums,
        surface:pick({lens:'glaze',cradle:'steel',fin:'steel',neck:'steel'},'paint'),
        build:drumPump,
    },
    {
        name:'Insulated pipe length',placed:154,
        copies:[
            {cells:{'20F188':[0,0,0]},at:[12,12],yaw:FRONT},
            {cells:{'20F189':[0,0,0]},at:[12,12],yaw:SIDE},
        ],
        look:{skin:225,dark:78,wire:45,core:58,post:127},
        surface:pick({dark:'matte',wire:'matte',core:'matte',post:'steel'},'plastic'),
        build:pipeLength,
    },
    {
        name:'Pipe post',placed:24,
        copies:[
            {cells:{'20F190':[0,0,0]},at:[12,12],shape:{foot:true}},
            {cells:{'20F191':[0,0,0]},at:[12,12],shape:{}},
        ],
        look:{post:127,foot:24},surface:pick({},'steel'),build:pipePost,
    },
    {
        name:'Seamed lid',placed:1,
        copies:[{cells:{'20F199':[0,0,0]},at:[12,12]}],
        look:{lid:84,seam:232},surface:pick({seam:'steel'},'paint'),build:seamedLid,
    },
];

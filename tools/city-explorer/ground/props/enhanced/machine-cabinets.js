// Tall machines that stand against a wall: warning pylons, control walls,
// server cabinets, drink machines and the lamp housings of the building site.
import {flat, rim, oblong, up} from '../machines.js';
import {pick} from './surface.js';
import {circle} from './parts.js';
import {slab, onFront, onSide, onBack, patch, plate, lights, mirror, FRONT, SIDE, BACK, FAR} from './machine-parts.js';

// A dark post with a warning sign under a sloped hood, a lit panel at its foot
// and two bent pipes on each side. The sprites show one side; the other mirrors it.
function pylon(k) {
    slab(k,[-5,-8,0],[5,5,5.6],'body');
    slab(k,[-5,-8,5.6],[5,4.6,11.4],'neck');
    k.prism([[-8.2,11.2],[6.4,11.2],[8.2,11.8],[8.2,16.2],[6.8,17],[-6.4,17.8],[-8.2,17.2]],'x',-5.8,5.8,(band,side)=>side<0 ? 'body' : side>=3 && side<=5 ? 'hood' : 'body');
    onFront(k,8.2,()=>{
        plate(k,[-5.4,19.5],[5.4,26.3],.25,'sign');
        for (const [a,b,c] of [[[2.6,25.6],[-1.6,22.6],[.6,22.9]],[[-2.6,20.4],[1.6,23.2],[-.6,23]]]) flat(k,[a,b,c],'mark',.32);
    });
    onFront(k,4.6,()=>{
        plate(k,[-1.4,10],[1.2,16.6],.5,'metal');
        plate(k,[1.9,12.4],[2.9,17.6],.35,'glass');
    });
    onFront(k,5,()=>{
        plate(k,[-4.6,1.2],[4.6,8.2],1.1,'metal');
        patch(k,-3.9,1.4,.4,4.3,'glass',1.2);
        patch(k,1,1.4,3.9,4.3,'lamp',1.2);
    });
    mirror(s=>{
        for (const y of [-4.4,1.6]) k.tube([[s*4.8,y,5.9],[s*6.7,y,5],[s*7.2,y,3.2],[s*7.2,y,0]],1.1,'pipe',4);
        slab(k,[Math.min(s*4.6,s*5.2),-6.5,6.4],[Math.max(s*4.6,s*5.2),-5,12],'metal');
    });
}

// Two bays of lights over round gauges and three drawers.
const bays=['ppry','pppr','ryrp','prpp'];
function controlWall(k) {
    slab(k,[-11.8,-3.9,0],[11.8,3.2,17.9],'side');
    slab(k,[-11.8,3.2,17],[11.8,3.9,17.9],'side');
    slab(k,[-11.8,3.2,0],[11.8,3.6,.7],'side');
    onFront(k,3.2,()=>mirror(s=>{
        const x=s*5.9;
        plate(k,[x-5.6,18.9],[x+5.6,27.6],.35,'dark');
        lights(k,[x-5,19.3],[x+5,27.2],s<0 ? bays : [...bays].reverse(),{p:'one',r:'two',y:'three'},.42,.62);
        plate(k,[x-5.6,12.9],[x+5.6,18.5],.45,'band');
        k.lathe([[2,0],[1.9,up(.95)],[1.3,up(.95)],[1.2,up(.7)],[0,up(.7)]],b=>b<2 ? 'rim' : 'gauge',{at:[x,15.7],sides:5});
        for (let i=0;i<3;i++) {
            const y=1.4+i*3.85;
            plate(k,[x-5.6,y],[x+5.6,y+3.5],.55,'drawer');
            plate(k,[x-4.2,y+2.3],[x+4.2,y+2.8],1.05,'pull');
        }
    }));
}

// A pair of tall black doors in a brown frame, with an orange strip light above.
function server(k,{doors}) {
    const W=11.8;
    slab(k,[-W,-7.8,0],[W,5.6,17.9],'case');
    mirror(s=>onSide(k,s,W,()=>{ const [a,b]=s>0 ? [-5.5,7.7] : [-7.7,5.5]; patch(k,a,.2,b,11.6,'side',.05); patch(k,a,12,b,17.6,'side',.05); }));
    mirror(s=>slab(k,[s>0 ? W-1.1 : -W,5.6,0],[s>0 ? W : 1.1-W,7.6,17.2],'edge'));
    slab(k,[-.6,5.6,1.8],[.6,7.4,17.9],'edge');
    slab(k,[-W,5.6,0],[W,7.8,1.8],'foot');
    k.prism([[5.6,14.8],[7.4,14.8],[7.8,15.2],[7.8,15.8],[6.4,17.6],[5.6,17.9]],'x',1.1-W,W-1.1,(band,side)=>side===2 || side===3 ? 'lamp' : 'edge');
    // The frame carries on over the roof and down the back.
    slab(k,[-.6,-8,0],[.6,-7.8,17.98],'edge');
    slab(k,[-.6,-7.8,17.8],[.6,5.6,17.98],'edge');
    onFront(k,5.6,()=>mirror(s=>{
        const x=s*5.65;
        plate(k,[x-4.8,3.3],[x+4.8,24.4],.7,'door');
        if (doors==='vent') {
            for (let i=0;i<4;i++) patch(k,x-3.6,3+i*1.15,x+3.6,3.6+i*1.15,'slot',.8);
            for (let i=0;i<3;i++) patch(k,x-3.6,11.5+i*1.05,x+3.6,12+i*1.05,'slot',.8);
            flat(k,circle(8,a=>[x-s*2.7+1.7*Math.cos(a),15.2+2.1*Math.sin(a)]),'slot',.85);
        } else {
            patch(k,x-4,2.9,x+4,14.2,'pane',.8);
            for (let i=0;i<5;i++) patch(k,x-3,4+i*1.1,x-.4,4.5+i*1.1,'slot',.88);
        }
    }));
}

// A slim drink machine with rounded shoulders and a lit front.
function vendor(k,{small}) {
    const shell=[[0,0],[.5,.2],[16.6,.2],[17.5,.9],[17.9,2.2]].map(([z,i])=>oblong(7.2-i*.6,3.9-i,1.4,2).map(([x,y])=>[x,y,z]));
    k.loft(shell,(band)=>band<1 ? 'trim' : band>1 ? 'top' : 'shell');
    onFront(k,3.7,()=>{
        k.within(([x,y,z])=>[x,y+25.2,z],()=>k.lathe([[2.6,0],[2.5,up(.35)],[0,up(.4)]],'badge',{sides:5,squash:[1.35,.75]}));
        plate(k,small ? [-4,3.6] : [-5.7,2.4],small ? [4,18.4] : [5.7,22],.3,'panel');
        if (small) {
            patch(k,-2.6,2.7,-.2,8,'blue',.38);
            patch(k,.4,2.7,2.8,6,'cream',.38);
            patch(k,-2.6,8.6,2.8,10.6,'pale',.38);
        } else {
            patch(k,-5,1.9,-2,5.4,'blue',.38);
            patch(k,-1.4,1.9,5,5.4,'cream',.38);
            for (let i=0;i<3;i++) patch(k,-4.6,7+i*1.8,-.6,8.2+i*1.8,'pale',.38);
            patch(k,.8,7,4.4,11.8,'pink',.38);
        }
    });
}

// A heavy housing with a wide lamp that leans out over a ribbed waist.
function lampHousing(k,{side}) {
    const W=11.7;
    // Splayed feet, ribbed body, and a head that overhangs the front.
    k.prism([[-7.6,0],[7.6,0],[5.4,2.6],[-6.6,2.6]],'x',-W+.5,W-.5,'foot');
    slab(k,[1.2-W,-6.6,2.6],[W-1.2,3.6,10.2],'waist');
    for (let i=0;i<3;i++) slab(k,[.5-W,-7.2,3.4+i*2.2],[W-.5,4.2,4.4+i*2.2],'rib');
    k.prism([[-6.6,10],[4,10],[7.2,10.8],[4.8,16.6],[2.2,17.5],[-3.6,17.8],[-6.8,15]],'x',-W,W,'body');
    // The lamp face follows the slope between the lip and the brow.
    const face=(x,t,h)=>{ const n=Math.hypot(2.4,5.8*k.tall); return [x,7.2-2.4*t+h*5.8*k.tall/n,10.8+5.8*t+h*2.4/n/k.tall]; };
    k.within(([x,t,h])=>face(x,t,h),()=>{
        const ring=(i,h)=>[[-11.2+i,.02+i*.1],[11.2-i,.02+i*.1],[11.2-i,.98-i*.1],[-11.2+i,.98-i*.1]].map(([x,t])=>[x,t,h]);
        rim(k,[ring(0,0),ring(.1,.6),ring(1.2,.6),ring(1.4,.1)],'frame');
        k.face(ring(1.3,.12),[0,.5,-6],'glass');
        k.face([[-1.2,.3,.16],[5.2,.3,.16],[5.2,.75,.16],[-1.2,.75,.16]],[0,.5,-6],'glare');
    });
    // Two bands run over the hood and down the back.
    mirror(s=>k.prism([[-7,10.4],[-6.6,10.2],[-6.6,15],[-3.4,17.75],[-3.5,17.95],[-7,15.1]],'x',s*7.5-.6,s*7.5+.6,'rib'));
    onBack(k,-6.75,()=>{
        plate(k,[-9.6,17.8],[9.6,23.8],.3,'dark');
    });
    onFront(k,3.6,()=>plate(k,[-2.2,4.4],[2.2,16.4],1.3,'frame'));
    if (side) onSide(k,1,W,()=>flat(k,[[-6.2,16.8],[6,16.8],[6,24],[3,28],[-3.6,27]],'patch',.08));
}

// A wall of glossy keys around an oval dial. Its back and sides are plain.
const keys=['wggwww','wwgoow','rrrwow','ggywrr','ggwyyr','wggyyw','ggwwrr','wgyyrr'];
function keyWall(k) {
    slab(k,[-11.8,-5.8,0],[11.8,4.6,17.4],'back');
    slab(k,[-11.8,-5.8,17.4],[11.8,5.8,17.9],'cap');
    mirror(s=>slab(k,[s>0 ? 11 : -11.8,4.6,0],[s>0 ? 11.8 : -11,5.8,17.4],'back'));
    slab(k,[-11,4.6,0],[11,5.8,.7],'back');
    onFront(k,4.6,()=>{
        patch(k,-11,.7,11,17.4,'board',.05);
        for (let i=0;i<8;i++) for (let j=0;j<3;j++) {
            if (i<3 && j===2) continue;
            const c=keys[i][j*2], x=-10.4+j*7.05, y=25.2-i*3.35;
            plate(k,[x,y],[x+6.6,y+2.7],.75,{w:'white',g:'green',o:'amber',r:'red',y:'yellow'}[c]);
        }
        k.within(([x,y,z])=>[x+7.1,y+23.2,z],()=>k.lathe([[3.7,0],[3.6,up(.9)],[2.9,up(.9)],[2.7,up(.4)],[0,up(.4)]],b=>b<3 ? 'white' : 'dial',{sides:6,squash:[1,1.25]}));
    });
}

const dark={body:241,neck:242,hood:102,sign:159,mark:244,metal:24,glass:31,lamp:216,pipe:222};
const brown={case:243,side:45,edge:45,foot:238,lamp:249,door:243,pane:208,slot:244};
const drinks={shell:102,top:99,trim:227,badge:240,panel:230,blue:200,cream:120,pale:223,pink:113};
const lampLook={foot:58,waist:241,rib:127,body:129,frame:22,glass:36,glare:120,dark:243,patch:85};

export default [
    {
        name:'Warning pylon',placed:221,
        copies:[
            {cells:{'01F15':[0,0,0]},at:[12,8.6],yaw:FRONT,look:{...dark,sign:141,mark:163}},
            {cells:{'02F105':[0,0,0]},at:[12,8.6],yaw:FRONT},
            ...['02F104','28F74','30F177'].map(tag=>({cells:{[tag]:[0,0,0]},at:[8.6,12],yaw:SIDE})),
        ],
        look:dark,
        surface:pick({metal:'steel',glass:'glass',pipe:'chrome',sign:'paint',mark:'paint',lamp:'glass',hood:'paint'},'plastic'),
        build:pylon,
    },
    {
        name:'Control wall',placed:290,
        copies:[
            {cells:{'03F158':[0,0,0]},at:[4,12],yaw:SIDE},
            ...['03F159','05F77','11F191','33F2'].map(tag=>({cells:{[tag]:[0,0,0]},at:[12,4],yaw:FRONT,
                look:{side:233,dark:135,band:17,drawer:159,pull:158,rim:39,gauge:165,one:161,two:213,three:110}})),
        ],
        look:{side:233,dark:135,band:22,drawer:115,pull:171,rim:39,gauge:191,one:187,two:216,three:158},
        surface:pick({dark:'matte',rim:'steel',gauge:'glass',one:'glass',two:'glass',three:'glass'},'paint'),
        build:controlWall,
    },
    {
        name:'Server cabinet',placed:211,
        copies:[
            {cells:{'04F60':[0,0,0]},at:[8,12],yaw:SIDE,shape:{doors:'glass'}},
            {cells:{'19F32':[0,0,0]},at:[12,12],yaw:SIDE,shape:{doors:'glass'}},
            {cells:{'04F61':[0,0,0]},at:[12,8],yaw:FRONT,shape:{doors:'vent'},look:{...brown,side:241,door:239}},
            {cells:{'19F33':[0,0,0]},at:[12,11],yaw:FRONT,shape:{doors:'vent'},look:{...brown,side:241,door:239}},
            {cells:{'04F62':[0,0,0]},at:[12,13],yaw:BACK,shape:{doors:'vent'},look:{...brown,side:241,door:239}},
            {cells:{'19F34':[0,0,0]},at:[12,16],yaw:BACK,shape:{doors:'vent'},look:{...brown,side:241,door:239}},
            {cells:{'19F35':[0,0,0]},at:[16,12],yaw:FAR,shape:{doors:'glass'}},
        ],
        look:brown,
        surface:pick({pane:'glass',lamp:'glass',slot:'matte',foot:'steel',door:'steel'},'paint'),
        build:server,
    },
    {
        name:'Slim drink machine',placed:37,
        copies:[
            {cells:{'21F30':[0,0,0]},at:[11.4,4],yaw:FRONT,shape:{}},
            {cells:{'27F48':[0,0,0]},at:[11.4,4],yaw:FRONT,shape:{}},
            {cells:{'21F31':[0,0,0]},at:[4,11.4],yaw:SIDE,shape:{small:true}},
        ],
        look:drinks,
        surface:pick({panel:'glass',blue:'glass',cream:'glass',pale:'glass',pink:'glass',badge:'plastic'},'paint'),
        build:vendor,
    },
    {
        name:'Site lamp housing',placed:211,
        copies:[
            {cells:{'27F102':[0,0,0]},at:[12,12],yaw:FRONT,shape:{side:true}},
            {cells:{'27F105':[0,0,0]},at:[12,12],yaw:FRONT,shape:{}},
            {cells:{'22F29':[0,0,0]},at:[12,12],yaw:FRONT,shape:{}},
            {cells:{'27F104':[0,0,0]},at:[12,12],yaw:SIDE,shape:{}},
            {cells:{'22F28':[0,0,0]},at:[12,12],yaw:SIDE,shape:{}},
            {cells:{'27F103':[0,0,0]},at:[12,12],yaw:FAR,shape:{}},
            {cells:{'27F106':[0,0,0]},at:[12,12],yaw:BACK,shape:{}},
            {cells:{'22F30':[0,0,0]},at:[12,12],yaw:BACK,shape:{}},
        ],
        look:lampLook,
        surface:pick({glass:'glass',glare:'glass',frame:'steel',dark:'matte'},'paint'),
        build:lampHousing,
    },
    {
        name:'Key wall',placed:72,
        copies:[
            {cells:{'32F99':[0,0,0]},at:[6,12],yaw:SIDE},
            {cells:{'32F100':[0,0,0]},at:[6,12],yaw:FAR,look:{back:222,cap:70,board:241,white:233,green:151,red:216,yellow:159,amber:161,dial:236}},
            {cells:{'32F101':[0,0,0]},at:[12,6],yaw:BACK,look:{back:222,cap:70,board:241,white:233,green:151,red:216,yellow:159,amber:161,dial:236}},
            {cells:{'32F102':[0,0,0]},at:[12,6],yaw:FRONT},
        ],
        look:{back:98,cap:70,board:241,white:233,green:151,red:216,yellow:159,amber:161,dial:236},
        surface:pick({board:'matte',back:'paint',cap:'paint',dial:'steel'},'glaze'),
        build:keyWall,
    },
];

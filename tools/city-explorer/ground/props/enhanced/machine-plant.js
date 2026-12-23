// Larger plant and one-off machines: power core, display kiosk, floor intake,
// barrel machine, twin tower, floor units, bed scanner, exam lamp and chair.
import {slope, quad, right, on, up} from '../machines.js';
import {pick} from './surface.js';
import {circle} from './parts.js';
import {slab, onFront, onSide, onBack, patch, plate, lights, mirror, FRONT, SIDE} from './machine-parts.js';

// A stone block with blue slots, dark grilles on two sides and a ribbed crown.
function powerCore(k) {
    const ring=(r,z)=>[[-r,-r,z],[r,-r,z],[r,r,z],[-r,r,z]];
    k.loft([ring(11.6,0),ring(11.6,11.2),ring(10.8,12),ring(8.2,12.3)],'stone',{caps:false});
    k.face(ring(8.2,12.3),[0,0,9],'stone');
    for (const side of [onFront,onBack]) side(k,side===onFront ? 11.6 : -11.6,()=>{ for (let i=0;i<4;i++) patch(k,-9+i*5.4,1.4,-7.2+i*5.4,10.2,'slot',.06); });
    mirror(s=>onSide(k,s,11.6,()=>{
        patch(k,-10.8,.6,10.8,10.8,'grille',.05);
        for (let i=0;i<4;i++) plate(k,[-8.6+i*5,2],[-6.8+i*5,16.6],.3,'slot');
    }));
    slab(k,[-7.6,-7.6,12.3],[7.6,7.6,16.2],'crown');
    for (const turn of [0,90,180,270]) k.at([0,0],turn,()=>onFront(k,7.6,()=>{
        for (let i=0;i<5;i++) plate(k,[-7.4+i*3,20.4],[-5.2+i*3,26.4],.5,i%2 ? 'bar' : 'slot');
    }));
    // Broken gray fuel is heaped on the crown.
    const lump=(x,y,r,h,turn)=>k.loft([circle(5,a=>[x+r*Math.cos(a+turn),y+r*Math.sin(a+turn),16.1]),circle(5,a=>[x+r*.62*Math.cos(a+turn+.4),y+r*.62*Math.sin(a+turn+.4),h])],'fuel');
    [[-3.6,-3.4,3.9,17.5,0],[3.4,-3.8,3.6,17.2,1],[3.8,3.2,3.7,17.6,.4],[-3.4,3.8,3.6,17.3,.9],[.2,0,4.4,17.9,.2]].forEach(l=>lump(...l));
}

// A T-shaped display stand: a wall with a wing, lit windows and a brown cornice.
function displayStand(k,{flip}) {
    const m=flip ? -1 : 1, box=([a,y,z],[b,Y,Z],ink)=>slab(k,[Math.min(m*a,m*b),y,z],[Math.max(m*a,m*b),Y,Z],ink);
    const level=(z,Z,out,ink)=>{ box([-11.3-out*.4,-7.4-out*.4,z],[11.3+out*.4,-2.8+out,Z],ink); box([-7-out,-2.8,z],[-1.6+out,7+out,Z],ink); };
    level(0,2.6,.7,'base'); level(2.6,4.8,.4,'plinth'); level(4.8,12,-.2,'body'); level(12,14.8,.3,'frieze'); level(14.8,17.8,.8,'cornice');
    // The wing's broad side: a deep window with rows of goods, then a plain one on the far side.
    for (const [x,s,goods] of [[-1.8,1,['obwby','bbowr','ywbbo']],[-6.8,-1,null]]) {
        const side=s*m>0 ? right : [0,1,0];
        on(k,[m*x,0,0],side,[0,0,1],()=>{
            const [a,b]=s*m>0 ? [-6.2,2] : [-2,6.2];
            quad(k,a,8.8,b,18.8,goods ? 'dark' : 'glass',.08);
            if (goods) lights(k,[a+.4,9.2],[b-.4,18.4],goods,{o:'orange',b:'blue',w:'white',y:'cream',r:'rust'},.16,.8);
            for (let i=0;i<3;i++) k.lathe([[.55,0],[.4,up(.5)],[0,up(.5)]],'stud',{at:[a+1.2+i*2.9,21.8],sides:2});
        });
    }
    onFront(k,6.8,()=>{ const [a,b]=[-6,-2.6].map(v=>v*m).sort((p,q)=>p-q); patch(k,a,5.4,b,11.4,'orange',.08); patch(k,a+.6,6,b-.6,8.4,'dark',.14); });
    onFront(k,-3,()=>{
        for (const [a,b,ink] of [[-.6,2.4,'orange'],[4.6,10.4,'glass']]) { const [x,X]=[a*m,b*m].sort((p,q)=>p-q); patch(k,x,5.4,X,11.4,ink,.08); }
    });
    // Lamps on the ends of the cornice.
    for (const [x,y] of [[-4.3,7.6],[9.8,-2.2]]) box([x-1.6,y-.6,15.2],[x+1.6,y+.35,17],'lamp');
}

// An intake that swells out of the floor: a tray between curved fins, a
// rounded housing, a louvered slope and two low ridges trailing behind it.
function floorIntake(k) {
    const W=6.9;
    slab(k,[-W,6,0],[W,19.4,1.1],'shell');
    k.box([-W,18,.2],[W,19.6,1.6],'light',.3);
    k.prism([[7,0],[7,8.2],[5.6,9],[-4,9],[-6.5,8.2],[-13,2],[-13,0]],'x',-W,W,(band,j)=>j<0 ? 'side' : j===0 ? 'dark' : 'shell');
    slab(k,[-W,-20,0],[W,-13,.5],'dark');
    mirror(s=>k.prism([[-13,0],[-13,2.6],[-22.6,.6],[-22.6,0]],'x',Math.min(s*4.4,s*W),Math.max(s*4.4,s*W),'ridge'));
    for (const [x,X] of [[-W,-5.6],[-.4,.9],[5.6,W]]) k.prism([[6.8,1],[6.8,8.6],[9.6,8],[13,5.4],[16.4,1.6],[16.6,1]],'x',x,X,(band,j)=>j<0 ? 'side' : 'light');
    k.within(([x,t,h])=>[x,-6.5-6.5*t-h*.84,8.2-6.2*t+h*.33],()=>{
        for (let i=0;i<5;i++) slab(k,[-6.4,.04+i*.19,0],[6.4,.15+i*.19,.9],'light');
    });
    mirror(s=>onSide(k,s,W,()=>{ for (let i=0;i<4;i++) { const x=-s*(i*1.7-4.4); quad(k,x-.4,2.2,x+.4,11.4-i*.9,'dark',.08); } }));
}

// Two end plates hold a drum with a screen over a basin of blue bulbs.
function barrelMachine(k) {
    mirror(s=>{
        const [a,b]=[Math.min(s*9.6,s*11.5),Math.max(s*9.6,s*11.5)];
        // The outline has notches, so each plate is three pieces: foot, panel and horn.
        for (const line of [[[4.4,0],[5.6,0],[5.6,1.6],[4.4,3]],[[-5.6,0],[4.4,0],[4.4,12.4],[2.8,13.6],[-1.6,13.9],[-5.6,13.9]],[[-5.6,13.9],[-1.8,13.9],[-2.4,15.6],[-5,15.8],[-5.6,15]]])
            k.prism(line,'x',a,b,(band,j)=>j<0 ? 'cheek' : 'shell');
        onSide(k,s,11.5,()=>{ patch(k,-3.4,3.4,3.4,11.4,'grid',.06); patch(k,-3.4,.8,3.4,2.8,'deep',.06); });
    });
    slab(k,[-9.6,-5.4,0],[9.6,-3.6,13],'deep');
    // The drum is a rounded beam, with its screen set in the upper front.
    const beam=circle(12,a=>[.6+4.3*Math.cos(a),10.4+4.3*Math.sin(a)/k.tall]);
    k.loft([-9.6,9.6].map(x=>beam.map(([y,z])=>[x,y,z])),(band,j)=>j===2 || j===1 ? 'glow' : j===0 || j===11 ? 'light' : 'shell',{caps:false});
    k.within(([x,a,h])=>[x,.6+(4.3+h)*Math.cos(a),10.4+(4.3+h)*Math.sin(a)/k.tall],()=>{
        for (let i=0;i<6;i++) k.face([[-5+i*1.8,1.1,.08],[-3.8+i*1.8,1.1,.08],[-3.8+i*1.8,1.5,.08],[-5+i*1.8,1.5,.08]],[-4+i*1.8,1.3,-3],i%3 ? 'green' : 'deep');
    });
    slab(k,[-9.6,-3.6,5.2],[9.6,2.6,6],'shell');
    k.prism([[-3.6,0],[5,0],[5.4,.8],[5,3],[2,4],[-3.6,4]],'x',-9.6,9.6,(band,j)=>j===3 || j===4 ? 'light' : 'shell');
    for (let i=0;i<4;i++) k.lathe([[1.7,3.2],[1.4,4.4],[.7,5],[0,5.1]],'bulb',{at:[-6.9+i*4.6,2.6],sides:3});
}

// Two instrument towers joined by a lower console with a round hood.
function twinTower(k) {
    mirror(s=>{
        const [a,b]=[Math.min(s*5.4,s*11.6),Math.max(s*5.4,s*11.6)];
        k.box([a,-5.6,0],[b,5.6,12.4],'shell',.5);
        onFront(k,5.6,()=>{
            plate(k,[a+.9,12.6],[b-.9,18.4],.3,'white'); patch(k,a+1.6,9,a+3.6,10.4,'pink',.36);
            plate(k,[a+.9,6],[b-.9,11.6],.3,'deep'); patch(k,a+1.6,4.4,b-1.6,6.2,'glow',.36);
            patch(k,a+1,1.2,a+2.4,2.4,'amber',.1); patch(k,b-2.6,1.2,b-1.2,2.4,'pink',.1);
        });
    });
    slab(k,[-5.4,-5.4,0],[5.4,2.6,5.6],'deep');
    k.prism([[-5.4,5.6],[3.4,5.6],[4.2,6.6],[3.4,7.8],[-1,10],[-5.4,10]],'x',-5.4,5.4,(band,j)=>j===3 ? 'glow' : 'light');
    slope(k,[3.4,7.8],[-1,10],n=>lights(k,[-4.6,-n+.4],[4.6,n-.4],['gwgpg','pggwg'],{g:'green',w:'white',p:'pink'},.1,.7));
    onFront(k,2.6,()=>lights(k,[-4.4,1.6],[4.4,8.4],['gg g','a gp'],{g:'green',a:'amber',p:'pink'},.1,.6));
}

// A dark floor unit with paneled sides. Units join into larger platforms.
function floorUnit(k,{h}) {
    const E=11.9;
    slab(k,[-E,-E,0],[E,E,h],'side');
    k.face([[-E,-E,h+.02],[E,-E,h+.02],[E,E,h+.02],[-E,E,h+.02]],[0,0,0],'top');
    const T=h*k.tall, sides=[[[0,E,0],[1,0,0]],[[0,-E,0],[-1,0,0]],[[E,0,0],[0,-1,0]],[[-E,0,0],[0,1,0]]];
    for (const [at,U] of sides) on(k,at,U,[0,0,1],()=>{ quad(k,-10.4,1.2,10.4,T-1.2,'trim',.04); quad(k,-9.8,1.8,9.8,T-1.8,'panel',.07); });
    // A bright strip runs along the two back edges.
    slab(k,[-E,-E,h],[E,-E+.9,h+.7],'rim'); slab(k,[-E,-E+.9,h],[-E+.9,E,h+.7],'rim');
}

// The scanner is three units in a row: a control desk, a bed and a cabinet.
// Any of them can stand alone, so each closes its own ends.
function scannerSides(k,Z) {
    mirror(s=>onSide(k,s,11.4,()=>{
        for (const [y,Y] of [[.8,Z*.8-.3],[Z*.8+.3,Z*k.tall-.8]]) for (const x of [-11,.4]) { plate(k,[x,y],[x+10.6,Y],.35,'white'); quad(k,x+1,y+.7,x+9.6,Y-.7,'dark',.4); }
    }));
}
function scannerHood(k,y,h) {
    // A rounded monitor with a yellow screen that looks along the bed.
    k.prism([[y-4.6,h],[y+3.2,h],[y+4,h+1.2],[y+1,h+5.4],[y-3,h+6],[y-4.6,h+4.4]],'x',-7,4.6,'white');
    slope(k,[y+4,h+1.2],[y+1,h+5.4],n=>{ quad(k,-5.8,-n+.8,3.4,n-.8,'dark',.1); quad(k,-4.8,-n+1.6,1.4,n-1.6,'yellow',.18); });
    onSide(k,1,4.6,()=>patch(k,-y-1.8,h+1.2,-y+2,h+4.2,'dark',.08));
}
function scanner(k,{part}) {
    if (part==='bed') {
        slab(k,[-10.6,-11.9,3],[10.6,11.9,5.6],'brown');
        k.box([-11,-11.9,5.6],[11,11.9,6.8],'pad',.3);
        slab(k,[-11.4,-11.9,5.4],[11.4,-10.4,9],'white');
        for (const y of [-9.4,6.8]) mirror(s=>slab(k,[Math.min(s*6,s*9.4),y,0],[Math.max(s*6,s*9.4),y+2.6,3],'dark'));
        return;
    }
    const desk=part==='desk';
    slab(k,[-11.4,-11.9,0],[11.4,desk ? 7.6 : 11.4,7.2],'white');
    scannerSides(k,7.2);
    if (desk) {
        // Knee space between two pedestals, under a sloped keyboard.
        for (const x of [-11.4,-2.2,7]) slab(k,[x,7.6,0],[x+4.4,11.2,5.6],'white');
        onFront(k,7.6,()=>patch(k,-7,.4,7,6,'dark',.05));
        k.prism([[2.4,7.2],[2.4,9],[11.7,7],[11.7,5.8],[7.6,5.8]],'x',-11.6,11.6,'white');
        slope(k,[11.7,7],[2.4,9],n=>{ quad(k,-10.8,-n+.7,10.8,n-.6,'dark',.1); lights(k,[-10.4,-n+1],[10.4,n-.9],['ryrryrryry','rryryyrryr','yrryrryrry'],{r:'red',y:'yellow'},.18,.62); });
        scannerHood(k,-4,7.2);
        return;
    }
    onFront(k,11.4,()=>{ for (let i=0;i<5;i++) patch(k,-10+i*4.3,.7,-7.4+i*4.3,6.6,i%2 ? 'gray' : 'dark',.08); });
    scannerHood(k,2,7.2);
    k.face([[5.6,-9,7.28],[10.4,-9,7.28],[10.4,-4,7.28],[5.6,-4,7.28]],[8,-6,0],'blue');
}

// An examination lamp: a five-legged foot, a jointed arm and a tilted dish.
function examLamp(k) {
    const B=-6.8;
    for (let i=0;i<5;i++) { const a=(i+.25)*2*Math.PI/5, x=B+4.6*Math.cos(a), y=4.6*Math.sin(a); k.tube([[B,0,1.3],[x,y,.8],[x,y,.1]],[.7,.5,.5],'arm',3); }
    k.tube([[B,0,.8],[B,0,5.4]],.7,'arm',4);
    k.lathe([[0,4.8],[1.2,5.2],[1.2,6],[0,6.6]],'joint',{at:[B,0],sides:3});
    k.tube([[B,0,6],[-8.6,0,10.6]],.55,'arm',4); k.tube([[-8.6,0,10.6],[1.4,0,17]],.55,'arm',4);
    k.lathe([[0,9.9],[1,10.3],[1,11],[0,11.4]],'joint',{at:[-8.6,0],sides:3});
    k.tube([[1.4,0,17],[4,0,14.6]],.5,'arm',4);
    // The dish opens outward and down; its focusing grip sits in the middle.
    const t=28*Math.PI/180, c=Math.cos(t), s=Math.sin(t);
    k.within(([x,y,z])=>{ const w=z*k.tall; return [4.4+w*c-x*s,y,13.8+up(-w*s-x*c)]; },()=>{
        k.lathe([[0,up(-1.2)],[2.4,up(-.8)],[4.6,up(.8)],[4.8,up(2)]],'dish',{sides:5});
        k.lathe([[4.8,up(2)],[4.4,up(2.2)],[3.8,up(1.2)],[0,up(.5)]],b=>b ? 'glow' : 'arm',{sides:5});
        k.tube([[0,0,up(.6)],[0,0,up(4.6)]],.7,'grip',3);
    });
}

// A tubular treatment chair on a stepped plate, with a lamp and three hoses.
function treatmentChair(k) {
    k.box([-6.6,-6.4,0],[6.6,8.4,1],'frame',.6);
    k.face([[-5.4,-5,1.05],[5.4,-5,1.05],[5.4,7.4,1.05],[-5.4,7.4,1.05]],[0,0,0],'dark');
    slab(k,[-2.6,2.6,1],[2.6,6.8,1.6],'red');
    mirror(s=>{
        k.tube([[s*5,-4.6,1],[s*5,-4.6,13]],.7,'frame',3); k.tube([[s*5,3.8,1],[s*5,3.8,8.8]],.6,'frame',3);
        k.tube([[s*5,-4.6,5.4],[s*5,3.8,5.4]],.5,'frame',3);
        slab(k,[s*5-1,-4.4,8.8],[s*5+1,5,9.5],'pad');
    });
    k.box([-4.6,-4.4,5.6],[4.6,4.2,6.6],'pad',.4);
    for (const [z,Z] of [[7.4,9.6],[10.2,12.6]]) k.box([-4.6,-5,z],[4.6,-3.8,Z],'frame',.3);
    k.tube([[4.6,-5.4,12],[4.6,-5.4,17],[2,-4,17.4],[1.2,-3.4,16.8]],.4,'pole',3);
    k.lathe([[0,15.2],[2.2,14.9],[1.6,16],[.6,17],[0,17]],b=>b ? 'frame' : 'glow',{at:[1.2,-3.4],sides:4});
    k.tube([[-5.2,-4.4,12.6],[-7.2,-3,13.2],[-8,0,12.6],[-7.6,2.6,10],[-5.6,3.4,9.2]],.35,'hose',3);
    for (const y of [-4,-1.4,1.2]) k.tube([[5,y,4.4],[7.2,y,4.4],[8.8,y,3],[9.2,y,.2]],.75,'white',3);
}

const blues={shell:102,cheek:98,deep:105,light:98,grid:106,glow:10,green:225,bulb:9};
const stand={base:58,plinth:199,body:102,frieze:101,cornice:59,dark:243,glass:105,orange:162,blue:199,white:230,cream:120,rust:89,stud:98,lamp:120};
const scan={white:233,dark:135,yellow:159,red:216,brown:168,pad:239,gray:238,blue:7};
const one=(tag,at,yaw,rest)=>({cells:{[tag]:[0,0,0]},at,yaw,...rest});
export default [
    {
        name:'Stone power core',placed:85,copies:[one('01F92',[12,12],FRONT)],
        look:{stone:222,slot:102,bar:105,grille:78,crown:78,fuel:238},
        surface:pick({stone:'stone',fuel:'stone',grille:'matte',crown:'matte'},'paint'),build:powerCore,
    },
    {
        name:'Display stand',placed:79,
        copies:[
            one('02F128',[12,8.2],FRONT,{shape:{}}), one('03F137',[12,8.2],FRONT,{shape:{}}), one('05F70',[12,8.2],FRONT,{shape:{}}),
            one('02F129',[8.2,12],SIDE,{shape:{flip:true}}),
        ],
        look:stand,surface:pick({glass:'glass',orange:'glass',blue:'glass',white:'glass',cream:'glass',rust:'glass',lamp:'glass',dark:'matte',plinth:'paint'},'paint'),build:displayStand,
    },
    {
        name:'Floor intake',placed:44,
        copies:[
            {cells:{'02F93':[0,0,0],'02F92':[0,1,0]},at:[8.4,24],yaw:FRONT},
            {cells:{'05F172':[0,0,0],'05F171':[0,1,0]},at:[8.4,24],yaw:FRONT},
        ],
        look:{shell:24,light:221,side:24,dark:241,ridge:31},surface:pick({dark:'matte'},'steel'),build:floorIntake,
    },
    {
        name:'Blue barrel machine',placed:190,
        copies:[one('04F85',[12,12],FRONT),one('27F49',[12,12],FRONT),one('21F29',[6,12],SIDE,{look:{...blues,shell:227,glow:99}})],
        look:blues,surface:pick({glow:'glass',green:'glass',bulb:'glass',deep:'plastic'},'paint'),build:barrelMachine,
    },
    {
        name:'Twin instrument tower',placed:25,
        copies:[one('04F83',[6,12],SIDE),one('04F84',[12,6],FRONT)],
        look:{shell:99,white:223,pink:187,deep:227,glow:98,amber:158,green:103,light:98},
        surface:pick({white:'glass',pink:'glass',glow:'glass',amber:'glass',green:'glass'},'paint'),build:twinTower,
    },
    {
        name:'Dark floor unit',placed:205,
        copies:[one('28F154',[12,12],FRONT,{shape:{h:4.6}}),one('28F155',[12,12],FRONT,{shape:{h:10.6}})],
        look:{side:167,top:241,trim:119,panel:66,rim:233},surface:pick({top:'stone',rim:'steel'},'paint'),build:floorUnit,
    },
    {
        name:'Bed scanner',placed:121,
        copies:[
            ...['03F170','05F47'].map(t=>one(t,[12,12],FRONT,{shape:{part:'desk'}})),
            ...['03F171','05F48'].map(t=>one(t,[12,12],FRONT,{shape:{part:'bed'}})),
            ...['03F172','05F49'].map(t=>one(t,[12,12],FRONT,{shape:{part:'cabinet'}})),
        ],
        look:scan,surface:pick({dark:'matte',yellow:'glass',red:'glass',blue:'glass',pad:'fabric'},'paint'),build:scanner,
    },
    {
        name:'Exam lamp',placed:22,copies:[one('02F132',[9.4,9.8],-57)],
        look:{arm:99,joint:231,dish:232,glow:230,grip:162},surface:pick({arm:'steel',joint:'chrome',glow:'glass',grip:'plastic'},'paint'),build:examLamp,
    },
    {
        name:'Treatment chair',placed:1,copies:[one('03F210',[11,9],FRONT)],
        look:{frame:102,dark:243,red:216,pad:164,pole:128,hose:114,white:221,glow:120},
        surface:pick({pad:'leather',dark:'matte',glow:'glass',hose:'plastic',red:'plastic'},'steel'),build:treatmentChair,
    },
];

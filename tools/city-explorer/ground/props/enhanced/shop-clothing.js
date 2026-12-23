// Fittings of the clothes shop: a carousel of garments, arched shelves and a
// curved cash desk. The garment and the shelf sides facing away are guesses.
import {circle} from './parts.js';
import {blob} from './shop-goods.js';

// A strip that caps the edge of an upright panel, following [out, up]
// round the panel's middle.
const lip=(k,path,middle,at,w,ink)=>{
    for (let i=1;i<path.length;i++) {
        const [[a,p],[b,q]]=[path[i-1],path[i]], size=Math.hypot(b-a,(q-p)*k.tall);
        const out=(b-a)*(p-middle[1])*k.tall>(q-p)*k.tall*(a-middle[0]) ? .35 : -.35, n=[-(q-p)*k.tall/size*out,(b-a)/size*out/k.tall];
        const ring=[[a,p],[b,q],[b+n[0],q+n[1]],[a+n[0],p+n[1]]], side=s=>ring.map(([u,z])=>at(u,s*w,z)), [l,r]=[side(-1),side(1)];
        const inside=at((a+b)/2-n[0],0,(p+q)/2-n[1]);
        k.face([l[2],l[3],r[3],r[2]],inside,ink);
        k.face([l[0],l[1],r[1],r[0]],at((a+b)/2+n[0],0,(p+q)/2+n[1]),ink);
        k.face(l,at((a+b)/2,0,(p+q)/2),ink);
        k.face(r,at((a+b)/2,0,(p+q)/2),ink);
    }
};

// Four fins on a round base, with a garment on a rail in each bay. The first
// garment hangs toward the camera, the rest follow to the right.
function carousel(k,{long}) {
    k.loft([[11,0],[11.1,.4],[10.5,.8]].map(([r,z])=>circle(24,a=>[r*Math.cos(a),r*Math.sin(a),z])),(band,j)=>band && j>=0 ? 'edge' : 'base');
    k.lathe([[1,.8],[1,17],[1.4,17.3],[0,17.85]],'web',{sides:2});
    const arch=[[9.6,.8],[9.6,12.8],[8.4,14.8],[5,16.4],[1,17]];
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        k.prism([[.9,.8],...arch],'y',-.4,.4,'web');
        lip(k,arch,[1,6],(u,v,z)=>[u,v,z],.75,'lip');
    });
    for (let i=0;i<4;i++) k.at([0,0],45-i*90,()=>{
        const wear='wear'+i, hem=long[i] ? 1.8 : 4.9, trim='trim'+i;
        k.tube([[1,0,14.1],[7.6,0,14.1]],.15,'lip',3);
        // Shoulders, a waist and a hem with soft folds, turned to face outward.
        const rows=[[14.4,.6,1.2],[13.4,1.6,3.8],[11.8,2,4.4],[8.2,1.8,3.8],[hem,2.7,4.8]];
        k.loft(rows.map(([z,d,w],n)=>circle(12,(a,j)=>{ const f=n>3 && j%2 ? .84 : 1; return [7.6+d*f*Math.cos(a),w*f*Math.sin(a),z]; })),wear);
        if (!long[i]) for (const s of [-1,1]) k.tube([[7.6,s*3.4,13],[8.2,s*5,10],[9.3,s*4.4,6.2]],[1.3,1.2,1],wear,3);
        // An open front with a lining, and a collar.
        const open=[[13.4,9.25,.6],[11.8,9.7,.8],[8.2,9.45,.6],[hem+.2,10.2,1.1]];
        for (let n=1;n<4;n++) { const [[z,x,w],[Z,X,W]]=[open[n-1],open[n]]; k.face([[x,-w,z],[x,w,z],[X,W,Z],[X,-W,Z]],[7.6,0,(z+Z)/2],trim); }
        for (const s of [-1,1]) k.sheet([[8.3,s*.5,14.3],[9.9,s*1,12.4],[9.6,s*2.3,13.1],[8.1,s*2,14.1]],trim);
    });
}

// Open shelves between two arched sides, with helmets, gloves and shoes. The
// front faces +y.
function shelves(k) {
    const w=11.4, side=[[-9,0],[9,0],[9,12.6],[8,14.4],[5.4,16.2],[1.6,17.2],[-2.4,17],[-6,16],[-9,14.6]];
    for (const s of [-1,1]) {
        const x=s*w;
        k.prism(side,'x',Math.min(x,x-s*1),Math.max(x,x-s*1),'side');
        lip(k,side.slice(1),[0,7],(u,v,z)=>[x-s*.5+v,u,z],.8,'lip');
    }
    k.prism([[1-w,-9],[w-1,-9],[w-1,-8.4],[1-w,-8.4]],'z',.4,14.2,'back');
    for (const [z,y] of [[.8,8.4],[6,7],[11.2,5.4]]) {
        k.prism([[1-w,-8.4],[w-1,-8.4],[w-1,y],[1-w,y]],'z',z,z+.5,'shelf');
        k.prism([[1-w,y],[w-1,y],[w-1,y+.4],[1-w,y+.4]],'z',z-.15,z+.6,'edge');
    }
    // Two helmets with visors.
    for (const [x,y,ink,yaw] of [[-5,-.6,'helmetA',15],[5,.4,'helmetB',-10]]) k.at([x,y,11.75],yaw,()=>{
        k.loft([[0,3.6],[1.4,4.3],[3,4],[4.4,2.7],[5.1,.6]].map(([z,r])=>circle(10,a=>[r*.94*Math.cos(a),r*Math.sin(a),z])),ink);
        const visor=j=>{ const a=(35+j*110/6)*Math.PI/180; return (r,z)=>[r*.94*Math.cos(a),r*Math.sin(a),z]; };
        for (let j=0;j<6;j++) { const [p,q]=[visor(j),visor(j+1)]; k.sheet([p(4.35,.9),q(4.35,.9),q(4.45,2.5),p(4.45,2.5)],'visor'); }
    });
    // A padded pair of gloves, then two pairs of shoes.
    for (const s of [-1,1]) k.at([s*2.8-1.6,1.6,6.5],s*12,()=>{
        blob(k,[0,0,1.1],[2.1,2.9,1.15],'glove',7,4);
        blob(k,[s*1.9,.6,.8],[.8,1.4,.75],'glove',6,3);
        k.lathe([[1.5,.15],[1.7,.7],[1.4,1.9],[0,1.7]],'cuff',{at:[0,-2.6],sides:2});
    });
    for (const [x,z,ink] of [[-5.4,1.3,'shoe'],[4.8,1.3,'shoe']]) for (const s of [-1,1]) k.at([x+s*1.4,1.6,z],s*4,()=>{
        k.loft([[-2.7,.8,1.9],[-1.2,1,2.1],[.8,1.1,1.2],[2.4,1,.85],[3.1,.5,.5]].map(([y,r,h])=>[[-r,y,0],[r,y,0],[r,y,h*.55],[r*.55,y,h],[-r*.55,y,h],[-r,y,h*.55]]),ink);
        k.prism([[-1.05,-2.8],[1.05,-2.8],[1.05,2.6],[-1.05,2.6]],'z',-.05,.25,'sole');
    });
}

// A desk that sweeps out to one side. Its open end holds folded stock.
function desk(k) {
    const front=[[-11.6,-5.6],[-9.4,-2.4],[-6.4,.1],[-2.6,2.2],[1.8,3.8],[6.4,4.8],[11.4,5.2]], rear=[[11.4,-3.6],[4,-4.6],[-4,-5.4]];
    const ring=(z,e)=>[...front.map(([x,y],i)=>[x+(i ? 0 : e),y-e*(i ? 1 : .4),z]),...rear.map(([x,y])=>[x,y+e*.5,z])];
    k.loft([ring(0,1.5),ring(1,1.1),ring(4,.5),ring(7.6,.15),ring(9.3,.3)],(band,j)=>j===6 ? 'dark' : j>6 ? 'back' : ['kick','low','front','front'][band] ?? 'front',{caps:false});
    k.loft([ring(9.2,.2),ring(9.35,-.15),ring(9.9,-.15),ring(10.1,.2)],'top');
    for (const [y,Y] of [[-3.6,-3.1],[3.9,4.5]]) k.prism([[11,y],[11.7,y],[11.7,Y],[11,Y]],'z',.2,9.3,'post');
    for (const z of [.4,3.4,6.4]) k.prism([[11,-3.1],[11.7,-3.1],[11.7,3.9],[11,3.9]],'z',z,z+.35,'post');
    for (const [y,z,ink,n] of [[-1.6,.8,'foldA',4],[1.9,.8,'foldB',3],[-1.5,3.8,'foldB',3],[1.9,3.8,'foldA',4],[-1.6,6.8,'foldA',3],[1.8,6.8,'foldB',4]])
        for (let i=0;i<n;i++) k.prism([[11,y-1.35],[11.6,y-1.35],[11.6,y+1.35],[11,y+1.35]],'z',z+i*.5,z+i*.5+.42,i%2 ? ink : 'cloth');
}

const at=(tag,spot,more)=>({cells:{[tag]:[0,0,0]},at:spot,...more});
const rack={base:102,edge:98,web:105,lip:231};
const worn=(tag,wear,trim,long=[0,0,0,0])=>at(tag,[11.7,11.7],{shape:{long},look:{...rack,...Object.fromEntries([...wear.map((ink,i)=>['wear'+i,ink]),...trim.map((ink,i)=>['trim'+i,ink])])}});
const shelf={side:102,lip:231,back:105,shelf:158,edge:114,visor:98,glove:140,cuff:158,sole:230};
const sport=(tag,spot,yaw,look)=>at(tag,spot,{yaw,look:{...shelf,...look}});
const teal={helmetA:224,helmetB:159,shoe:216}, cobalt={helmetA:199,helmetB:158,shoe:186};

export default [
    {
        name:'Clothes carousel',
        placed:48,
        copies:[
            worn('12F126',[207,207,207,207],[59,216,90,59]),
            worn('12F127',[243,243,243,243],[94,118,90,94]),
            worn('12F128',[84,84,84,84],[121,152,90,121]),
            worn('12F129',[70,135,207,137],[205,94,59,94],[1,1,0,1]),
            worn('12F130',[94,135,207,70],[158,66,59,118],[1,1,0,1]),
        ],
        surface:key=>key==='web' || key==='base' ? 'paint' : key==='lip' || key==='edge' ? 'chrome' : 'fabric',
        build:carousel,
    },
    {
        name:'Arched shop shelves',
        placed:43,
        copies:[sport('12F132',[12,9.6],0,cobalt),sport('12F133',[12,9.6],0,teal),sport('12F131',[9.6,12],-90,cobalt),sport('12F134',[9.6,12],-90,teal)],
        surface:key=>({lip:'chrome',visor:'glass',helmetA:'glaze',helmetB:'glaze',shelf:'paint',edge:'wood',glove:'leather',cuff:'fabric',shoe:'leather'})[key] ?? 'paint',
        build:shelves,
    },
    {
        name:'Curved shop desk',
        placed:3,
        copies:[at('12F135',[12,7.6])],
        look:{top:232,front:99,low:102,kick:105,back:102,dark:135,post:118,foldA:236,foldB:119,cloth:230},
        surface:key=>key==='top' ? 'glaze' : key==='post' ? 'wood' : key==='dark' ? 'matte' : /fold|cloth/.test(key) ? 'fabric' : 'paint',
        build:desk,
    },
];

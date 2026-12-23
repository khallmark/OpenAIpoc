// White side chairs, gilt dining chairs, park benches and coat stands.
import {tall} from '../shapes.js';

// A superellipse: power 1 is round, small powers approach a rectangle.
export const ring=(n,a,b,power=1)=>Array.from({length:n},(_,i)=>{
    const t=(i+.5)*2*Math.PI/n;
    return [Math.cos(t),Math.sin(t)].map((v,j)=>[a,b][j]*Math.sign(v)*Math.abs(v)**power);
});
// Repeating the first ring closes a loop, so it needs no caps.
export const hoop=(k,rings,ink)=>k.loft([...rings,rings[0]],ink,{caps:false});
const sides=[-1,1];

function sideChair(k,back='panel') {
    // One rolled section makes the molded seat rim and the soft pad.
    const rim=ring(16,5.6,5.2,.38), seat=(size,z)=>rim.map(([x,y])=>[x*size,y*size+.1,z-.018*y*size]);
    k.loft([seat(.9,4.5),seat(1,4.85),seat(1,5.35),seat(.91,5.6),
        seat(.9,5.95),seat(.82,6.25),seat(.58,6.4)],band=>band<3 ? 'frame' : 'seat');

    // The back leans, and its middle is dished away from the sitter.
    const lean=(x,y,z)=>[x,y-4.7-(z-5)*.2-.7*(1-x*x/32),z];
    const low=5.3, high=12.4;
    if (back==='panel') {
        // Upright sections drop toward the ends to round the top corners.
        const columns=[[5.65,1.25,.3],[5.4,.6,.5],[4.8,.15,.58],[3.4,0,.58],[1.2,0,.58]];
        const all=[...columns.map(([x,...c])=>[-x,...c]),...columns.reverse()];
        k.loft(all.map(([x,drop,t])=>{
            const top=high-drop, foot=low+drop*.3;
            return [[-t,foot+.3],[-t,top-.42],[-t*.5,top-.08],[t*.5,top-.08],[t,top-.42],[t,foot+.3],[t*.5,foot],[-t*.5,foot]]
                .map(([y,z])=>lean(x,y,z));
        }),'frame');
    } else {
        // Four rails with the same outer corners surround the opening.
        const middle=(low+high)/2, half=(high-low)/2;
        hoop(k,ring(20,1,1,.33).map(([x,z])=>
            [[1,0],[.94,.58],[.78,.58],[.72,0],[.78,-.58],[.94,-.58]]
                .map(([s,y])=>lean(x*5.65*s,y,middle+z*half*s))),'frame');
    }

    for (const s of sides) {
        const leg=(path,radius)=>k.tube(path.map(([x,y,z])=>[s*x,y,z]),radius,'frame',7);
        leg([[4.3,3.8,4.95],[4.85,4.4,3.4],[5.5,5.4,0]],[.95,.85,.52]);
        leg([[4.8,-5.35,7],[4.85,-4.75,5],[5.05,-5.1,3.4],[5.7,-6.5,0]],[.4,.92,.85,.52]);
        // The short arms are cantilevered from the edges of the back.
        k.loft([[5.15,-5.7,8.12,.5,.7],[5.95,-3.8,8.12,.82,.42],[6.05,-.6,7.75,.95,.36],
            [6.05,.35,7.6,.8,.32],[6.05,.75,7.52,.4,.18]].map(([x,y,z,wide,thick])=>
            ring(8,wide,thick,.6).map(([u,v])=>[s*(x+u),y,z+v])),'frame');
    }
}

const gold=169, shade=114, bright=159;
function giltChair(k) {
    const rim=ring(16,4.9,4.6,.72), seat=(size,z)=>rim.map(([x,y])=>[x*size,y*size+.2,z]);
    k.loft([seat(.9,5.3),seat(1.02,5.65),seat(.97,6.2),seat(.93,6.75),seat(.74,7.25),seat(.4,7.42)],
        band=>[shade,bright,9,9,8][band]);

    k.within(([x,y,z])=>[x,y-4.1-(z-6)*.17,z],()=>{
        const oval=ring(16,1,1), middle=11, wide=3.95, high=5.15/tall;
        const at=(size,y)=>oval.map(([u,v])=>[u*(wide+size),y,middle+v*(high+size/tall)]);
        // Follow the oval with one round section.
        hoop(k,oval.map(([u,v])=>ring(6,.58,.62).map(([r,y])=>[u*(wide+r),y,middle+v*(high+r/tall)])),
            (i,j)=>[gold,bright,shade,shade,shade,gold][j]);
        k.loft([at(-1.7,-.6),at(-.35,-.3),at(-.35,.35),at(-1.4,.8)],
            (band,j)=>j<0 && band ? 8 : [100,100,9][band]);
        for (const s of sides) {
            k.tube([[s*3.1,0,5.6],[s*2.5,.1,6.9],[s*2.75,0,8.5]],[.6,.42,.5],gold,5);
            // The crest is two scrolls around a palmette.
            k.tube([[0,.1,14.35],[s*1,.15,14.75],[s*1.9,.1,14.25],[s*2.4,.05,13.65]],[.3,.45,.36,.2],bright,4);
        }
        k.ball([0,.1,14.75],[.62,.55,.6],gold,{sides:6,rows:3});
    });

    for (const x of sides) for (const y of sides) {
        // The knee swells outward, the ankle turns in and the toe kicks out.
        const path=[[3.6,5.9,.75],[4.4,5.35,.9],[4.65,4.3,.76],[4.2,2.4,.48],[3.9,1.1,.38],[4.5,.28,.5],[5,.2,.3]];
        k.tube(path.map(([r,z])=>[x*r,y*r*.96+.2,z]),path.map(p=>p[2]),gold,5);
    }
}

// Two of them put away seat to seat. The upper one is turned over about the
// middle of the cushions and leans, so its crest hangs just clear of the floor.
function giltStack(k) {
    giltChair(k);
    const c=Math.cos(176*Math.PI/180), s=Math.sin(176*Math.PI/180), ahead=1, middle=7.56;
    k.within(([x,y,z])=>{
        const u=y-ahead, v=(z-middle)*tall;
        return [x,ahead+c*u+s*v,middle+(c*v-s*u)/tall];
    },()=>{
        giltChair(k);
        // Turned up, the seat shows the cloth panel under its frame.
        k.loft([5.26,5.3].map(z=>ring(16,3.5,3.3,.72).map(([x,y])=>[x,y+.2,z])),101);
    });
}

// Mitered inset of a [y,z] outline that runs counterclockwise.
export function inset(outline,by) {
    const p=outline.map(([y,z])=>[y,z*tall]), n=p.length;
    const normal=(a,b)=>{ const u=b[0]-a[0], v=b[1]-a[1], d=Math.hypot(u,v); return [-v/d,u/d]; };
    return p.map((q,i)=>{
        const a=normal(p[(i+n-1)%n],q), b=normal(q,p[(i+1)%n]), s=by/(1+a[0]*b[0]+a[1]*b[1]);
        return [q[0]+s*(a[0]+b[0]),(q[1]+s*(a[1]+b[1]))/tall];
    });
}

function bench(k) {
    // The end is an L, so orient its faces from the corner that sees them
    // all. The outer faces butt against the next cell. The hair of slack
    // keeps rounding in a turned copy from crossing the edge.
    const end=[[-5.9,0],[5.2,0],[5.9,.5],[5.9,5.6],[5.5,6.35],[4.7,6.7],[-2.6,6.7],[-3.3,7.1],
        [-4,11.2],[-4.4,11.7],[-5.4,11.7],[-5.9,11.3]];
    const cell=11.99999, small=inset(end,.4), heart=[-4.6,4];
    for (const s of sides) {
        const at=(outline,x)=>outline.map(([y,z])=>[s*x,y,z]);
        const rings=[at(small,cell),at(end,11.6),at(end,10.2),at(small,9.8)], inside=[s*10.9,...heart];
        for (let i=1;i<4;i++) end.forEach((_,j)=>{
            const n=(j+1)%end.length;
            k.face([rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]],inside,i===2 ? 22 : 20);
        });
        for (const [r,x] of [[rings[0],cell],[rings[3],9.8]]) r.forEach((p,j)=>
            k.face([p,r[(j+1)%r.length],[s*x,...heart]],inside,22));
    }
    // Slat ends are buried in the stone.
    const slat=(y,z,angle,wide,ink)=>{
        const c=Math.cos(angle), s=Math.sin(angle), t=.42, w=wide/2;
        const outline=[[-w,-t*.4],[-w+.3,-t],[w-.3,-t],[w,-t*.4],[w,t*.4],[w-.3,t],[-w+.3,t],[-w,t*.4]];
        k.loft([-10.2,10.2].map(x=>outline.map(([u,v])=>[x,y+u*c-v*s,z+(u*s+v*c)/tall])),ink,{caps:false});
    };
    [[4.75,5],[2.9,5.12],[1.05,5.06],[-.8,4.96],[-2.65,4.86]].forEach(([y,z],i)=>
        slat(y,z,i ? .05 : -.18,1.6,i%2 ? 174 : 117));
    for (let i=0;i<5;i++) slat(-3.75-i*.2,6.2+i*1.16,Math.PI/2+.105,1.6,i%2 ? 174 : 117);
    // Battens carry the slats at midspan.
    k.box([-.5,-3.6,4.15],[.5,5.1,4.72],118);
    k.prism([[-4.5,4.2],[-3.6,4.2],[-4.15,5.6],[-5.05,11.3],[-5.35,11.3]],'x',-.5,.5,118);
    k.box([-10,.4,3.5],[10,1.2,4.2],118);
}

function coatStand(k) {
    k.lathe([[0,2.1],[1.15,2.6],[1.15,4],[.75,4.5],[.62,8.5],[.95,8.8],[.95,9.5],[.6,9.8],
        [.55,13],[.95,13.4],[.95,14.2],[.5,14.7],[.65,15.2],[0,15.7]],band=>[1,5,9].includes(band) ? 118 : 116,{sides:8});
    const arms=(count,turn,path,radius,ink,sides)=>{
        for (let i=0;i<count;i++) {
            const a=(i+turn)*2*Math.PI/count, c=Math.cos(a), s=Math.sin(a);
            k.tube(path.map(([r,z])=>[r*c,r*s,z]),radius,ink,sides);
        }
    };
    arms(4,0,[[.7,3.7],[2.2,3.2],[4.3,1.4],[5.6,.45],[6.6,.32]],[.62,.66,.6,.55,.42],116,5);
    // Each hook dips from the post, fans outward and curls over at the tip.
    arms(6,.25,[[.7,13.6],[2.2,13.8],[4.2,15.4],[5.4,16.9],[6.4,17.1]],[.52,.5,.45,.42,.45],116,5);
    arms(4,0,[[.6,9.15],[4.6,9.15]],.34,118,4);
    hoop(k,ring(14,1,1).map(([u,v])=>[[4.25,9.15],[4.65,8.82],[5.05,9.15],[4.65,9.48]].map(([r,z])=>[u*r,v*r,z])),116);
}

const black={frame:234,seat:135}, olive={frame:234,seat:78}, brown={frame:234,seat:168}, ivory={frame:121,seat:77};

const sized=(n,make)=>(k,shape)=>k.within(p=>p.map(v=>v*n),()=>make(k,shape));
// Benches fill the cell along the row, so only their depth follows the art.
export default [{name:'White side chair',build:sized(.92,sideChair),tags:{
    '01F160':{at:[9.5,7.5],yaw:105,look:black},'01F161':{at:[11,13],yaw:300,look:black},
    '01F178':{at:[8.9,11.1],yaw:0,look:black},'01F179':{at:[8.5,8],yaw:195,look:black},
    '06F92':{at:[9.5,7.5],yaw:105,look:black},'06F93':{at:[11,13],yaw:300,look:black},
    '06F94':{at:[8.9,11.1],yaw:0,look:black},'06F95':{at:[8.5,8],yaw:195,look:black},
    '04F78':{at:[8.9,11.1],yaw:0,look:olive},'04F79':{at:[8.5,8],yaw:195,look:olive},
    '07F121':{at:[8.9,11.1],yaw:0,look:brown},'07F122':{at:[8.5,8],yaw:195,look:brown},
    '10F142':{at:[12.9,15.1],yaw:0,look:black},'10F143':{at:[12.5,12],yaw:195,look:black},
    '28F98':{at:[8.9,11.1],yaw:0,look:ivory},'28F99':{at:[8.5,8],yaw:195,look:ivory},
    '30F82':{shape:'open',at:[8.9,11.1],yaw:0,look:black},
}},{name:'Gilt dining chair',build:sized(.93,(k,shape)=>(shape==='stack' ? giltStack : giltChair)(k)),tags:{
    // 15F188, 15F189 and 50F127 reach over the edge of their tile, up to the table they face.
    '15F188':{at:[12,19.75],yaw:0},'15F189':{at:[19.75,14.5],yaw:270},'15F190':{at:[6.5,12.25],yaw:90},
    '15F191':{at:[11.25,6.5],yaw:180},'15F192':{shape:'stack',at:[12.5,14.75],yaw:225},'15F193':{at:[14,14.75],yaw:315},
    '15F194':{at:[14.5,15.5],yaw:45},'15F195':{at:[12.75,11.5],yaw:165},'50F127':{at:[13,19.75],yaw:0},
    '50F129':{at:[10,14.75],yaw:90},'50F130':{at:[14.25,9.5],yaw:180},
}},{name:'Park bench',build:bench,tags:{
    '02F13':{at:[12,18],yaw:0},'02F14':{at:[12,18],yaw:180},'02F15':{at:[16,12],yaw:90},'02F16':{at:[16,12],yaw:270},
    '04F18':{at:[12,10],yaw:0},'04F19':{at:[12,10],yaw:180},'04F20':{at:[8,12],yaw:90},'04F21':{at:[8,12],yaw:270},
}},{name:'Coat stand',build:coatStand,tags:{
    '06F4':{at:[17,17],yaw:45},'07F26':{at:[16,16],yaw:45},'36F3':{at:[15,15],yaw:45},
}}];

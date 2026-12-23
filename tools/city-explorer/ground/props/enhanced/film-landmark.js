// A model landmark on green grid boards: a glazed hall, a stone block with a white
// roof, and a domed tower with a monster climbing it. Most sets on the maps have only
// the foot of the tower, and some lack a row, so each building stands on its own tiles.
import {clip} from '../../shapes.js';
import {limb} from './parts.js';

// Tile corners in the whole set, or null for a bare board. The dome belongs over the
// tower's foot and the monster beside it.
const tiles={'50F140':[2,2,0],'50F141':[1,2,0],'50F142':[2,1,0],'50F143':[0,1,0],'50F144':null,'50F147':null,'50F148':null};
const dome=[0,1,1], monster=[-1,1,1];

// The buildings stand at an angle: `along` follows their fronts and `back` leads into them.
const along=[.52,-.854], back=[-.854,-.52];
const from=(p,a,b)=>[p[0]+along[0]*a+back[0]*b,p[1]+along[1]*a+back[1]*b];
// Front corner, width and depth.
const hall=[[42,71.6],19,14], block=[[59.4,52],24,13.4], tower=[[14.9,47.6],17,16.9];

// The board lies just over the floor, whose surface is 2 units up.
function board(k) {
    k.face([[0,0,2.2],[24,0,2.2],[24,24,2.2],[0,24,2.2]],[12,12,0],'board');
    for (let i=0;i<3;i++) {
        const a=i*12, r=.45, [u,U]=[Math.max(0,a-r),Math.min(24,a+r)];
        k.face([[u,0,2.3],[U,0,2.3],[U,24,2.3],[u,24,2.3]],[12,12,0],'line');
        k.face([[0,u,2.31],[24,u,2.31],[24,U,2.31],[0,U,2.31]],[12,12,0],'line');
    }
}

function landmark(k,tile) {
    if (!tile || !tile[2]) board(k);
    if (!tile) return;
    const [X,Y,up]=[tile[0]*24,tile[1]*24,tile[2]*20];
    const keep=points=>[[0,X,1],[0,X+24,-1],[1,Y,1],[1,Y+24,-1]].reduce((p,[axis,limit,sign])=>p.length ? clip(p,axis,limit,sign) : p,points);
    const local=([x,y,z])=>[x-X,y-Y,z-up];
    // An upright block, `out` wider than its building on every side. Its walls stop at the
    // tile edge, where the next tile carries them on.
    const solid=([p,w,d],out,z,Z,ink)=>{
        const plan=[from(p,-out,-out),from(p,w+out,-out),from(p,w+out,d+out),from(p,-out,d+out)], middle=[...from(p,w/2,d/2),(z+Z)/2];
        plan.forEach((a,i)=>{
            const b=plan[(i+1)%4], wall=keep([[...a,z],[...b,z],[...b,Z],[...a,Z]]);
            if (wall.length>2) k.face(wall.map(local),local(middle),ink);
        });
        const lid=keep(plan);
        if (lid.length<3) return;
        k.face(lid.map(q=>local([...q,Z])),local(middle),ink);
        if (out>0) k.face(lid.map(q=>local([...q,z])),local(middle),ink);
    };
    // The four walls of a building, front first, as places along each wall and out from it.
    const walls=([p,w,d])=>[[w,(u,o)=>from(p,u,-o)],[d,(u,o)=>from(p,-o,u)],[w,(u,o)=>from(p,u,d+o)],[d,(u,o)=>from(p,w+o,u)]];
    // A flat outline of [place, height] points on a wall.
    const patch=(at,points,ink,o=.08)=>{
        const p=keep(points.map(([u,z])=>[...at(u,o),z]));
        if (p.length>2) k.face(p.map(local),local([...at(points[0][0],-3),points[0][1]+.5]),ink);
    };
    const pane=(at,u,z,U,Z,ink,o)=>patch(at,[[u,z],[U,z],[U,Z],[u,Z]],ink,o);
    const roof=([p,w,d],z)=>{
        solid([p,w,d],.6,z,z+.5,'white');
        for (const [a,b,c,e] of [[-.6,-.6,w+.6,.5],[-.6,d-.5,w+.6,d+.6],[-.6,.5,.5,d-.5],[w-.5,.5,w+.6,d-.5]]) solid([from(p,a,b),c-a,e-b],0,z+.5,z+1.2,'white');
    };

    if (!up) {
        // The hall: an arched window between black doors, and blue glass down the sides.
        solid(hall,0,1.8,12.4,'stone');
        roof(hall,12.4);
        const [front,left,rear,right]=walls(hall).map(([,at])=>at);
        patch(front,[[3.4,2],...Array.from({length:13},(_,i)=>{ const a=Math.PI*(1-i/12); return [9.5+6.1*Math.cos(a),6.6+4.6*Math.sin(a)]; }),[15.6,2]],'glass');
        for (const u of [6.4,9.4,12.4]) pane(front,u,2,u+.25,10.6-Math.abs(u-9.4)*.25,'trim',.14);
        pane(front,3.6,6.4,15.4,6.65,'trim',.14);
        for (const u of [1.1,16.2]) pane(front,u,2,u+1.7,6.8,'black');
        for (const at of [left,right]) for (let i=0;i<4;i++) pane(at,1+i*3.2,2.6,3.4+i*3.2,10.8,i%2 ? 'pane' : 'glass');
        for (const u of [3,8,13]) pane(rear,u,3,u+2.4,9.6,'pane');
        // The stone block: three rows of windows, a green cornice and a set-back top floor.
        const [p,w,d]=block, top=[from(p,.9,.9),w-1.8,d-1.8];
        solid(block,0,1.8,14.4,'stone');
        solid(block,.4,14.4,15.1,'copper');
        solid(top,0,15.1,18.1,'trim');
        roof(top,18.1);
        for (const [wide,at] of walls(block)) for (let i=0,n=Math.round(wide/4),step=wide/n;i<n;i++) {
            const u=step*(i+.5)-.8;
            for (const z of [2.8,6.7,10.6]) {
                pane(at,u,z,u+1.6,z+2.5,'glass');
                pane(at,u-.2,z-.35,u+1.8,z,'trim',.14);
            }
            if (i) pane(at,step*i-.25,1.9,step*i+.25,14.3,'trim');
        }
        for (const [wide,at] of walls(top)) for (let i=0,n=Math.round(wide/2.2);i<n;i++)
            pane(at,wide/n*(i+.2),15.4,wide/n*(i+.8),17.8,i%2 ? 'glass' : 'white');
        solid(tower,0,1.8,19.99,'pale');
        for (const [,at] of walls(tower)) for (const u of [2.3,7.3,12.3]) pane(at,u,11,u+2.4,18,'pane');
        return;
    }

    // A stone balcony grows out of the corner of the tower. It spans both tiles.
    const ledge=(x,X)=>{
        k.box([x,10,11.3],[X,20.6,12.4],'sand');
        k.loft([[4.5,.2],[8,.6],[11.3,1]].map(([z,f])=>[[X-(X-x)*f,15.3-4.6*f],[X,15.3-4.6*f],[X,15.3+4.6*f],[X-(X-x)*f,15.3+4.6*f]].map(p=>[...p,z])),'pale');
    };
    if (tile[0]===0) {
        solid(tower,0,20,31.4,'pale');
        for (const [,at] of walls(tower)) for (const u of [1.8,9.2]) {
            for (let i=0;i<3;i++) pane(at,u+i*2.1,21.8,u+1.7+i*2.1,29.8,'pane');
            pane(at,u-.3,21.2,u+6.2,21.7,'trim',.14);
        }
        solid(tower,.15,31.4,32.4,'sand');
        k.box([.05,10,11.3],[4,20.6,12.4],'sand');
        k.lathe([[8.1,12.4],[8.1,13.1],[7.6,13.3],[7.6,14],[7.3,15.2],[6.2,16.7],[4.5,17.8],[2.3,18.4],[.9,18.6],[.9,19.1],[.2,19.3],[0,19.9]],
            b=>b<2 ? 'sand' : 'dome',{at:[12.1,12],sides:21});
        return;
    }
    ledge(12,23.95);
    // The monster: a hunched body, one arm on the ledge and long limbs reaching down.
    // `limb` measures heights in true lengths.
    k.within(([x,y,z])=>[x,y+1.6,z],()=>{
        limb(k,[[19,14,20.9,3.6],[17,13,24.5,4.1],[14,13,27.6,3.2],[11,14,29.6,2]],9,'hide',12);
        limb(k,[[11.5,14,29.2,1.9],[8.5,15.5,29.8,2.2],[6,17,29,1.6],[4.4,18,28.4,1]],8,'hide',10);
        for (const y of [-1,1]) k.ball([7.4+y*.6,16+y*1.6,18.9],[.4,.4,.25],'eye',{sides:6,rows:3});
        limb(k,[[14,16.5,27,1.6],[10,19.4,26,1.2],[6,20.4,22,1],[4,20.8,16,.8],[3.4,20.8,11,.5]],10,'limb',8);
        limb(k,[[17,9.5,26.6,1.6],[14,5,28,1.1],[10,4,24,.9],[8,5,19.8,.5]],8,'limb',8);
        for (const y of [10,17]) limb(k,[[20,y,21.7,1.8],[16,y<14 ? 9 : 18,22.4,1.4],[13,y<14 ? 9.6 : 17.6,20.9,.8]],6,'limb',8);
        limb(k,[[20.4,14,21.4,2.4],[22.4,11,21.4,1.4],[22.8,5,21,.9],[21,1,17,.4]],8,'hide',9);
    });
}

// The whole tower. The maps leave the board the sprites draw its foot on either under
// the monster or in front of the tower, so that board stays bare.
function domedTower(k,bare) {
    const on=(x,y,z,tile)=>k.within(([a,b,c])=>[a+x,b+y,c+z],()=>landmark(k,tile));
    on(24,0,0,tiles['50F143']);
    on(24,0,20,dome);
    on(0,0,20,monster);
    on(...bare,0,null);
}

const look={board:85,line:152,stone:28,trim:235,white:230,glass:248,pane:102,black:244,copper:224,pale:25,sand:120,dome:230,hide:84,limb:154,eye:158};
const surface=key=>({glass:'glaze',pane:'glaze',copper:'paint',board:'plastic',line:'plastic',white:'paint',dome:'paint',eye:'glaze',hide:'leather',limb:'leather'})[key] ?? 'stone';

export default [
    {name:'Film model domed tower',placed:3,look,surface,build:domedTower,copies:[
        {cells:{'50F147':[1,0,0],'50F143':[0,0,0],'50F145':[1,0,1],'50F146':[0,0,1]},shape:[0,0],at:[0,0,0]},
        {cells:{'50F147':[1,0,0],'50F143':[1,1,0],'50F145':[1,0,1],'50F146':[0,0,1]},shape:[24,24],at:[0,0,0]},
    ]},
    {name:'Film model landmark',placed:70,look,surface,build:landmark,
        copies:Object.entries(tiles).map(([tag,tile])=>({cells:{[tag]:[0,0,0]},shape:tile,at:[0,0,0]}))},
];

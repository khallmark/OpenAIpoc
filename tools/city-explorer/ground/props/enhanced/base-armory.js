// The guns, rockets and lights of an X-COM base. Hidden backs are plain.
import {circle} from './parts.js';
import {library} from './library.js';
import turretData from './library/xcom-base-turret.js';
import {aim,arc,drawn,middle,mirror,piece,pieces,rod,slab,turned,upright} from './base-parts.js';

// A chrome gun on a pillar against a wall, two floors tall. It faces up the y axis.
function wallGun(k) {
    slab(k,[0,0,0],[24,24,1],'pad');
    slab(k,[.5,0,1],[23.5,1,39.4],'wall');
    const ring=(x,y,z,cut=1.6)=>[[12-x,1,z],[12+x,1,z],[12+x,y-cut,z],[12+x-cut,y,z],[12-x+cut,y,z],[12-x,y-cut,z]];
    k.loft([ring(8,21,1),ring(8,21,2.4),ring(6.6,18.6,4),ring(6.2,17.6,4.6)],'chrome');
    k.loft([ring(6.2,17.6,4.6),ring(5.8,16.8,16)],'steel');
    k.loft([ring(6.1,17.3,16),ring(6.1,17.3,21)],'cream');
    k.loft([ring(5.2,15.4,21),ring(4.6,14.4,30)],'steel');
    slab(k,[9.4,16.4,5],[14.6,17.9,16],'red');
    mirror(s=>{
        for (let i=0;i<4;i++) rod(k,[12+s*5.4,3.2,17.6+i*2.6],[12+s*5.4,14,17.6+i*2.6],1,'chrome',6);
        k.tube([[12+s*4,17.4,4.6],[12+s*4,17,16]],.5,'chrome',3);
        rod(k,[12+s*5.6,2,31],[12+s*5.6,21,30.2],1.15,'chrome',8);
    });
    slab(k,[7.4,3,29.4],[16.6,17,32],'steel');
    // The barrel hangs a little lower at the muzzle.
    const back=[12,1.4,35.3], front=[12,23,34.6];
    turned(k,back,front,[[0,0],[4.2,0],[5.2,.8],[5.2,14],[5.9,14.4],[5.9,16.4],[5.3,16.8],[5.3,19.4],[6,19.8],[6,21.5],[4.2,21.5],[3.7,17],[0,17]],
        band=>band>10 ? 'bore' : band===4 || band===5 || band>7 ? 'chrome' : 'steel',21);
    aim(k,back,front,()=>{
        for (let i=0;i<10;i++) {
            const a=(i+.5)*Math.PI/5;
            k.loft([1.4,18.8].map(t=>circle(5,b=>[5.35*Math.cos(a)+.75*Math.cos(b+a),5.35*Math.sin(a)+.75*Math.sin(b+a),t/k.tall])),'chrome');
        }
    });
    mirror(s=>slab(k,[Math.min(12+s*5,12+s*6.3),7,34],[Math.max(12+s*5,12+s*6.3),12,37],'cream'));
}

// A slim rocket on a dark pad. It stands near one corner of the pad.
function rocket(k,x) {
    slab(k,[0,0,0],[24,24,1],'pad');
    const at=[x,4], fins=(rows,ink,w)=>{
        for (let i=0;i<4;i++) {
            const a=i*Math.PI/2, c=Math.cos(a), s=Math.sin(a), put=([r,h,z])=>[x+r*c-h*s,4+r*s+h*c,z];
            k.loft(rows.map(([r,R,z])=>[[r,-w,z],[R,-w*.5,z],[R,w*.5,z],[r,w,z]].map(put)),ink);
        }
    };
    upright(k,at,[[2.9,1],[2.9,4],[2.75,4.2]],'white',12);
    upright(k,at,[[2.75,4.2],[2.75,12.6]],'red',12);
    upright(k,at,[[2.75,12.6],[2.6,15],[1.9,17],[2.1,17.6],[2.1,19.4],[1.4,20.4]],'chrome',12);
    fins([[1.5,3.4,4.6],[1.5,3.9,16.6],[1.5,3.3,17.4]],'cradle',.3);
    upright(k,at,[[1.4,20.4],[1.45,21],[1.25,30],[1,37],[.7,39],[0,39.6]],'white',12);
    fins([[.9,3.9,21],[.9,3.4,23.6],[.6,.9,38]],'white',.32);
}

// Two dark lamps in a box on a striped stand. They face up the y axis.
function twinLamp(k) {
    upright(k,[12,12],[[8.4,0],[8.4,4.6]],'foot',15);
    upright(k,[12,12],[[8.4,4.6],[7.7,4.8],[7.7,9.8],[8.4,10]],'dark',15);
    // Slanted brass stripes wind round the waist.
    for (let i=0;i<6;i++) {
        const at=(a,z)=>[12+8.05*Math.cos(a),12+8.05*Math.sin(a),z], a=i*Math.PI/3;
        for (let j=0;j<2;j++) {
            const b=a+j*.45, z=5+j*2.2;
            k.face([at(b,z),at(b+.45,z),at(b+.9,z+2.2),at(b+.45,z+2.2)],[12,12,z+1],'brass');
        }
    }
    upright(k,[12,12],[[8.4,10],[8.4,10.8],[9.6,12.2],[9.6,13],[0,13]],'brass',15);
    slab(k,[.2,5,13],[23.8,19,14.1],'trim');
    const top=19.6;
    k.loft([[14.1,17.8],[18.8,17.8],[top,16.8]].map(([z,y],i)=>[[1,6+(i>1),z],[23,6+(i>1),z],[23,y,z],[1,y,z]]),(band,side)=>side<0 || band ? 'lid' : 'box');
    for (const x of [6.8,17.2]) k.within(([a,b,c])=>[x+a,17.8+c*k.tall,16.4+b/k.tall],()=>{
        k.lathe([[3.9,0],[3.7,.36],[3,.1]],'trim',{sides:4});
        k.lathe([[3,.1],[0,.3]],'lens',{sides:4});
    });
}

// A buttress that sweeps from a wall down to the floor, with a lit strip along
// its middle and five vanes above. It faces up the y axis.
function buttress(k) {
    slab(k,[.4,0,0],[23.6,1.2,19.5],'dark');
    for (let i=0;i<5;i++) {
        const x=2.8+i*4.6;
        k.loft([[1,2.2,19.6],[3.4,4.6,17.6],[5.6,6.8,13.4]].map(([y,Y,z])=>[[x-1.3,y,z],[x+1.3,y,z],[x+1.3,Y,z],[x-1.3,Y,z]]),'vane');
    }
    slab(k,[5,1.2,9.6],[19,3,14.6],'brown');
    const curve=[[2.6,11],[3.6,8.2],[6,5.5],[9.6,3.7],[14.4,2.5],[21,1.8]];
    // The ramp is hollow in profile, so each strip of it names its own inside.
    for (let i=1;i<curve.length;i++) {
        const [[y,z],[Y,Z]]=[curve[i-1],curve[i]];
        k.face([[2,y,z],[22,y,z],[22,Y,Z],[2,Y,Z]],[12,(y+Y)/2-2,(z+Z)/2-2],'dark');
        for (const x of [2,22]) k.face([[x,y,0],[x,Y,0],[x,Y,Z],[x,y,z]],[12,y,1],'dark');
    }
    k.face([[2,21,0],[22,21,0],[22,21,1.8],[2,21,1.8]],[12,20,1],'dark');
    const strip=(x,X,rise,low,ink)=>{
        const rows=curve.map(([y,z],i)=>[y+rise*(1-i/7),z+rise*(.25+i/9)]);
        for (let i=1;i<rows.length;i++) {
            const [[y,z],[Y,Z]]=[rows[i-1],rows[i]], [[v,w],[V,W]]=[curve[i-1],curve[i]], mid=[(x+X)/2,(v+V)/2-2,(w+W)/2-2];
            k.face([[x,y,z],[X,y,z],[X,Y,Z],[x,Y,Z]],mid,ink);
            for (const e of [x,X]) k.face([[e,y,z],[e,Y,Z],[e,V,W],[e,v,w]],mid,low);
        }
        const [[y,z],[v,w]]=[rows.at(-1),curve.at(-1)];
        k.face([[x,y,z],[X,y,z],[X,v,w],[x,v,w]],[(x+X)/2,y-4,z-.5],low);
    };
    strip(9,15,.5,'dark','light');
    for (const x of [3.2,6.2,16.2,19.2]) strip(x,x+1.6,1.1,'rib','rib');
    rod(k,[22,2.6,2.2],[24,2.6,2.2],1.2,'vane',6);
    rod(k,[0,2.6,2.2],[2,2.6,2.2],1.2,'vane',6);
}

// The stand below a base turret. The turret itself is a tile higher.
function turretStand(k) {
    const c=[12,12];
    upright(k,c,[[10.4,0],[10.4,1.4],[9.4,3],[6.8,5.6],[5,7.6],[4.6,9]],'body',24);
    upright(k,c,[[4.6,9],[5.2,9.3],[5.2,12],[4.2,12.6],[3.4,13],[3.4,14.6]],'steel',18);
    upright(k,c,[[3.4,14.6],[4.3,14.9],[4.3,19.9],[0,19.9]],'body',18);
    for (let i=0;i<4;i++) {
        const a=i*Math.PI/2, turn=([r,h,z],b=a)=>[12+r*Math.cos(b)-h*Math.sin(b),12+r*Math.sin(b)+h*Math.cos(b),z];
        // Dark red ribs along the axes, blue arms with a drooping tip between them.
        k.loft([[10.8,.2],[10.8,1.6],[9.8,3.2],[7.2,5.9],[5.4,7.9],[5.6,9.2]].map(([r,z])=>[[r-1.2,-.6,z],[r,-.6,z],[r,.6,z],[r-1.2,.6,z]].map(p=>turn(p))),'red');
        slab2(k,p=>turn(p),[4,-.45,15],[4.75,.45,19.6],'red');
        const b=a+Math.PI/4;
        k.loft([[4.6,1.7,6.2,10.6],[8.6,1.5,6.4,8.8],[12.4,1.2,5,7],[14.6,.9,3.4,4.8]].map(([r,h,z,Z])=>[[r,-h,z],[r,h,z],[r,h,Z],[r,-h,Z]].map(p=>turn(p,b))),'arm');
        k.loft([[9.9,1.9,.6],[8.6,1.6,3.9]].map(([r,h,z])=>[[r-1.6,-h,z],[r+.7,-h,z],[r+.7,h,z],[r-1.6,h,z]].map(p=>turn(p,b))),'lamp');
    }
}
const slab2=(k,put,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]].map(put)),ink);

// A flat figure to shoot at, on a round foot. It faces the corner the original camera looks from.
function target(k) {
    upright(k,[12,12],[[6.2,0],[6.2,.8],[5.2,1.5],[2.4,1.9],[0,1.9]],'foot',18);
    k.at([12,12],-45,()=>{
        const half=[[2,1.6],[2.4,9],[4.1,9.4],[4.1,14.6],[3.2,15.6],[2.6,15.9],[2.6,18.8],[1.7,19.7]];
        const plate=(grow,y,Y,ink)=>{
            // Three convex blocks, so every outline fills cleanly.
            for (const [a,b] of [[0,1],[2,4],[5,7]]) {
                const row=half.slice(a,b+1).map(([x,z])=>[x+grow,z]);
                k.prism([...row,...[...row].reverse().map(([x,z])=>[-x,z])],'y',y,Y,ink);
            }
        };
        plate(0,-.5,.5,'edge');
        plate(-.35,.5,.62,'board');
        const mark=(x,z,X,Z)=>{
            k.face([[x,.68,z],[X,.68,z],[X,.68,Z],[x,.68,Z]],[0,0,z],'ink');
            k.face([[x+.5,.74,z+.35],[X-.5,.74,z+.35],[X-.5,.74,Z-.35],[x+.5,.74,Z-.35]],[0,0,z],'board');
        };
        mark(-2,10.2,2,14);
        mark(-1.1,11.2,1.1,13);
        mark(-1.2,16.5,1.2,18.4);
    });
}

// One of the leaning fins that carry the rocket pads: two pale slabs on either
// side of a red seam, two floors tall and two tiles deep.
function launchFin(k) {
    const at=(y,z)=>y-z*.6;
    const wedge=(x,X,near,far,ink,z=0,Z=39.9)=>k.loft([z,Z].map(h=>[[x,at(far,h),h],[X,at(far,h),h],[X,at(near,h),h],[x,at(near,h),h]]),ink);
    for (const [x,X] of [[1,8.6],[13.4,21]]) {
        wedge(x,X,46,24.4,(band,side)=>side%2 && side>0 ? 'side' : 'slab',0,19.4);
        wedge(x,X,46,24.4,(band,side)=>side%2 && side>0 ? 'side' : 'slab',20.6);
        wedge(x+.3,X-.3,45.6,24.8,'red',19.4,20.6);
    }
    wedge(8.6,13.4,44.6,25.6,'shade',0,39.4);
    wedge(9.8,12.2,46.8,24.1,'red');
    // Closes the foot where the maps use it without the rest.
    k.face([[1,23.98,.8],[21,23.98,.8],[21,23.98,19.4],[1,23.98,19.4]],[11,20,10],'shade');
    k.face([[1,12.8,19.38],[21,12.8,19.38],[21,23.98,19.38],[1,23.98,19.38]],[11,20,10],'shade');
}
const fin={'37F127':[0,0,0],'37F126':[0,1,0],'37F125':[0,0,1],'37F124':[0,1,1]};

const turret=library(turretData);
const metals=names=>key=>names[key] ?? 'steel';
export default [{
    name:'Base wall gun',
    placed:4,
    copies:[{cells:{'37F2':[0,0,0],'37F1':[0,0,1]},at:middle},{cells:{'37F7':[0,0,0],'37F8':[0,0,1]},at:middle,yaw:-90}],
    look:{pad:52,wall:70,chrome:221,steel:38,cream:19,red:216,bore:244},
    surface:metals({pad:'paint',wall:'paint',chrome:'chrome',cream:'paint',red:'paint',bore:'matte'}),
    build:drawn(wallGun),
},{
    name:'Base rocket',
    placed:4,
    copies:[{cells:{'37F4':[0,0,0],'37F5':[0,0,1]},at:middle,shape:4},{cells:{'37F48':[0,0,0],'37F47':[0,0,1]},at:middle,shape:20}],
    look:{pad:52,white:234,red:216,chrome:221,cradle:237},
    surface:metals({pad:'paint',white:'paint',red:'paint',chrome:'chrome'}),
    build:drawn(rocket),
},{
    name:'Base twin lamp',
    placed:96,
    copies:[{cells:{'37F9':[0,0,0]},at:middle},{cells:{'37F10':[0,0,0]},at:middle,yaw:-90}],
    look:{foot:118,dark:77,brass:142,trim:41,lid:70,box:42,lens:208},
    surface:metals({foot:'paint',dark:'paint',brass:'paint',lid:'paint',lens:'glass'}),
    build:drawn(twinLamp),
},{
    name:'Base wall buttress',
    placed:214,
    copies:[{cells:{'37F19':[0,0,0]},at:middle},{cells:{'37F20':[0,0,0]},at:middle,yaw:-90}],
    look:{dark:133,vane:92,brown:66,rib:119,light:245},
    surface:metals({dark:'paint',brown:'paint',rib:'paint',light:'plastic'}),
    build:drawn(buttress),
},{
    name:'Base turret stand',
    placed:8,
    copies:[{cells:{'37F229':[0,0,0]},at:middle}],
    look:{body:83,steel:240,red:88,arm:102,lamp:98},
    surface:metals({red:'paint',lamp:'glaze'}),
    build:drawn(turretStand),
},{
    // The head is the turret from the model library, at its own size.
    name:'Base turret',
    placed:8,
    copies:[{cells:{'37F232':[0,0,0]},at:middle,yaw:90},{cells:{'37F234':[0,0,0]},at:middle,yaw:180}],
    look:turret.look,
    surface:turret.surface,
    build:k=>k.within(([x,y,z])=>[x,y,z+.1],()=>turret.draw(k,1)),
},{
    name:'Base firing target',
    placed:2,
    copies:[{cells:{'37F150':[0,0,0]},at:middle}],
    look:{foot:206,edge:249,board:233,ink:244},
    surface:metals({foot:'paint',edge:'paint',board:'paint',ink:'paint'}),
    build:drawn(target),
},{
    // The maps also place its foot alone, so each tile is its own copy.
    name:'Base launch fin tile',
    placed:22,
    copies:Object.entries(fin).map(([tag,cell])=>piece({[tag]:cell})),
    look:{slab:246,side:78,shade:88,red:216},
    surface:()=>'paint',
    build:pieces(launchFin),
}];

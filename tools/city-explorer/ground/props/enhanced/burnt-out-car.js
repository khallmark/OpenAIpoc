// A burnt-out saloon with its front door hanging open. The maps scatter its
// tiles singly too, so the shell is hollow and sooty inside, and each tile is its
// own piece. The sprite is wider than the tiles it is given, so this car is
// narrower. The panel leaning on the tail fills the tile the tail no longer reaches.
import {circle} from './parts.js';
import {pieces} from './vehicle-tiles.js';

const mirror=draw=>[-1,1].forEach(draw);

// [length from the middle to the nose, half width, top]. The last strip of the
// bonnet and of the boot has rusted through its paint.
const front=[[34,9.2,5],[32.6,9.9,5.7],[24,10.3,6.5],[17.5,10.35,6.95],[14,10.4,7.2]];
const back=[[-18,10.4,7.3],[-25,10.3,7.2],[-31.5,10,6.8],[-34,9.3,5.9]];
const flank=(w,top)=>[[w,top-1.3],[w*1.005,top-2.4],[w,2.4],[w*.96,1.2]];
const lid=(w,top)=>[[0,top],[w*.55,top-.05],[w*.9,top-.45]];

function car(k) {
    // Sheet metal: painted outside, sooty inside.
    const skin=(points,inside,ink)=>{
        const middle=[0,1,2].map(i=>points.reduce((sum,p)=>sum+p[i],0)/points.length);
        k.face(points,inside,ink);
        k.face(points,middle.map((v,i)=>2*v-inside[i]),'soot');
    };
    k.within(([w,s,z])=>[37.3+.1*s+w,49+s-.1*w,z],()=>{
        mirror(m=>{
            for (const [rows,ink] of [[front,'ash'],[back,'char']]) {
                for (let i=1;i<rows.length;i++) {
                    const [a,b]=[rows[i-1],rows[i]].map(([s,w,top])=>[...lid(w,top),...flank(w,top)].map(([y,z])=>[m*y,s,z]));
                    for (let j=1;j<a.length;j++) skin([a[j-1],a[j],b[j],b[j-1]],[0,(a[0][1]+b[0][1])/2,3],j<3 ? i===rows.length-1 ? 'rust' : ink : 'side');
                }
            }
            for (const [[s,w,top],inner] of [[front[0],30],[back.at(-1),-30]]) skin([[0,s,1.2],[0,s,top],...[...lid(w,top).slice(1),...flank(w,top)].map(([y,z])=>[m*y,s,z])],[m*4,inner,3],'char');
            // Cabin sides. The right front door is gone from its opening.
            const ends=[14,11.5,-2.5,-18];
            for (let i=1;i<ends.length;i++) {
                const [a,b]=[ends[i-1],ends[i]].map(s=>flank(10.4,7.25).map(([y,z])=>[m*y,s,z]));
                for (let j=1;j<a.length;j++) if (!(m>0 && i===2 && j<3)) skin([a[j-1],a[j],b[j],b[j-1]],[0,(ends[i-1]+ends[i])/2,3],'side');
            }
            if (m<0) k.tube([[-10.2,14,6],[-10.2,-18,6.1]],.35,'rust',3);
            // Pillars, and the broad quarter panel behind the rear window.
            k.tube([[m*9.8,13.6,6.6],[m*8,4,10.8]],.5,'ash',3);
            k.tube([[m*10.1,-3,2.4],[m*10,-3.2,6.6],[m*8.1,-4.2,10.8]],.55,'ash',3);
            skin([[m*10.2,-10.6,6.1],[m*10.2,-20,6.1],[m*8,-14,10.8],[m*8,-11,10.8]],[0,-14,8],'ash');
            // Bare rims in scorched arches.
            for (const s of [22.5,-22.5]) {
                const disc=(r,v,z=2.3)=>circle(12,a=>[m*v,s+r*Math.cos(a),Math.max(.05,z+r*Math.sin(a)/k.tall)]);
                k.face(disc(4.6,10.5,2.4),[0,s,2.4],'soot');
                k.loft([disc(3.7,8.8),disc(3.7,10.65),disc(3,10.75)],'rust',{caps:false});
                k.face(disc(3,10.75),[0,s,2.3],'hub');
            }
            k.box([Math.min(m*4.6,m*8.4),33.7,3.7],[Math.max(m*4.6,m*8.4),34.15,4.7],'soot');
        });
        // The roof has sagged a little in the middle.
        const roof=[[4.6,10.8,11],[-3,11.15,10.95],[-11,11.1,11.2],[-14.2,10.7,10.9]].map(([s,edge,middle])=>
            [[-8.3,edge-.4],[-6.6,edge],[0,middle],[6.6,edge],[8.3,edge-.4]].map(([w,z])=>[w,s,z]));
        for (let i=1;i<roof.length;i++) for (let j=1;j<5;j++) skin([roof[i-1][j-1],roof[i-1][j],roof[i][j],roof[i][j-1]],[0,-5,3],'ash');
        k.tube([[-8.2,4.6,10.6],[0,4.9,10.95],[8.2,4.6,10.6]],.5,'rust',3);
        // Floor, bulkheads, and what is left of the seats and the wheel.
        k.face([[-10,34,1.2],[10,34,1.2],[10,-34,1.2],[-10,-34,1.2]],[0,0,0],'soot');
        k.face([[-10,34,1.2],[10,34,1.2],[10,-34,1.2],[-10,-34,1.2]],[0,0,3],'soot');
        for (const [s,way] of [[14,1],[-18,-1]]) for (const d of [-1,1]) k.face([[-10.2,s,1.2],[10.2,s,1.2],[10.2,s,5.8],[9.3,s,6.7],[0,s,7.1],[-9.3,s,6.7],[-10.2,s,5.8]],[0,s+d*way,4],'soot');
        k.box([-9.6,11.4,4.6],[9.6,13.9,6.6],'frame');
        for (const w of [-5,5]) {
            k.box([w-3.4,-1.5,1.3],[w+3.4,5,3.2],'frame');
            k.within(([x,y,z])=>[x,y-(z-3)*.5,z],()=>k.box([w-3.2,-2.6,3],[w+3.2,-1.3,8.2],'frame'));
        }
        k.box([-8.8,-15.5,1.3],[8.8,-10,3.4],'frame');
        k.box([-8.8,-17.4,3.2],[8.8,-15.8,7.6],'frame');
        k.tube(Array.from({length:11},(_,i)=>[-5+2.5*Math.cos(i*Math.PI/5),9.2+.5*Math.sin(i*Math.PI/5),6.6+1.4*Math.sin(i*Math.PI/5)]),.25,'soot',3);
        // Rusty bumpers, the front one knocked down at one end.
        k.tube([[-9.8,33.2,2.9],[-8.8,35.2,2.9],[0,35.8,2.7],[8.6,35.2,2.3],[9.8,33,2.2]],1.3,'bumper',4);
        k.tube([[-9.2,-33.4,3],[0,-35,3],[9.2,-33.4,3]],1,'char',4);
    });
    // The open door, hinged at the windscreen pillar.
    k.within(([u,v,z])=>[49.3+u*.995+v*.1,60.6+v*.995-u*.1,z],()=>{
        k.box([0,-.8,1.5],[20.5,.8,6.7],'ash',.35);
        k.box([1.4,-1,2.2],[19,-.75,5.4],'soot');
        k.box([15.6,.75,5.3],[18.4,1.05,5.8],'char');
    });
    // The loose panel.
    const sheet=[[3.6,.3],[5,.9],[12,2.7],[19.5,5.1],[21,5]].map(([x,z],i)=>[[x,6.5-i*.3,z],[x+.6,20.5+i*.2,z]]);
    for (let i=1;i<sheet.length;i++) k.sheet([sheet[i-1][0],sheet[i-1][1],sheet[i][1],sheet[i][0]],i===1 || i===4 ? 'rust' : 'char');
}

const layout={'28F25':[0,0],'28F24':[1,0],'28F23':[1,1],'28F22':[1,2],'28F19':[2,2],'28F21':[1,3],'28F20':[2,3]};

export default {
    name:'Burnt-out car',
    placed:55,
    copies:Object.entries(layout).map(([tag,shape])=>({cells:{[tag]:[0,0,0]},shape})),
    look:{ash:234,char:238,side:239,soot:242,rust:118,hub:173,frame:240,bumper:90},
    surface:key=>key==='ash' ? 'paint' : 'matte',
    build:pieces(car),
};

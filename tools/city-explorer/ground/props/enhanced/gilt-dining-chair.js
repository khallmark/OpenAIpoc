import {hoop, ring} from '../seating.js';
import {pick} from './surface.js';

const gold=169, sides=[-1,1];

// Five ribs fan up (or down) from a boss and stand out along y.
function shell(k,[x,y,z],up) {
    for (let i=-2;i<=2;i++) {
        const a=i*.42, rib=r=>[x+Math.sin(a)*r,y+.12-.05*r,z+up*Math.cos(a)*r/k.tall];
        k.tube([rib(0),rib(.45),rib(.75)],[.12,.2,.12],gold,3);
    }
    k.tube([[x,y-.1,z],[x,y+.25,z],[x,y+.36,z]],[.32,.28,.12],gold,4);
}

// A carved, gilded medallion chair with a molded rail and a domed back.
function giltChair(k) {
    const rim=ring(24,4.9,4.6,.72), seat=(size,z)=>rim.map(([x,y])=>[x*size,y*size+.2,z]);
    // The rail carries two beads; a gilt gimp bead edges the cushion.
    const profile=[[.9,5.3],[.96,5.32],[1,5.4],[1.02,5.5],[1,5.6],[.98,5.66],[.98,5.92],[1,5.98],[1.02,6.06],[1,6.14],[.975,6.2],
        [.97,6.45],[.945,6.75],[.87,7.05],[.74,7.25],[.55,7.38],[.3,7.43],[0,7.44]];
    k.loft(profile.map(p=>seat(...p)),band=>band<10 ? gold : 9);
    // A carved shell hangs from the middle of the front rail.
    shell(k,[0,4.9,5.95],-1);

    k.within(([x,y,z])=>[x,y-4.1-(z-6)*.17,z],()=>{
        const oval=ring(24,1,1), middle=11, wide=3.95, high=5.15/k.tall;
        const at=(size,y)=>oval.map(([u,v])=>[u*(wide+size),y,middle+v*(high+size/k.tall)]);
        // A molded frame with a raised bead on its face.
        hoop(k,oval.map(([u,v])=>[[.58,0],[.5,.4],[.3,.58],[.12,.6],[0,.75],[-.12,.6],[-.35,.55],[-.55,.3],[-.58,0],[-.5,-.4],[0,-.6],[.5,-.4]]
            .map(([r,y])=>[u*(wide+r),y,middle+v*(high+r/k.tall)])),gold);
        // The cushion domes forward of the frame. The lean tips its lower half
        // up, so its faces take their side from a point behind it.
        const dome=[at(-.35,.35),at(-.6,.58),at(-1,.74),at(-1.6,.86),at(-2.4,.93),at(-3.2,.96)], behind=[0,-.6,middle];
        k.loft([at(-1.7,-.6),at(-.35,-.3),dome[0]],100);
        dome.slice(1).forEach((r,i)=>r.forEach((p,j)=>{
            const n=(j+1)%r.length;
            k.face([dome[i][j],dome[i][n],r[n],p],behind,9);
        }));
        k.face(dome.at(-1),behind,8);
        k.tube([...at(-.42,.42),at(-.42,.42)[0]],.13,gold,6);
        for (const s of sides) {
            k.tube([[s*3.1,0,5.6],[s*2.7,.08,6.2],[s*2.5,.1,6.9],[s*2.55,.06,7.7],[s*2.75,0,8.5]],[.6,.5,.42,.45,.5],gold,5);
            // The crest is two scrolls that curl round a carved shell.
            k.tube([[0,.1,14.35],[s*.55,.15,14.65],[s*1.1,.15,14.75],[s*1.7,.12,14.5],[s*2.1,.08,14.1],[s*2.4,.05,13.65],
                [s*2.25,.05,13.35],[s*2,.08,13.5]],[.3,.38,.45,.42,.36,.26,.2,.16],gold,4);
        }
        shell(k,[0,.1,14.35],1);
    });

    for (const x of sides) for (const y of sides) {
        // The knee swells outward, the ankle turns in and the toe kicks out.
        const path=[[3.6,5.9,.75],[4.1,5.65,.86],[4.4,5.35,.9],[4.62,4.85,.84],[4.65,4.3,.76],[4.5,3.3,.6],[4.2,2.4,.48],
            [3.95,1.6,.4],[3.9,1.1,.38],[4.1,.6,.42],[4.5,.28,.5],[4.8,.22,.42],[5,.2,.3]];
        k.tube(path.map(([r,z])=>[x*r,y*r*.96+.2,z]),path.map(p=>p[2]),gold,5);
    }
}

export default {
    name:'Gilt dining chair',
    surface:pick({8:['fabric',9],9:'fabric',100:'fabric'},()=>['gold',169]),
    // Vanilla draws it at the same reduced size.
    build:k=>k.within(p=>p.map(v=>v*.93),()=>giltChair(k)),
};

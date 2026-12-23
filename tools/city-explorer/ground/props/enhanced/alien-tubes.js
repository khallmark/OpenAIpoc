// The hollow golden tubes of the alien incubator, swept the way pipe() in
// scenery.js bends its hollow rings. Every piece ends on the same ring, in the
// middle of a tile edge or at the floor between storeys, so any two openings that
// face each other meet exactly. The sprites hide the far sides, which here carry
// on the same skin.
import {tall} from '../../shapes.js';

const sides=12, middle=14.2, half=12, wall=.9;
// How far the middle of each opening lies from the middle of the tubes, in true
// lengths, and its radius. A cell holds heights under 20, so a riser stops a
// hair below the next floor, where its rim hides the join. The rest stop short by
// a rounding error, so that turning a copy cannot push its rim out of the cell.
const slip=1e-9, level={reach:half-slip,radius:8}, up={reach:(19.999-middle)*tall,radius:8.8}, down={reach:middle*tall-slip,radius:8.8};
// Swells end this far along a straight arm. Bends start and finish with a short step, so
// their light matches a straight neighbor.
const calm=.75, turns=[0,.06,.28,.5,.72,.94,1], thirds=[0,1/3,2/3,1];

// Tubes meet in one flat plane: [a, b] lies in it and c is the distance from it.
// `arms` holds the openings to +a, +b, -a and -b, with null for a closed side.
function junction(k, arms, point) {
    const next=i=>(i+1)%4, lines=[[1,0],[0,1],[-1,0],[0,-1]];
    // Corners bend over at most a tile's half width. A longer arm goes on straight.
    const bend=arm=>Math.min(arm.reach,half);
    const spot=(i,along,across,c)=>{
        const [x,y]=lines[i], [X,Y]=lines[next(i)];
        return point([x*along+X*across,y*along+Y*across,c]);
    };
    const heart=spot(0,0,0,0), count=arms.filter(Boolean).length;
    // Soft swells round a straight run. They die away before each opening, where the
    // skin is straight so that the light runs on unbroken into the next tube.
    const swell=(p,core,t)=>{
        const [x,y,z]=p, grow=1+.045*Math.max(0,1-Math.abs(t)/calm)*(Math.sin(.5*x+.6*z+1)+Math.sin(.45*y-.65*z+2.3));
        return p.map((v,n)=>core[n]+(v-core[n])*grow);
    };
    function skin(inset, steps) {
        const radius=arm=>arm.radius-inset, ink=inset ? 'lining' : 'skin';
        const quad=(points,core)=>{
            // The lining faces the middle of the tube, the skin faces away from it.
            const mid=[0,1,2].map(n=>points.reduce((sum,p)=>sum+p[n],0)/points.length);
            const inside=inset ? mid.map((v,n)=>2*v-core[n]) : core;
            // A swollen patch is not flat, so each half needs its own normal.
            for (let i=2;i<points.length;i++) k.face([points[0],points[i-1],points[i]],inside,ink);
        };
        const sweep=(rings,cores)=>{
            for (let i=1;i<rings.length;i++) for (let j=1;j<rings[i].length;j++)
                quad([rings[i-1][j-1],rings[i-1][j],rings[i][j],rings[i][j-1]],cores[i-1].map((v,n)=>(v+cores[i][n])/2));
        };
        const ring=(from,to,make)=>Array.from({length:to-from+1},(_,j)=>{
            const a=(from+j)*2*Math.PI/sides;
            return make(Math.cos(a),Math.sin(a));
        });
        const bends=arms.map((arm,i)=>arm && arms[next(i)]), edges=[];
        arms.forEach((arm,i)=>{
            if (!arm) return;
            const other=arms[next(i)], over=arms[(i+2)%4], quarter=sides/4;
            if (bends[i]) {
                const [A,B]=[bend(arm),bend(other)], cores=[];
                const at=(t,c,s)=>{
                    const u=t*Math.PI/2, r=radius(arm)+(radius(other)-radius(arm))*t*t*(3-2*t);
                    return spot(i,A-(A-r*c)*Math.sin(u),B-(B-r*c)*Math.cos(u),r*s);
                };
                // Two arms alone make a whole bend. Otherwise only the inner half is
                // skin, and the outer half opens into the other arms.
                const [from,to]=count===2 ? [0,sides] : [-quarter,quarter];
                sweep(steps.map(t=>{ cores.push(at(t,0,0)); return ring(from,to,(c,s)=>at(t,c,s)); }),cores);
                if (count>2) for (const s of [1,-1]) edges.push([s,steps.map(t=>at(t,0,s))]);
            }
            // The closed side of a straight run, or all of it when nothing joins.
            const straight=over && i<2, flat=radius(arm);
            if (straight) for (const s of count===2 ? [1,-1] : [1,-1].filter(s=>!arms[(i+(s>0 ? 1 : 3))%4])) {
                const marks=count>2 ? [-1,0,1] : inset ? [-1,1] : [-1,-calm,0,calm,1], stops=marks.map(t=>t*(t<0 ? over : arm).reach);
                const cores=stops.map(a=>spot(i,a,0,0));
                sweep(stops.map((a,n)=>ring(-quarter,quarter,(c,v)=>{
                    const p=spot(i,a,s*flat*c,flat*v);
                    return inset || count>2 ? p : swell(p,cores[n],marks[n]);
                })),cores);
                if (count>2) for (const v of [1,-1]) edges.push([v,stops.map(a=>spot(i,a,0,flat*v))]);
            }
            // The rest of an arm that is longer than the bend.
            if (count>2 || !straight && !over) {
                const stops=[bend(arm),arm.reach];
                if (stops[1]-stops[0]>.01) sweep(stops.map(a=>ring(0,sides,(c,s)=>spot(i,a,flat*c,flat*s))),stops.map(a=>spot(i,a,0,0)));
            }
        });
        // The flat web where three or four arms meet.
        for (const [s,path] of edges) for (let j=1;j<path.length;j++)
            quad([spot(0,0,0,s*radius(level)),path[j-1],path[j]],heart);
    }
    skin(0,turns);
    skin(wall,thirds);
    // The cut edge of the skin round each opening.
    arms.forEach((arm,i)=>{
        if (!arm) return;
        const [outer,inner]=[arm.radius,arm.radius-wall].map(r=>Array.from({length:sides},(_,j)=>{
            const a=j*2*Math.PI/sides;
            return spot(i,arm.reach,r*Math.cos(a),r*Math.sin(a));
        }));
        outer.forEach((p,j)=>{
            const n=(j+1)%sides;
            k.face([p,outer[n],inner[n],inner[j]],heart,'skin');
        });
    });
}

const plan=([a,b,c])=>[a,b,middle+c/tall], side=([a,b,c])=>[a,c,middle+b/tall];
const kind=(name,placed,arms,point,copies)=>({
    name, placed,
    copies:Object.entries(copies).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},at:[12,12,0],yaw})),
    // Alien light turns tan pink and makes brighter golds glow like lamps. This dark
    // one comes out as the sprites' gold under the gold finish.
    look:{skin:142,lining:193},
    surface:key=>key==='skin' ? 'gold' : 'plastic',
    soft:true,
    hangs:true,
    build:k=>junction(k,arms,point),
});
const _=null;

export default [
    kind('Alien tube',568,[level,_,level,_],plan,{'39F176':0,'39F177':90}),
    kind('Alien tube bend',126,[level,level,_,_],plan,{'39F181':0,'39F178':90,'39F180':180,'39F179':270}),
    kind('Alien tube tee',42,[level,level,level,_],plan,{'39F183':0,'39F185':90,'39F184':180,'39F182':270}),
    kind('Alien tube cross',23,[level,level,level,level],plan,{'39F186':0}),
    kind('Alien tube riser',80,[_,up,_,down],side,{'39F187':0}),
    kind('Alien tube bend up',46,[level,up,_,_],side,{'39F174':0,'39F172':90,'39F175':180,'39F173':270}),
    kind('Alien tube bend down',56,[level,_,_,down],side,{'39F189':0,'39F191':90,'39F188':180,'39F190':270}),
    kind('Alien tube tee up',6,[level,up,level,_],side,{'39F206':0,'39F207':90}),
    kind('Alien tube tee down',4,[level,_,level,down],side,{'39F205':0,'39F204':90}),
];

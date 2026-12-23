// The long tanks on a frame of radiator panels. All of them share an open white
// trough, which the hospital, robot factory and building site use on its own.
// Four closed tops fit it. The sprites show the front, the right side and the
// inside; the left side and the back repeat the dark, panelled right side.
// A tank is 72 wide and its front faces up the y axis. The middle column and the
// middle rows repeat, so wide troughs and long tanks need no pieces of their own.
import {block, mirror, piece, pieces} from './vat-parts.js';

const X=36, Z=20, R=28.5, T=1.633, rows=5, end=24*rows;
const FRONT=end-6, BACK=6;

// Facets are placed so that the cuts at x=24 and x=48 fall in the middle of one.
const cut=Math.acos(12/R), half=.13;
const quarter=[0,.21,.42,.64,.83,cut-half,cut+half,Math.PI/2-.12];
const arc=[...quarter,...quarter.slice().reverse().map(a=>Math.PI-a)];
const upper=arc, lower=arc.map(a=>-a).reverse();
const at=(a,r,y,s=1)=>[X+r*s*Math.cos(a),y,Z+r*s*Math.sin(a)/T];

// How much the rounded ends draw in, by the distance from the end.
const round=[[0,.7],[.9,.82],[2.6,.91],[5.5,.975],[10,1]];
const stations=(from,to)=>[...round.map(([d,s])=>[from+d,s]),...round.slice().reverse().map(([d,s])=>[to-d,s])];

// Half a barrel, up or down from its middle.
function shell(k,angles,r,ink) {
    const line=stations(BACK,FRONT);
    k.loft(line.map(([y,s])=>angles.map(a=>at(a,r,y,s))),band=>ink((line[band][0]+line[band+1][0])/2),{caps:false,open:true});
    for (const [y,s,way] of [[...line[0],1],[...line.at(-1),-1]]) bulkhead(k,angles.map(a=>at(a,r,y,s)),way,ink(y));
}
// A flat end in level bands, from points that run from one side over to the other.
function bulkhead(k,points,way,ink) {
    for (let i=1;i<points.length/2;i++) {
        const quad=[points[i-1],points[i],points.at(-1-i),points.at(-i)];
        k.face(quad,[X,quad[0][1]+way,quad[0][2]],ink);
    }
}

// One radiator panel, its strut and its foot stand in every tile of both sides.
function sides(k,frame,foot) {
    mirror(s=>{
        const p=(x,y,z)=>[X+s*x,y,z];
        const slab=(x,y,z,W,Y,H,ink)=>block(k,[Math.min(X+s*x,X+s*W),y,z],[Math.max(X+s*x,X+s*W),Y,H],ink);
        for (let row=0;row<rows;row++) {
            const y=24*row+6, e=y+12;
            slab(28.4,y,8.5,31.2,e,19.9,frame);
            k.face([p(31.3,y+1.4,9.5),p(31.3,e-1.2,9.5),p(31.3,e-1.2,18.9),p(31.3,y+1.4,18.9)],p(0,y+6,14),'fin');
            k.loft([y+1,e-1].map(h=>[[22,7],[30,8.6],[34.6,2.8],[27,2.8]].map(([x,z])=>p(x,h,z))),'under');
            slab(27,y,2,35.6,e,2.9,foot);
        }
    });
}

// The upright plate on each end. The front of a trough stops at its rim.
const plate=(k,y,Y,low,top,ink)=>k.box([17.5,y,low],[54.5,Y,top],ink,.7);

function trough(k) {
    const inside=R-3, floor=7, dip=Math.asin((Z-floor)*T/inside);
    shell(k,lower,R,y=>y>FRONT-11 ? 'body' : 'under');
    // The lining runs down each wall and over the flat floor.
    const lining=[0,.3,.6,dip].map(a=>-a), across=[...lining,...lining.slice().reverse().map(a=>-Math.PI-a)];
    const line=stations(BACK+3,FRONT-3), ring=([y,s])=>across.map(a=>at(a,inside,y,s));
    for (let i=1;i<line.length;i++) for (let j=1;j<across.length;j++) {
        const [a,b]=[ring(line[i-1]),ring(line[i])], quad=[a[j-1],a[j],b[j],b[j-1]];
        const mid=[0,1,2].map(n=>quad.reduce((sum,p)=>sum+p[n],0)/4);
        k.face(quad,[mid[0]+(mid[0]-X),mid[1],mid[2]-9],j===4 ? 'floor' : 'lining');
    }
    for (const [[y,s],way] of [[line[0],-1],[line.at(-1),1]]) bulkhead(k,across.map(a=>at(a,inside,y,s)),way,'lining');
    // A flat lip joins the lining to the shell.
    const outer=stations(BACK,FRONT), lip=(list,r)=>[...list.map(([y,s])=>[X+r*s,y,20]),...list.slice().reverse().map(([y,s])=>[X-r*s,y,20])];
    const [a,b]=[lip(outer,R),lip(line,inside)];
    a.forEach((p,i)=>{
        const n=(i+1)%a.length;
        k.face([p,a[n],b[n],b[i]],[X,60,0],'rim');
    });
    sides(k,'frame','foot');
    plate(k,FRONT-1,FRONT+2.8,7.4,19.9,'plate');
    plate(k,BACK-2.8,BACK+1,7.4,19.9,'under');
    cradle(k);
}

// The front skid, with a bracket that holds the barrel on each side.
function cradle(k) {
    block(k,[3,FRONT-5,2],[69,FRONT+4.5,3],'foot');
    mirror(s=>{
        const y=FRONT-6, Y=FRONT-2.5;
        for (const outline of [[[12,3],[31,3],[31,10],[24,10]],[[24,10],[31,10],[31,19.9],[28,19.9]]]) {
            const ring=h=>outline.map(([x,z])=>[X+s*x,h,z]);
            k.loft([ring(y),ring(Y)],'foot');
        }
    });
}

// The lower half of a closed tank's front and right side.
function base(k,style) {
    shell(k,lower,R,y=>y>FRONT-11 ? 'body' : 'under');
    sides(k,'frame','foot');
    plate(k,FRONT-1,FRONT+2.8,7.4,30.5,'plate');
    cradle(k);
    if (style==='steel') slot(k);
    if (style==='gas') sign(k);
    // The end of a strap hangs down beside the panels.
    if (style==='silver') k.face([[70.2,19.9],[70.2,8.4],[71.6,8.4],[71.6,19.9]].map(([y,z])=>[z>19 ? X+R+.3 : X+R*.77,y,z]),[X,60,Z],'frame');
}

// One tag stands both in the middle of a steel tank and at its back, so it
// carries a flat end that the middle rows hide.
function gable(k) {
    lid(k,'steel');
    k.face(upper.map(a=>at(a,R,24.05)),[X,30,Z],'body');
    // The rounded back beside it leaves this side open too.
    k.face([[23.99,24,Z],[23.99,24,Z+15.6],[23.99,36,Z+15.6],[23.99,36,Z]],[20,30,Z],'body');
}

function lid(k,style) {
    shell(k,upper,R,y=>style==='gas' && y>FRONT-11 ? 'cap' : 'body');
    plate(k,FRONT-1,FRONT+2.8,7.4,30.5,'plate');
    plate(k,BACK-2.8,BACK+1,9,30.5,'under');
    // A strap: a raised band over the top between two rows.
    const band=(y,Y,r,ink)=>{
        for (let i=1;i<upper.length;i++) {
            const [a,b]=[upper[i-1],upper[i]], out=R+r, mid=(y+Y)/2;
            k.face([at(a,out,y),at(b,out,y),at(b,out,Y),at(a,out,Y)],[X,mid,Z],ink);
            for (const h of [y,Y]) k.face([at(a,R-.2,h),at(b,R-.2,h),at(b,out,h),at(a,out,h)],[...at((a+b)/2,R,mid)],ink);
        }
    };
    if (style==='copper') housing(k);
    if (style==='steel') {
        band(56,62.5,.9,'strap');
        band(65,71.5,.9,'strap');
        k.tube([[23,8,36.6],[23,FRONT-9,36.6]],.8,'frame',3);
        slot(k);
    }
    if (style==='gas') {
        sign(k);
        // Pale seams run the length of the barrel.
        for (const a of [.3,.64,.97,1.3,1.84,2.17,2.5,2.84])
            k.face([at(a-.014,R+.12,BACK+10),at(a-.014,R+.12,FRONT-10),at(a+.014,R+.12,FRONT-10),at(a+.014,R+.12,BACK+10)],[X,60,Z],'seam');
    }
    if (style==='silver') {
        for (let row=0;row<rows;row++) row===3 ? band(83,86,.7,'frame') : band(24*row+11,24*row+12.2,.4,'frame');
        // The notice on the right side. Its lettering is left off.
        const lean=(y,Y,z,Z1,out)=>[[y,z],[Y,z],[Y,Z1],[y,Z1]].map(([h,v])=>[69-(v-21)*.42+out,h,v]);
        const back=[lean(41,81,21,33,-7),lean(41,81,21,33,0)];
        k.loft(back,'frame');
        k.face(lean(43,79,22,32,.15),[X,60,27],'trim');
        k.face(lean(47.5,74.5,23.8,31.4,.3),[X,60,27],'frame');
    }
}

// The square housing over the copper tank, with a dark window in every tile.
function housing(k) {
    const from=44, to=80, x=4.5, W=67.5, top=38.6;
    block(k,[x,from,Z],[W,to,top],'body');
    mirror(s=>{
        const side=s<0 ? x : W;
        for (let row=1;row<4;row++) {
            const y=Math.max(from,24*row)+1.2, Y=Math.min(to,24*row+24)-1.2;
            if (Y-y<3) continue;
            const pane=(e,out)=>[[y+e,22+e],[Y-e,22+e],[Y-e,36.5-e],[y+e,36.5-e]].map(([a,b])=>[side+s*out,a,b]);
            k.face(pane(0,.12),[X,y,28],'under');
            k.face(pane(1,.24),[X,y,28],'window');
        }
    });
}

// A bright handle bar across the steel tank's door.
const slot=k=>block(k,[24,FRONT+2.7,20.6],[47,FRONT+3.4,21.4],'lamp');

// The yellow hazard diamond of the N2O tank.
function sign(k) {
    const y=FRONT+2.9, face=(points,out,ink)=>k.face(points.map(([a,b])=>[X+a,y+out,Z-.7+b]),[X,y-5,Z],ink);
    const diamond=(w,h)=>[[0,-h],[w,0],[0,h],[-w,0]];
    face(diamond(15,9.3),.1,'ink');
    face(diamond(13.2,8.2),.2,'warning');
    // N2O over an arrow, in square strokes from [x,z] to [x,z].
    for (const [x,z,x2,z2] of [[-6,.6,-6,4.4],[-3.2,.6,-3.2,4.4],[-1.7,2.6,.3,2.6],[-1.7,4.6,.3,4.6],[1.6,.6,1.6,4.4],[4.8,.6,4.8,4.4],[1.6,.6,4.8,.6],[1.6,4.4,4.8,4.4],[0,-5,0,-1.4]]) {
        const w=.45, h=w/T;
        face([[x-w,z-h],[x2+w,z-h],[x2+w,z2+h],[x-w,z2+h]],.3,'ink');
    }
    face([[-6.4,4.4],[-5.6,4.4],[-2.8,.6],[-3.6,.6]],.3,'ink');
    face([[-1.7,2.6],[-1,2.6],[.4,4.6],[-.4,4.6]],.3,'ink');
    face([[0,-6.2],[1.9,-4.6],[-1.9,-4.6]],.3,'ink');
}

const draw={trough:k=>trough(k)};
for (const style of ['copper','steel','gas','silver']) {
    draw[`${style} base`]=k=>base(k,style);
    draw[`${style} lid`]=k=>lid(k,style);
}
draw['steel gable']=gable;
// The tags of one row, from left to right.
const row=(part,z,y,...tags)=>Object.fromEntries(tags.flatMap((tag,x)=>tag ? [[tag,{part,tile:[x,y,z]}]] : []));

const metal={under:70,fin:130,frame:233,foot:234};
const looks={
    trough:{...metal,body:230,plate:230,rim:232,lining:123,floor:121,foot:230},
    copper:{...metal,body:250,plate:250,window:244,foot:230},
    steel:{...metal,body:36,plate:27,strap:31,lamp:17,frame:235,foot:39},
    gas:{...metal,body:97,plate:97,cap:223,seam:233,warning:245,ink:208,foot:230},
    silver:{...metal,body:234,plate:97,trim:154,foot:230},
};
const set=(style,...lists)=>pieces(Object.assign({},...lists),looks[style]);

export default {
    name:'Frame tank',
    placed:3547,
    copies:[
        ...set('trough',
            row('trough',0,0,'05F254','05F255','05F121'),row('trough',0,0,null,null,'20F105'),
            row('trough',0,2,'05F253','05F123','05F120'),row('trough',0,2,null,'19F114','23F187'),
            row('trough',0,4,'05F252','05F122','05F119'),row('trough',0,4,null,'23F191',null)),
        ...set('copper',
            row('copper base',0,0,null,null,'22F150'),row('copper base',0,1,null,null,'22F149'),row('copper base',0,2,null,null,'22F148'),
            row('copper base',0,3,null,null,'22F147'),row('copper base',0,4,'22F153','22F151','22F146'),
            row('copper lid',1,0,'22F145','22F140','22F135'),row('copper lid',1,1,'22F144','22F139','22F134'),
            row('copper lid',1,2,'22F143','22F138','22F133'),row('copper lid',1,2,'25F148'),
            row('copper lid',1,3,'22F142','22F137','22F132'),row('copper lid',1,4,'22F141','22F136','22F131')),
        ...set('steel',
            row('steel base',0,0,null,null,'19F112'),row('steel base',0,1,null,null,'19F171'),row('steel base',0,2,null,null,'19F110'),
            row('steel base',0,4,'19F111','19F113','19F109'),
            row('steel lid',1,0,null,'19F105','19F102'),row('steel gable',1,1,'19F169'),row('steel lid',1,1,null,'19F48','19F46'),
            row('steel lid',1,2,'19F168','19F47','19F45'),row('steel lid',1,3,'19F107','19F104','19F101'),
            row('steel lid',1,4,'19F106','19F103','19F100')),
        ...set('gas',
            row('gas base',0,4,'20F112','20F98','20F106'),
            row('gas lid',1,0,'20F111','20F108','20F102'),row('gas lid',1,2,'20F110','20F104','20F101'),row('gas lid',1,4,'20F109','20F103','20F100')),
        ...set('silver',
            row('silver base',0,1,null,null,'33F27'),row('silver base',0,2,null,null,'33F28'),row('silver base',0,4,'33F33','33F31','33F26'),
            row('silver lid',1,0,'33F25','33F20','33F15'),row('silver lid',1,1,'33F23','33F19','33F14'),
            row('silver lid',1,2,null,'33F18','33F13'),row('silver lid',1,3,'33F22','33F17','33F12'),
            row('silver lid',1,4,'33F21','33F16','33F11')),
    ],
    surface:key=>({lining:'glaze',floor:'glaze',under:'matte',fin:'matte',window:'glass',frame:'steel',foot:'paint',warning:'paint',ink:'paint',lamp:'paint',
        strap:'steel',seam:'paint',rim:'paint',trim:'paint'})[key] ?? 'paint',
    build:(k,{part,tile})=>piece(k,`tank ${part}`,draw[part],tile),
};

// A canopied double bed that fills four cells. The sprite shows the foot, one
// long side and the top. The other two sides mirror them, and the headboard
// follows the few blue pixels visible under the canopy.
const W=16, L=22;

const mirror=draw=>[-1,1].forEach(draw);

function post(k,x,y) {
    k.box([x-1,y-1,0],[x+1,y+1,1.2],'wood');
    k.box([x-1,y-1,2],[x+1,y+1,6.7],'wood');
    k.lathe([[.95,1.2],[.6,1.45],[.6,1.75],[.95,2]],'wood',{at:[x,y],sides:5});
    k.lathe([[.95,6.7],[.55,7.1],[.9,7.6],[.62,8.2],[.8,11],[.55,14.2],[.55,17]],'wood',{at:[x,y],sides:5});
}

// A hanging strip of cloth. u runs along the edge, v points outward, and each
// scallop swells a little in the middle.
function valance(k,[from,to],n,top,[high,low],out,ink,shift=0) {
    const pitch=(to-from)/n, steps=4;
    const at=i=>{
        const t=((i/steps+shift)%1+1)%1, bow=Math.sin(Math.PI*t);
        return {u:from+i*pitch/steps,v:out+.3*bow,z:high-(high-low)*bow};
    };
    for (let i=0;i<n*steps;i++) {
        const a=at(i), b=at(i+1);
        k.sheet([[a.u,a.v,top],[b.u,b.v,top],[b.u,b.v,b.z],[a.u,a.v,a.z]],ink);
    }
}

// A squared-off cushion with a piped seam. It lies at an angle, so every face
// takes its side from the middle of the cushion.
function pillow(k,[a,b,c]) {
    const square=v=>Math.sign(v)*Math.abs(v)**.55, sides=16, rows=8;
    const at=(i,j)=>{
        const t=(i/rows-.5)*Math.PI, u=j*2*Math.PI/sides;
        return [a*Math.cos(t)*square(Math.cos(u)),b*Math.cos(t)*square(Math.sin(u)),c*Math.sin(t)];
    };
    for (let i=0;i<rows;i++) for (let j=0;j<sides;j++) k.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],[0,0,0],'pillow');
    const seam=Array.from({length:21},(_,i)=>{
        const t=i*Math.PI/10;
        return [a*square(Math.cos(t)),b*square(Math.sin(t)),0];
    });
    k.tube(seam,.14,'trim',4);
}

// Checked, padded squares. They cover the top as far as the light sheet and
// hang down both long sides to the foot.
function quilt(k) {
    const across=[[-14.85,6.1],[-14.85,7.5],[-14.1,8.2],...Array.from({length:13},(_,i)=>[-12+i*2,8.3]),[14.1,8.2],[14.85,7.5],[14.85,6.1]];
    const rows=20, end=10, head=-19.6, step=(20.4-head)/rows;
    for (let j=0;j<rows;j++) for (let i=1;i<across.length;i++) {
        const side=i===1 || i===across.length-1, y=head+j*step, Y=y+step;
        if (!side && Y>end) continue;
        const [[x,z],[X,Z]]=[across[i-1],across[i]], puff=.2;
        const ring=[[x,y,z],[X,y,Z],[X,Y,Z],[x,Y,z]];
        const up=[-(Z-z)*k.tall,X-x], size=Math.hypot(...up);
        const middle=[(x+X)/2+up[0]/size*puff,(y+Y)/2,(z+Z)/2+up[1]/size*puff/k.tall];
        for (let n=0;n<4;n++) k.face([ring[n],ring[(n+1)%4],middle],[0,middle[1],5],(i+j)%2 ? 'check' : 'ground');
    }
    k.tube([[-14.7,end-.4,7.5],[-14.1,end-.4,8.25],[14.1,end-.4,8.25],[14.7,end-.4,7.5]],.3,'trim',4);
}

// The brown brocade on the canopy, traced from the sprite as [u,v,half width,
// half height] in its pixels.
const brocade=[[56.5,9.5,2,2.5],[54,11.5,1.5,.8],[62,17.5,3.5,.9],[62,20.5,6,1.6],[55.5,24,3,1.4],[72,26,5,2.2],
    [42,29.5,5,3],[61,30.5,2,.8],[56.5,32.5,3.5,1.5],[48.5,36.5,2,2.2],[40.5,39.5,3,1.2],[15,25,3,2.4],[28,20.5,2,1.1],
    [32,23.5,1.5,1],[45,17.5,1.6,.7],[38.5,23.5,1,.8],[79.5,20.5,1.2,1.2]];

function canopy(k) {
    const cloth=[[W-.35,17.2],[W-.35,17.45],[W-1,17.64],[W-5,17.74],[W-11,17.79]];
    const ring=([x,z])=>{
        const y=x+L-W;
        return [[-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z]];
    };
    k.loft(cloth.map(ring),'cloth',{caps:false});
    for (const [edge,side] of [[cloth[0],1],[cloth.at(-1),-1]]) k.face(ring(edge),[0,0,edge[1]+side],'cloth');
    for (const [u,v,a,b] of brocade) {
        const p=Array.from({length:12},(_,i)=>{
            const t=i*Math.PI/6, r=[1,.86,.94,.74,.98,.82][i%6], across=u+a*r*Math.cos(t)-48, down=2*(v+b*r*Math.sin(t));
            const x=(down+across)/2-24, y=(down-across)/2-24;
            return [Math.max(1-W,Math.min(W-1,x)),Math.max(1-L,Math.min(L-1,y)),17.83];
        });
        k.face(p,[0,0,0],'brocade');
    }
    mirror(s=>{
        k.box([Math.min(s*(W-.55),s*W),-L,17.22],[Math.max(s*(W-.55),s*W),L,17.56],'cord',.14);
        k.box([.55-W,Math.min(s*(L-.55),s*L),17.22],[W-.55,Math.max(s*(L-.55),s*L),17.56],'cord',.14);
        k.box([Math.min(s*14.4,s*15.4),-20,16.4],[Math.max(s*14.4,s*15.4),20,17.2],'wood');
        k.box([-14,Math.min(s*20.4,s*21.4),16.4],[14,Math.max(s*20.4,s*21.4),17.2],'wood');
        // Long sides: dark scallops over a lighter fringe. Ends: patterned blue.
        k.within(([u,v,z])=>[s*v,u,z],()=>{
            valance(k,[-20,20],10,17.2,[16.3,14.9],15.6,'dark');
            valance(k,[-20,20],10,17.1,[14.7,13.7],15.2,'fringe',.5);
        });
        k.within(([u,v,z])=>[u,s*v,z],()=>{
            valance(k,[-14,14],7,17.2,[14.3,13.7],21.5,'fringe');
            for (let row=0;row<2;row++) for (let i=0;i<9;i++) {
                const u=-12.6+i*3+row*1.2, z=14.7+row*1;
                k.face([[u-.4,21.84,z],[u+.4,21.84,z],[u+.4,21.84,z+.6],[u-.4,21.84,z+.6]],[u,0,z],'check');
            }
        });
    });
}

function bed(k) {
    mirror(s=>mirror(t=>post(k,s*(W-1),t*(L-1))));
    // Rails with a bright molding along the top, and a dark base between them.
    mirror(s=>{
        k.box([Math.min(s*14.4,s*15.5),-20,2.3],[Math.max(s*14.4,s*15.5),20,5.9],'wood');
        k.box([Math.min(s*14.3,s*15.75),-20,5.9],[Math.max(s*14.3,s*15.75),20,6.25],'cord');
    });
    k.box([-14,20.4,2.3],[14,21.5,5.9],'wood');
    k.box([-14,20.3,5.9],[14,21.75,6.25],'cord');
    for (const [x,X] of [[-13,-.6],[.6,13]]) k.box([x,21.4,3],[X,21.7,5.2],'wood');
    k.box([-14.4,-20.4,2.6],[14.4,20.4,3.2],'under');

    // The mattress ends in a sheet that hangs over the foot.
    k.box([-14.3,-19.8,5.4],[14.3,20,8],'sheet',.5);
    const fold=[[9.2,8.12],[19.2,8.12],[20.1,7.95],[20.35,7.5],[20.35,6.2]];
    for (let i=1;i<fold.length;i++) {
        const [[y,z],[Y,Z]]=[fold[i-1],fold[i]];
        k.face([[-14.3,y,z],[14.3,y,z],[14.3,Y,Z],[-14.3,Y,Z]],[0,10,5],i<2 ? 'sheet' : 'hem');
    }
    for (let y=11.2;y<19;y+=1.6) k.face([[-14.2,y,8.15],[14.2,y,8.15],[14.2,y+.4,8.15],[-14.2,y+.4,8.15]],[0,y,5],'stripe');
    quilt(k);

    // A wooden headboard with a channelled pad on the bed side.
    k.box([-14,-21.5,2.3],[14,-20.6,11.2],'wood');
    for (let i=0;i<7;i++) {
        const x=-13.9+i*27.8/7, w=27.8/7, arc=[0,.15,.5,.85,1].map(t=>[x+w*t,-20.6+.75*Math.sin(Math.PI*t)**.6]);
        k.loft([6,10.9,11.5].map((z,n)=>arc.map(([a,b])=>[a,n===2 ? -20.6+(b+20.6)*.3 : b,z])),'pad',{caps:false,open:true});
        k.face([...arc.map(([a,b])=>[a,-20.6+(b+20.6)*.3,11.5])],[x+w/2,-20.5,9],'pad');
    }
    k.tube([[-14,-20.8,11.4],[14,-20.8,11.4]],.3,'trim',4);
    mirror(s=>k.within(([x,y,z])=>{
        // Lean each pillow back against the pad.
        const a=38*Math.PI/180, h=z*k.tall;
        return [s*7+x,-16.6+y*Math.cos(a)+h*Math.sin(a),9.75+(h*Math.cos(a)-y*Math.sin(a))/k.tall];
    },()=>pillow(k,[6.3,3.4,.85])));
    canopy(k);
}

export default {
    name:'Four-poster bed',
    cells:{'14F83':[0,0,0],'14F84':[1,0,0],'14F85':[0,1,0],'14F86':[1,1,0]},
    look:{wood:15,cloth:15,cord:163,brocade:182,dark:208,fringe:200,check:248,ground:104,sheet:200,stripe:199,
        hem:11,pillow:105,trim:204,pad:248,under:78},
    surface:key=>key==='wood' ? 'wood' : key==='under' ? 'matte' : 'fabric',
    build:bed,
};

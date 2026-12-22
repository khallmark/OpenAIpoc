// Vases, sculptures and wooden crates.
const turned=(profile,sides,ink)=>k=>k.lathe(profile,ink,{sides});

// Foot ring, swelling body, neck, rolled lip, then back down the inside.
const urn=turned([[0,.3],[3.4,.3],[3.6,0],[4.1,.1],[4,.6],[5.5,1.8],[6.8,3.6],[7.35,5.7],[7,7.7],[6,9.3],[5,10.5],[4.8,11.5],
    [5.6,12.7],[6.6,13.5],[6.1,14],[4.4,11.8],[5.6,8.4],[0,5]],28,
    band=>[128,128,127,126,126,125,125,125,125,125,125,125,124,123,125,126,128][band]);

// One letter a facet, bottom to top, repeated round the porcelain.
const glaze={d:105,b:199,s:99,w:230,g:169,c:120};
const pattern=['w','d','wwbwwwbw','wbbbwbbb','d',
    'bbbwwbbb','bbwwwwbb','bwwsswwb','bwwsswwb','bbwwwwbb','bbbwwbbb',
    'd','bbwwbwws','wbbswwbw','d','w','w','g','c','w','s'];
const porcelain=turned([[0,0],[3.5,0],[3.55,.5],[3.6,1.3],[3.7,2.1],[3.75,2.4],
    [3.95,3.2],[4.15,4],[4.35,4.8],[4.55,5.6],[4.75,6.4],[4.9,7.2],
    [4.85,7.6],[4.6,8.6],[4,9.5],[3.5,10],[3.5,11.4],[4.8,12.9],[4.85,13.3],[4.4,13.3],[3.1,11],[0,7]],24,
    (band,side)=>{ const row=pattern[band]; return glaze[row[side%row.length]]; });

// The bust is one skin: rings of [height, half width, front, back, nose, eye
// sockets, lips, hair]. Facets crowd together at the face.
const turns=[0,9,20,33,50,72,98,125,152,180], round=[...turns,...turns.slice(1,-1).reverse().map(a=>-a)];
const skin=[
    [0,4.4,3.6,3.2],[1,6.2,4.5,3.8],[2.6,7.7,4.9,4.2],[4,8,4.7,4.3],[5.1,7,4.1,4.2],[6.1,4.6,3.4,4],[7,3.4,2.8,3.7],[8.4,3.1,2.4,3.6],
    [9,2.7,4.2,3.8],[9.8,3.5,4.9,4.2,0,0,.3,.1],[10.8,4.1,4.8,4.7,0,0,-.1,.4],[11.3,4.3,4.9,5,0,0,.25,.5],[11.6,4.4,4.9,5.1,0,0,-.05,.6],[12.1,4.5,4.9,5.3,.1,0,.25,.6],
    [12.9,4.7,4.9,5.6,1.8,0,0,.5],[14.3,4.9,4.9,5.9,1.1,.1,0,.6],[15.5,4.9,4.9,6.1,.55,-.75,0,.5],[16.3,5,5.2,6.2,.25,.2,0,.6],[17.9,5,5.1,6.3,0,0,0,.5],
    [18.4,5.4,5.5,6.6],[20.2,5.2,5.3,6.3],[21.8,4,4.1,5],[22.8,2,2.1,2.7]];
function bust(k) {
    k.lathe([[0,0],[9.4,0],[9.5,.6],[8.7,1],[7.4,2.3],[6.8,2.5],[0,2.5]],(band,side)=>band===2 ? 176 : [174,173,174,172][side%4],{sides:24});
    const crown=18, behind=side=>side>5 && side<12;
    const rings=skin.map(([z,w,front,back,nose=0,eye=0,lips=0,hair=0],i)=>round.map((a,j)=>{
        const t=a*Math.PI/180, b=Math.abs(a), curls=i>8 && (i>=crown || b>90);
        // Locks of hair wave in and out behind the temples and over the crown.
        const out=1+(curls ? hair+.22*Math.sin(i*2.2+j*2.1) : 0)/6;
        const push=(b<5 ? nose : b<12 ? nose*.5 : 0)+(b>15 && b<40 ? eye : 0)+(b<25 ? lips : 0);
        return [w*Math.sin(t)*out,(Math.cos(t)>0 ? front : back)*Math.cos(t)*out+push,2.5+z/k.tall];
    }));
    k.loft(rings,(band,side)=>band>=crown || band>9 && behind(side) ? [222,233][(band+side)%2] : 230);
}

// Sculptures are read off the art: each limb lists [right, down, nearer,
// radius] in sprite pixels from the middle of the plinth's foot.
export const pieces={
    curl:{plinth:[7.5,7.5,1.3],limbs:[[[8,-9.5,-1.5,4.4],[3.5,-8.8,0,6],[-3,-10,2,7.4],[-7,-15.8,2,4.2],[-9,-21,2,5.7],
        [-5.5,-24.3,1,3.8],[-.5,-25.5,0,4.6],[3.8,-21.5,-2,3.4],[3.5,-16.5,-3,3.6],[1,-12,-2,4]]]},
    crook:{plinth:[5.3,5.3,1.3],limbs:[[[-2,-3.4,0,3.6],[-3,-7,0,5],[-.8,-12.5,0,3.4],[-1.2,-17,0,3],[1.5,-22,-1,3.7],[4,-25.5,-1,4.6],
        [-1,-29,0,5.3],[-5,-27.3,.5,3.8],[-8.5,-25.5,1,4.8]]]},
    lovers:{plinth:[7.6,7.6,1.8],limbs:[[[-4,-3.5,1,3.4],[-7,-9,2,5.8],[-8,-15.5,2,6.3],[-7.8,-22,1,4.4],[-6.3,-27,0,2.9],[-5.7,-31.5,0,3.4],[-5.5,-36.5,0,4.9],
        [-1.6,-38.8,-1,3.1],[1.6,-34.5,-1,2.8],[3,-28.5,-1,3.6],[3.4,-22,0,4.8],[.5,-13.5,1,4.8],[-2,-7,1,3.8],[-3.6,-3.5,1,3.2]]]},
    leap:{plinth:[10.3,5.3,2.2],limbs:[
        [[-5.5,-5.6,-1,3.8],[-3.3,-8.3,-1,3.8],[.3,-13.2,0,5.9],[.6,-17.6,0,3.5],[-.4,-21.5,0,2.8]],
        [[-5.8,-19.3,0,2.5],[-2.5,-21.5,0,3.8],[2.5,-23.8,0,3.6],[7.5,-24.9,0,1.8]]]},
    embrace:{plinth:[10.5,10.5,1.6],limbs:[
        [[-8.5,-4.2,-1,2.4],[-8.7,-8.5,-1,2.2],[-5.5,-16,-1,4.6],[-3,-22,-2,3.9],[2.5,-29,-3,3.7],[6,-34.5,-3,5]],
        [[10,-5,-2,3.1],[8.5,-11.5,-1,4.9],[5,-19.5,0,4.6],[1.5,-26,1,3.7],[-1,-32.5,1,5.4]]]},
    arch:{plinth:[6.2,6.2,1.1],limbs:[[[-6,-3,1,2.4],[-6.5,-7,1,4],[-6.3,-13,1,2.3],[-5.5,-19.5,1,4.9],[-.8,-21,0,3],[4.6,-18.5,-1,4.5],[6,-13,-1,3.4],[4,-7.5,-1,3.6],[3,-3.5,-1,2.9]]]},
    reach:{plinth:[10.7,10.7,1.3],limbs:[[[-9.5,-5.5,-.5,3.7],[-7,-7.8,0,4.3],[-2,-12,0,3.9],[3.4,-14.8,0,4.6],[6.2,-19,0,3.7],[3,-23,0,2.4],[-2,-25.4,0,1.9],[-6.5,-28,0,2],[-11.3,-31,0,4.4]]]},
    torso:{plinth:[6.2,6.2,1.3],limbs:[
        [[1.8,-3.8,0,3.8],[1.8,-7.8,0,5.6],[.6,-12.6,0,3.2],[-.8,-15.8,0,2],[-2.5,-20.5,0,5.2],[-3,-25,0,6.1],[-2.4,-30,0,5.6],[-1.6,-34,0,6.4]],
        [[-5.8,-34.6,1,5],[-1.8,-35.8,0,6.4],[2.8,-33.8,-1,5]]]},
    spheres:{plinth:[10.7,10.7,1.5],limbs:[[[-3.5,-5.5,1,5.2],[-4,-8.9,1,3.7],[-4.8,-13.5,1,6.2],[-2.6,-18.2,.5,3.7],[2.2,-23.3,0,8]]]},
};
// The polish is painted on: paler inks where a facet meets a gallery light.
const lights=[[-.26,.67,.7],[.5,-.55,.55]];
const finishes={bronze:[[.94,169],[.8,249],[.45,176],[0,203],[-2,182]],black:[[.93,231],[.87,234],[.79,239],[.55,241],[.1,242],[-2,243]]};

function limb(k, joints, steps, ink) {
    const knots=joints.map(([right,down,near,r])=>[right/Math.SQRT2,near,(near/Math.SQRT2-down)/2*k.tall,r/Math.SQRT2]);
    const sub=(a,b)=>a.map((v,i)=>v-b[i]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
    const unit=v=>{ const n=Math.hypot(...v)||1; return v.map(c=>c/n); };
    const path=[];
    for (let i=0;i<knots.length-1;i++) {
        const [a,b,c,d]=[-1,0,1,2].map(o=>knots[Math.max(0,Math.min(knots.length-1,i+o))]);
        for (let s=0;s<steps;s++) {
            const t=s/steps;
            path.push(b.map((v,j)=>v+t/2*(c[j]-a[j]+t*(2*a[j]-5*v+4*c[j]-d[j]+t*(3*v-a[j]-3*c[j]+d[j])))));
        }
    }
    path.push(knots.at(-1));
    // Round off both ends.
    const cap=(end,next)=>{
        const way=unit(sub(end,next).slice(0,3));
        return [[.45,.89],[.8,.6],[.97,.24]].map(([far,thin])=>[...way.map((v,i)=>end[i]+v*far*end[3]),end[3]*thin]);
    };
    path.push(...cap(path.at(-1),path.at(-2)));
    path.unshift(...cap(path[0],path[1]).reverse());
    let side=[0,1,0];
    const sides=24, rings=path.map((p,i)=>{
        const way=unit(sub(path[Math.min(i+1,path.length-1)],path[Math.max(i-1,0)]).slice(0,3));
        side=unit(side.map((v,j)=>v-dot(side,way)*way[j]));
        const up=[way[1]*side[2]-way[2]*side[1],way[2]*side[0]-way[0]*side[2],way[0]*side[1]-way[1]*side[0]];
        return Array.from({length:sides},(_,j)=>{
            const a=j*2*Math.PI/sides;
            return side.map((v,n)=>p[n]+p[3]*(Math.cos(a)*v+Math.sin(a)*up[n]));
        });
    });
    k.loft(rings.map(ring=>ring.map(([x,y,z])=>[x,y,z/k.tall])),(band,j)=>{
        let n;
        if (j<0) n=unit((band ? sub(path[band+1],path[band]) : sub(path[0],path[1])).slice(0,3));
        else {
            const [a,b,c,d]=[rings[band][j],rings[band][(j+1)%sides],rings[band+1][j],rings[band+1][(j+1)%sides]];
            const e=sub(d,a), f=sub(c,b);
            n=unit([e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]]);
            if (dot(n,sub(a,path[band]))<0) n=n.map(v=>-v);
        }
        const shine=Math.max(...lights.map(way=>dot(n,way)));
        return ink.find(([least])=>shine>=least)[1];
    });
}

function sculpture(k, {piece,finish}) {
    const {plinth:[x,y,h],limbs}=pieces[piece], spans=limbs.reduce((n,v)=>n+v.length-1,0);
    k.box([.4-x,.4-y,0],[x-.4,y-.4,.4],132);
    k.box([-x,-y,.25],[x,y,h],(band,side)=>side<0 ? 'top' : band===1 ? 'side' : 'edge',.35);
    // The art looks along the diagonal, so the limbs lie across it.
    const steps=Math.floor((90-7*limbs.length)/spans);
    k.at([0,0,0],-45,()=>limbs.forEach(joints=>limb(k,joints,steps,finishes[finish])));
}

// One crate for the whole game. Only faces that can be seen are drawn, since
// thousands are stacked in the warehouses.
const half=9.9, high=9.95;
function crate(k) {
    const R=half, H=high, sunk=.75, post=1.9, rail=1.1, I=R-sunk, L=H-.4, gap=.14;
    const middle=[0,0,H/2], quad=(ink,...points)=>k.face(points,middle,ink);
    const planks=['pale','warm','pale','dull','warm'];
    quad('frame',[-R,-R,0],[R,-R,0],[R,R,0],[-R,R,0]);
    for (let turn=0;turn<4;turn++) k.at([0,0,0],turn*90,()=>{
        const P=R-post, c=.3;
        // Boards with dark joints between them.
        for (let i=0;i<4;i++) {
            const step=(H-2*rail)/4, z=rail+i*step, Z=z+step;
            quad(planks[i+turn&3],[-P,I,z],[P,I,z],[P,I,i<3 ? Z-gap : Z],[-P,I,i<3 ? Z-gap : Z]);
            if (i<3) quad('joint',[-P,I,Z-gap],[P,I,Z-gap],[P,I,Z],[-P,I,Z]);
        }
        // Corner post with its edge planed off.
        quad('post',[P,R,0],[R-c,R,0],[R-c,R,H],[P,R,H]);
        quad('post',[-P,R,0],[c-R,R,0],[c-R,R,H],[-P,R,H]);
        quad('frame',[R-c,R,0],[R,R-c,0],[R,R-c,H],[R-c,R,H]);
        for (const s of [-1,1]) k.face([[s*P,I,rail],[s*P,R,rail],[s*P,R,H-rail],[s*P,I,H-rail]],[s*R,R,H/2],'post');
        // Rails between the posts.
        quad('frame',[-P,R,0],[P,R,0],[P,R,rail],[-P,R,rail]);
        quad('frame',[-P,R,H-rail],[P,R,H-rail],[P,R,H],[-P,R,H]);
        k.face([[-P,I,rail],[P,I,rail],[P,R,rail],[-P,R,rail]],[0,R,0],'frame');
        k.face([[-P,I,H-rail],[P,I,H-rail],[P,R,H-rail],[-P,R,H-rail]],[0,R,H],'frame');
        // The lid's border.
        k.face([[-R,R,H],[R,R,H],[P,P,H],[-P,P,H]],middle,'frame');
        k.face([[-P,P,H],[P,P,H],[P,P,L],[-P,P,L]],[0,R,L],'frame');
        brace(([u,v,o])=>[u,I+o*(sunk-.1),v],P,rail,H-rail,1.25);
    });
    const P=R-post, wide=2*P/5;
    for (let i=0;i<5;i++) {
        const y=-P+i*wide, Y=y+wide;
        quad(planks[i],[-P,y,L],[P,y,L],[P,i<4 ? Y-.22 : Y,L],[-P,i<4 ? Y-.22 : Y,L]);
        if (i<4) quad('joint',[-P,Y-.22,L],[P,Y-.22,L],[P,Y,L],[-P,Y,L]);
    }
    brace(([u,v,o])=>[u,v,L+o*(H-.06-L)],P,-P,P,1.9);

    // A bar from the upper left to the lower right of a sunken panel.
    function brace(to,u,low,top,w) {
        const across=w*1.2*(2*u)/(top-low)/k.tall, a=low===-u ? w : across;
        const outline=[[-u,top],[a-u,top],[u,low+w],[u,low],[u-a,low],[-u,top-w]];
        const inside=to([0,(low+top)/2,-1]);
        k.face(outline.map(([p,q])=>to([p,q,1])),inside,'brace');
        for (const [p,q] of [[1,2],[4,5]]) {
            const [e,f]=[outline[p],outline[q]];
            k.face([to([...e,0]),to([...f,0]),to([...f,1]),to([...e,1])],to([0,(low+top)/2,.5]),'joint');
        }
    }
}
// Each box is [x, y, z, yaw].
export const crates=(k,boxes)=>boxes.forEach(([x,y,z,yaw])=>k.at([x,y,z],yaw,()=>crate(k)));

const pine={pale:169,warm:170,dull:169,post:173,frame:174,brace:174,joint:180};
const olive={pale:141,warm:142,dull:141,post:117,frame:117,brace:118,joint:135};
const single=[[0,0,0,6]], askew=[[0,0,0,6],[0,0,high,-13]], stepped=[[-1.25,1.25,0,0],[.75,-.75,high,0]];
const left=[[-.2,.2,0,0],[-1.4,.6,high,0]], right=[[.75,-.75,0,0],[-.25,.25,high,0]], square=[[0,0,0,6],[0,0,high,0]];
const stack=(shape,look=pine)=>({at:[12,12,0],yaw:0,shape,look});

const grey={side:123,edge:232,top:127}, dark={side:239,edge:235,top:129}, warm={side:235,edge:232,top:20};
const work=(piece,finish,at,look=grey,scale=1)=>({at,yaw:0,scale,shape:{piece,finish},look});

export default [
    {name:'Celadon urn',build:urn,tags:{'02F17':{at:[11,12]},'04F30':{at:[15.4,13.6],scale:.72}}},
    {name:'Porcelain vase',build:porcelain,tags:{'06F17':{at:[14.2,14.8]}}},
    {name:'Marble bust',build:bust,tags:{'06F3':{at:[12,11],yaw:0}}},
    {name:'Sculpture',build:sculpture,tags:{
        '06F38':work('curl','black',[11.3,11.7]),
        '06F49':work('crook','black',[12,13]),'36F31':work('crook','black',[12,13]),
        '06F50':work('lovers','black',[12.9,14.9],dark,.86),
        '06F42':work('leap','bronze',[11.5,11.5]),
        '06F45':work('embrace','bronze',[10.7,12.1],grey,.94),
        '06F46':work('arch','bronze',[12,13]),
        '06F47':work('reach','bronze',[12,13]),
        '06F48':work('torso','bronze',[12.3,13.3],grey,.82),
        '36F28':work('spheres','bronze',[11.5,12.8],warm),
    }},
    {name:'Wooden crates',build:crates,grain:true,tags:{
        '21F11':stack(askew),'22F158':stack(askew),'21F12':stack(stepped),'22F159':stack(stepped),'21F13':stack(left),
        '21F14':stack(right),'21F15':stack(square),'22F162':stack(square),'27F141':stack(square),
        '21F18':stack(single),'22F165':stack(single),'37F95':stack(right,olive),'37F96':stack(square,olive),
    }},
];

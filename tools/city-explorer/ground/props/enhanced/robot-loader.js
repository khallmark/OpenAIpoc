// A low green loader driven by a red robot, built into its seat. It stands in
// four facings, and one of them also comes with a mast and a fork. The rear half
// is shared by the plain loader and the fork loader, so those come as halves.
// The nose points down the x axis, and the middle of both tiles is the origin.
import {circle} from './parts.js';
import {pieces} from './vehicle-tiles.js';

const mirror=draw=>[-1,1].forEach(draw);
// A plain block. k.box would round every edge.
const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,z],[X,z],[X,Z],[x,Z]],'y',y,Y,ink);

// [length, half width, top]. One section of the port holds 26 of these, so
// every part uses as few sides as its size allows.
const hull=[[-9.6,5.7,2.4],[-7.4,6.5,5.2],[-3,7.2,7.3],[3,7.6,8.1],[9.5,7.6,7.9],[15.5,6.9,5.5],[20,5.6,2.4]];
const rib=([x,w,top])=>{
    const half=[[w,.4],[w,top*.52],[w*.86,top*.84],[w*.42,top]];
    return [...half,...half.map(([y,z])=>[-y,z]).reverse()].map(([y,z])=>[x,y,z]);
};

function ball(k,[x,y,z],[a,b,c],ink,sides=8,rows=5) {
    k.loft(Array.from({length:rows-1},(_,i)=>{
        const t=((i+1)/rows-.5)*Math.PI;
        return circle(sides,u=>[x+a*Math.cos(t)*Math.cos(u),y+b*Math.cos(t)*Math.sin(u),z+c*Math.sin(t)]);
    }),ink);
}
// A bar along the side without the face that lies on the floor.
function bar(k,outline,y,Y,ink) {
    const at=(i,v)=>[outline[i][0],v,outline[i][1]], n=outline.length, mid=[0,1].map(j=>outline.reduce((sum,p)=>sum+p[j],0)/n);
    for (let i=1;i<n;i++) k.face([at(i,y),at((i+1)%n,y),at((i+1)%n,Y),at(i,Y)],[mid[0],(y+Y)/2,mid[1]],ink);
    for (const v of [y,Y]) k.face(outline.map((_,i)=>at(i,v)),[mid[0],(y+Y)/2,mid[1]],ink);
}

function driver(k) {
    const x=8.6, drum=(rows,ink)=>k.loft(rows.map(([r,h])=>circle(8,a=>[x+r*Math.cos(a),r*Math.sin(a),h])),ink,{caps:false});
    drum([[4.1,7.1],[2.8,8.6]],'teal');
    drum([[2.9,8.3],[2.7,9.7]],'white');
    ball(k,[x,0,11.3],[3.4,3.8,2.15],'red');
    // The helmet has a dark visor across the front.
    ball(k,[x,0,14],[2.6,2.6,1.55],'red');
    const visor=[13.6,14.35].map(h=>[-.95,-.4,.4,.95].map(a=>[x-2.72*Math.cos(a),2.72*Math.sin(a),h]));
    for (let i=1;i<4;i++) k.face([visor[0][i-1],visor[0][i],visor[1][i],visor[1][i-1]],[x,0,14],'visor');
    // One hand is raised on a lever and the other rests on a low one.
    for (const [side,hand] of [[1,[1.4,3.4,12.2]],[-1,[2,-2.6,10.2]]]) {
        k.loft([[x-.4,side*3.4,12],[x-3.2,side*4.4,10.1],[hand[0],hand[1],hand[2]-.2]].map(([u,v,w])=>[[u,v-.65,w],[u,v,w-.45],[u,v+.65,w],[u,v,w+.45]]),'white',{caps:false});
        ball(k,hand,[.9,.9,.85],'yellow',5,3);
        k.loft([[hand[0]-.2,hand[1]*.9,7],[hand[0],hand[1],hand[2]-.3]].map(([u,v,w])=>circle(3,a=>[u+.4*Math.cos(a),v+.4*Math.sin(a),w])),'dark',{caps:false});
    }
}

function loader(k) {
    k.loft(hull.map(rib),'green',{open:true});
    mirror(side=>{
        const out=side*9.05;
        // A white rail runs back from the nose roller into a grooved guard.
        bar(k,[[-9.6,.4],[9,.4],[9,2.3],[-9.6,2.5]],side*7.2,side*9,'white');
        bar(k,[[8.5,.4],[20.6,.4],[21.4,4.7],[11.4,4.4],[8.5,2.32]],side*7.2,side*9,'white');
        for (const z of [1.7,3]) k.face([[12,out,z],[20.2,out,z],[20.2,out,z+.35],[12,out,z+.35]],[16,0,z],'groove');
        const disc=(r,v)=>circle(8,a=>[-9.4+r*Math.cos(a),side*v,1.75+r*Math.sin(a)/k.tall]);
        k.loft([disc(2.4,5.6),disc(2.4,9.3)],'white',{caps:false});
        for (const [v,inside] of [[9.3,0],[5.6,9]]) k.face(disc(2.4,v),[-9.4,side*inside,1.75],'white');
        k.face(disc(1.4,9.38),[-9.4,0,1.75],'green');
    });
    driver(k);
}

function fork(k) {
    mirror(side=>{
        k.prism([[-23.7,.2],[-10,.2],[-10,1.2],[-23.7,.55]],'y',side*6.7-1.1,side*6.7+1.1,'white');
        block(k,[-11.2,side*6.7-1.1,.2],[-9.6,side*6.7+1.1,3.4],'white');
        block(k,[-9.8,side*6.9-.55,2],[-8.6,side*6.9+.55,17.3],'white');
    });
    block(k,[-9.8,-7.45,16.5],[-8.6,7.45,17.4],'white');
    block(k,[-9.7,-6.4,3.2],[-8.9,6.4,4],'groove');
}

// Where a half stands alone, its cut end shows the works.
const cut=(k,x)=>{
    const [w,top]=[7.4,7.7];
    const ring=rib([x,w-.02,top-.02]);
    k.face(ring,[x+(x<0 ? -1 : 1),0,3],'works');
};
const half=(front,forked)=>pieces(k=>k.within(([x,y,z])=>[x+24,y+12,z],()=>{
    loader(k);
    if (forked) fork(k);
    cut(k,front ? -.02 : .02);
}));
const halves={fork:half(true,true),nose:half(true,false),rear:half(false,false)};

function draw(k,shape) {
    if (shape) halves[shape](k,[shape==='rear' ? 1 : 0,0]);
    else loader(k);
}

export default {
    name:'Robot loader',
    placed:216,
    copies:[
        {cells:{'08F43':[0,0,0],'08F42':[0,1,0]},yaw:270},
        {cells:{'08F39':[0,0,0],'08F38':[0,1,0]},yaw:90},
        {cells:{'08F45':[0,0,0],'08F44':[1,0,0]},yaw:180},
        {cells:{'05F19':[0,0,0]},shape:'fork'},
        {cells:{'08F41':[0,0,0]},shape:'nose'},
        {cells:{'05F20':[0,0,0]},shape:'rear'},
    ],
    look:{green:150,teal:225,white:230,groove:236,red:216,visor:244,yellow:249,dark:239,works:66},
    surface:key=>({green:'paint',red:'paint',teal:'paint',white:'paint',visor:'glass',works:'matte'})[key] ?? 'plastic',
    soft:true,
    build:draw,
};

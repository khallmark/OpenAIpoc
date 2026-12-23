// A bomb launcher under a scaled hull cover, four tiles long with the muzzle
// toward +x. Closed, the cover lies over the cradle; open, both tip upward.
import {circle} from './parts.js';
import {tall} from '../../shapes.js';
import {hide, hides, skin, slice} from './ufo-parts.js';

const mirror=draw=>[-1,1].forEach(draw);

function frame(k) {
    mirror(m=>{
        k.box([8,12+m*8.6-.8,.8],[88,12+m*8.6+.8,3.8],'steel');
        for (let x=13;x<88;x+=10) k.box([x-.6,12+m*9.4-.2,2],[x+.6,12+m*9.4+.2,2.7],'bolt');
    });
    for (const x of [8,27,46,65,86.4]) k.box([x,4.2,1],[x+1.6,19.8,3.6],'steel');
}

// An open steel band round the bomb, along the axis of the cradle.
function band(k,x,X,r,wall) {
    const ring=(u,d)=>circle(16,a=>[u,d*Math.cos(a),d*Math.sin(a)]);
    k.loft([ring(x,r),ring(x+.6,r+.4),ring(X-.6,r+.4),ring(X,r)],'chrome',{caps:false});
    const inner=[ring(x,r),ring(x+.5,r-wall),ring(X-.5,r-wall),ring(X,r)];
    for (let i=1;i<4;i++) for (let j=0;j<16;j++) {
        const n=(j+1)%16, quad=[inner[i-1][j],inner[i-1][n],inner[i][n],inner[i][j]], mid=[0,1,2].map(c=>quad.reduce((sum,p)=>sum+p[c],0)/4);
        k.face(quad,[mid[0]+(i===1 ? 9 : i===3 ? -9 : 0),mid[1]*1.8,mid[2]*1.8],i===2 ? 'dark' : 'chrome');
    }
}
function cradle(k,[x,z],tilt) {
    const [c,s]=[Math.cos(tilt),Math.sin(tilt)];
    k.within(([u,v,w])=>[x+u*c-w*s,12+v,z+(u*s+w*c)/tall],()=>{
        band(k,0,7,8,1.1);
        band(k,33,39,7.4,1);
        mirror(m=>k.tube([[4,m*6.6,-4.4],[36,m*6.2,-4]],.8,'steel',4));
    });
}

// Rows of scales. `line` gives the ridge height along x, `sag` how far the sides hang.
function cover(k,x,X,rows,line,sag,half) {
    const arc=[-1,-.78,-.52,-.26,0,.26,.52,.78,1];
    const ring=(u,lift)=>{
        const z=line(u), h=sag(u), w=half(u);
        return [...arc.map(t=>[u,12+t*w,z-h*t*t+lift]),...[.9,.45,-.45,-.9].map(t=>[u,12+t*w,z-h*t*t-.75])];
    };
    const rings=[];
    for (let i=0;i<rows;i++) rings.push(ring(x+(X-x)*i/rows,.35),ring(x+(X-x)*(i+.96)/rows,-.05));
    skin(k,rings,(at,j)=>j>=0 && j<8 ? hide(at>>1,j) : 'edge');
}

function closed(k) {
    frame(k);
    cradle(k,[4.5,9.4],0);
    const fall=u=>Math.max(0,(u-46)/45);
    cover(k,3,91,17,u=>19-13.2*fall(u)**1.9-1.2*Math.max(0,(14-u)/14),u=>5.4-3.6*fall(u),u=>10.2);
}

const tilt=.27;
function open(k) {
    frame(k);
    cradle(k,[7,15.3],tilt);
    cover(k,.6,70,14,u=>21.6+16.6*Math.sin((u+4)/74*Math.PI/2)**1.15,()=>4.6,()=>10.6);
    mirror(m=>{
        // Legs hold the tail; pistons lift the front band.
        k.tube([[14,12+m*8.2,3.4],[10,12+m*8.6,14.6]],.9,'steel',4);
        k.tube([[26,12+m*8.2,3.4],[34,12+m*8.2,11.4]],1.1,'steel',4);
        k.tube([[34,12+m*8.2,11.4],[43,12+m*7.8,20.4]],.65,'chrome',4);
        k.tube([[43,12+m*7.2,21.6],[41,12+m*8,29.4]],.7,'steel',4);
    });
    // The blast plate curls up in front of the muzzle.
    const curl=[[82,3.8],[87,4.6],[91,7.4],[93.4,11.6],[94.6,17.4]];
    k.loft([...curl.map(([x,z])=>[[x,3.6,z],[x,20.4,z],[x-.9,20.4,z+.6],[x-.9,3.6,z+.6]])],'plate');
}

const bodies={closed,open};
const draw=(k,{state,cell})=>cell ? slice(k,'bomb launcher '+state,bodies[state],cell) : k.within(([x,y,z])=>[x-48,y-12,z],()=>bodies[state](k));
// Sprites in map order along one axis, from tile `first` of floor `z`.
const row=(axis,tags,z=0,first=0)=>Object.fromEntries(tags.map((tag,i)=>[tag,axis==='x' ? [first+i,0,z] : [0,first+i,z]]));
const piece=(tag,i)=>({cells:{[tag]:[0,0,0]},at:[0,0,0],shape:{state:'closed',cell:[i,0,0]}});

export default {
    name:'Hull bomb launcher',
    placed:70,
    copies:[
        {cells:row('x',['55F219','55F218','55F217','55F216']),at:[48,12,0],yaw:180,shape:{state:'closed'}},
        // UFO 5 and UFO 8 share the last sprite of the one that points to +x.
        ...['55F211','55F210','55F209','55F208'].map(piece),...['58F222','58F221','58F220'].map(piece),
        {cells:{...row('y',['55F237','55F236','55F235','55F234']),...row('y',['55F233','55F232','55F231'],1,1)},at:[12,48,0],yaw:270,shape:{state:'open'}},
        {cells:{...row('y',['55F251','55F250','55F249','55F248']),...row('y',['55F247','55F246','55F245'],1)},at:[12,48,0],yaw:90,shape:{state:'open'}},
        {cells:{...row('x',['58F229','58F228','58F227','58F226']),...row('x',['58F225','58F224','58F223'],1)},at:[48,12,0],shape:{state:'open'}},
    ],
    look:{...hides,hide:203,rust:89,steel:28,bolt:234,chrome:234,plate:236,dark:243},
    surface:key=>key in hides ? 'leather' : key==='chrome' ? 'chrome' : key==='dark' ? 'matte' : 'steel',
    build:draw,
};

// A green dinosaur suit wearing an advertising board, with its tail in the cell
// behind. The two sprites mirror each other. Drawn from the corner of the front
// cell, facing +y.
import {limb} from './parts.js';
import {bars} from './shop-letters.js';

const T=1.633;
function mascot(k) {
    const run=(points,n,ink='skin',sides=12)=>limb(k,points.map(([x,y,z,r])=>[x,y,z*T,r]),n,ink,sides);
    // From the back of the skull down the spine to the tip of the tail.
    run([[11,16.4,15.7,1.7],[13,15.4,15.2,2],[14.7,14.4,13.5,2.9],[15.7,13.9,10.8,3.9],[15.4,12.8,8,4.1],[16.1,9.6,6,3],[17.6,4.6,4.9,2],[18.3,-1.6,4.6,1.5],[18.4,-7.5,5.2,1.1],[17.7,-12,6.3,.75],[16,-14.6,6.8,.4]],22);
    // The head, with a jaw that hangs open a little.
    run([[11.7,16.2,16.1,1.9],[10.4,17.4,16.15,2.15],[9.2,18.8,15.8,1.75],[8.4,19.9,15.5,1.2]],7);
    run([[11,16.9,15,1.4],[9.7,18.4,14.6,1.15],[8.9,19.5,14.35,.8]],4,'belly',8);
    for (const [x,y] of [[8.5,17.3],[10.9,19]]) {
        k.ball([x,y,16.75],[.62,.62,.42],'eye',{sides:8,rows:5});
        k.box([x-.5,y+.4,16.6],[x-.1,y+.72,17],'dark');
    }
    // Plates down the back.
    for (const [x,y,z,s] of [[14.4,12.9,16,.8],[16.1,11.3,14.2,1.1],[17,10.1,11.6,1.2],[16.8,8.4,9,1.1],[17.2,5.6,7,.9],[18,1.6,6.1,.75],[18.5,-3,5.8,.6],[18.4,-7.4,6,.45]])
        k.loft([[[x-.35,y+s,z-s],[x+.35,y+s,z-s],[x+.35,y-s,z-s],[x-.35,y-s,z-s]],[[x-.05,y-s*.5,z+s*.7],[x+.05,y-s*.5,z+s*.7],[x+.05,y-s*.7,z+s*.7],[x-.05,y-s*.7,z+s*.7]]],'plate');
    // One leg strides out beside the board, the other stays behind it.
    for (const [hip,knee,ankle,foot] of [[[16.6,13.4,7,3],[19,15.6,4.6,2.3],[18.4,15,2,1.4],[19,17.4,.75,1.35]],[[12.4,13.6,7,2.9],[10,15.4,4.5,2.2],[9.4,14.4,2,1.4],[9,16.6,.75,1.35]]]) {
        run([hip,knee,ankle],7);
        run([[ankle[0],ankle[1]-.3,1,1.1],foot,[foot[0],foot[1]+1.4,.6,.9]],4,'skin',8);
        for (const s of [-1,0,1]) k.lathe([[.42,.15],[.42,.7],[0,1.1]],'claw',{at:[foot[0]+s*.85,foot[1]+2],sides:3});
    }
    // Short arms: one steadies the board, the other waves past its far edge.
    run([[16.6,16,12.4,1.3],[18.2,17.8,10.4,1.05],[16,19.2,8.2,.85],[14.6,20,7.8,.8]],6,'skin',8);
    run([[12.2,16.4,12.4,1.3],[8,18,10.6,1],[4.4,19.2,9.4,.85],[2.6,20.6,9.9,.7]],6,'skin',8);
    for (const [x,y,z] of [[2.1,20.7,10.3],[1.7,21.1,9.8],[2.2,21.5,9.5],[14.3,20.9,8.3],[13.8,21,7.6]]) k.box([x-.35,y-.35,z-.22],[x+.35,y+.35,z+.22],'claw');

    // The board, with a pink ice, two lines of print and the dinosaur itself.
    k.box([4.6,19.9,.4],[14,21.1,14.7],'board',.2);
    const on=([u,v,d])=>[4.6+u,21.1+d,.4+v/T];
    bars(k,[[[.5,.5],[8.9,.5],[8.9,22.8],[.5,22.8],[.5,.5]]],{to:on,t:.6,depth:.25,ink:'frame',side:'frame'});
    const flat=(points,ink,o=.06)=>k.face(points.map(([u,v])=>on([u,v,o])),on([4,10,-5]),ink);
    const round=(x,y,a,b)=>Array.from({length:14},(_,i)=>[x+a*Math.cos(i*Math.PI/7),y+b*Math.sin(i*Math.PI/7)]);
    flat(round(4.7,18.6,2.5,2.5),'pink');
    flat([[3,17.4],[6.4,17.4],[4.7,13.8]],'cone',.09);
    for (const [v,w] of [[12.4,3.2],[10.2,2.6]]) flat([[4.7-w,v-.55],[4.7+w,v-.55],[4.7+w,v+.55],[4.7-w,v+.55]],'print');
    flat(round(4.7,3.6,3,2.8),'skin'); flat(round(5.2,3.2,1.6,1.9),'belly',.09);
    flat(round(3.6,6.9,1.7,1.3),'skin',.09); flat(round(3,7.2,.35,.35),'eye',.12);
}

const looks={skin:153,belly:152,plate:154,eye:230,dark:244,claw:230,board:158,frame:96,pink:186,cone:114,print:216};
export default {
    name:'Dinosaur mascot',
    placed:12,
    copies:[{cells:{'12F138':[0,0,0],'12F137':[0,1,0]},at:[0,24]},{cells:{'12F140':[0,0,0],'12F139':[1,0,0]},at:[24,0],shape:{mirror:true}}],
    look:looks,
    surface:key=>({skin:'fabric',belly:'fabric',plate:'fabric',eye:'glaze',dark:'glaze',claw:'plastic',cone:'paint'})[key] ?? 'paint',
    soft:true,
    build:(k,shape)=>shape?.mirror ? k.within(([x,y,z])=>[y,x,z],()=>mascot(k)) : mascot(k),
};

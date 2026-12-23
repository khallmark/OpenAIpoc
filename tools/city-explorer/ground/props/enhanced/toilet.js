import {circle, relief} from './parts.js';
import {pick} from './surface.js';

// A pedestal pan with a rolled rim, a hinged seat and a raised lid.
export function pan(k) {
    const oval=[1,1.15], bowl={at:[0,2.3],sides:12,squash:oval};
    // One smooth skin runs from the flared foot over the rolled rim into the trap.
    k.lathe([[3.05,0],[3.2,.12],[3.05,.32],[2.45,.85],[2.2,1.4],[2.3,2.1],[2.75,2.75],[3.45,3.35],[4,3.85],[4.35,4.25],
        [4.45,4.5],[4.35,4.62],[4.05,4.64],[3.55,4.45],[3.05,4.05],[2.6,3.6],[2.15,3.15]],'bowl',bowl);
    k.lathe([[2.17,3.12],[1.2,3.12],[0,3.12]],'water',bowl);
    // The seat is a rounded ring that dips where you sit.
    k.lathe([[4.25,4.6],[4.8,4.64],[4.95,4.82],[4.7,5],[4,5.08],[3.45,5],[3.25,4.8],[3.5,4.66]],'seat',bowl);
    // The outlet bends down behind the pedestal and swells where it meets the floor.
    k.tube([[0,-.6,1.9],[0,-2.4,2.3],[0,-3.9,2.1],[0,-4.6,1.3],[0,-4.75,.5],[0,-4.75,0]],[1.15,1.3,1.3,1.3,1.45,1.45],'bowl',10);

    // The raised lid is a domed shell leaning back from two hinges.
    const lean=13*Math.PI/180, c=Math.cos(lean), s=Math.sin(lean);
    k.within(([x,y,z])=>[x,-2.7-(y+5)*s+z*c,5+((y+5)*c+z*s)/k.tall],()=>
        k.lathe([[0,-.42],[3.9,-.36],[4.25,-.12],[4.3,.15],[4.05,.38],[3.5,.36],[2.4,.12],[0,.1]],'seat',{sides:12,squash:oval}));
    for (const x of [-1.7,1.7]) {
        k.box([x-.55,-3.25,4.45],[x+.55,-2.3,4.75],'metal',.2);
        k.tube([[x-.5,-2.75,5.05],[x+.5,-2.75,5.05]],.32,'metal',8);
    }
}

// The pan under a panelled high cistern with a pull chain.
function toilet(k) {
    pan(k);
    // The cistern: a panelled tank under an overhanging lid with a lip.
    k.box([-4.3,-7.4,13.2],[4.3,-4.1,17.1],'tank',.5);
    relief(k,[-3.7,13.75],[3.7,16.55],[[0,-4.2],[0,-4.05],[.25,-3.92],[.55,-3.92],[.75,-4.02]],'tank');
    k.box([-4.6,-7.4,16.95],[4.6,-3.8,17.55],'cap',.35);
    k.box([-4.4,-7.4,17.5],[4.4,-4,17.8],'cap',.25);
    // The flush pipe drops from a nut and bends into the pan.
    k.lathe([[.85,13.25],[.85,12.95],[.6,12.85]],'pipe',{at:[0,-5.8],sides:6});
    k.tube([[0,-5.8,12.9],[0,-5.8,5],[0,-5.65,4.3],[0,-5.1,3.75],[0,-4.3,3.5],[0,-1.9,3.5]],.5,'pipe',6);
    k.tube([[0,-2.6,3.5],[0,-1.9,3.5]],.68,'pipe',8);

    pullChain(k);
}

// The lever pivots on a boss and carries a chain of real links.
export function pullChain(k) {
    k.tube([[4.1,-5.8,16.2],[4.5,-5.8,16.2]],.45,'chain',8);
    k.tube([[4.4,-5.8,16.2],[6.6,-5.8,16.25],[7,-5.8,16.05],[7,-5.8,15.75]],.2,'chain',6);
    for (let i=0;i<9;i++) {
        const z=15.35-i*1.02, wide=i%2;
        const loop=circle(6,a=>[7+(wide ? .4*Math.cos(a) : 0),-5.8+(wide ? 0 : .4*Math.cos(a)),z+.55*Math.sin(a)]);
        k.tube([...loop,loop[0]],.14,'chain',3);
    }
    k.lathe([[0,5.25],[.3,5.3],[.55,5.5],[.62,5.85],[.5,6.2],[.25,6.55],[.18,6.75],[.28,6.85],[0,6.95]],'handle',{at:[7,-5.8],sides:6});
}

export default {
    name:'Toilet',
    surface:pick({seat:'plastic',pipe:'chrome',metal:'chrome',chain:'chrome',water:'glass'},'glaze'),
    build:toilet,
};

// A treatment bed: a steel tray on a drum, with a padded mattress, two guard
// rails, a screen across the foot and a shelf at the head. The sprite hides the
// long side under the rails and the head end, so both are plain.
// Wards hold up to 32 of these, so faces that only show from below are left out.
import {oblong, up} from '../machines.js';

// Four walls between two rectangles of [half width, near end, far end, height].
const skirt=(k,[a,b],ink)=>k.loft([a,b].map(([x,y,Y,z])=>[[-x,y,z],[x,y,z],[x,Y,z],[-x,Y,z]]),ink,{caps:false});
const plate=(k,x,X,y,Y,z,ink)=>k.face([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],[0,0,z-1],ink);

function drum(k) {
    k.lathe([[7.3,0],[6.7,.9],[5.4,2.3],[5,6.6]],'drum',{sides:5});
}

// A cushion with a beveled top edge. It always lies on something.
function cushion(k, [x,y,z], [X,Y,Z], r, ink) {
    const at=(i,h)=>oblong((X-x)/2-i,(Y-y)/2-i,r-i*.5,1).map(([a,b])=>[(x+X)/2+a,(y+Y)/2+b,h]), top=at(.6,Z);
    k.loft([at(0,z),at(0,Z-up(.6)),top],ink,{caps:false});
    k.face(top,[(x+X)/2,(y+Y)/2,z],ink);
}

function tray(k) {
    skirt(k,[[7.2,-16.2,16.2,6.2],[8,-17,17,7.4]],'side');
    skirt(k,[[8,-17,17,7.4],[8,-17,17,9.2]],'band');
    // The rim is a flat steel lip round a sunken blue floor.
    for (const s of [-1,1]) {
        plate(k,Math.min(s*8,s*7.1),Math.max(s*8,s*7.1),-17,17,9.2,'frame');
        plate(k,-7.1,7.1,Math.min(s*17,s*16.1),Math.max(s*17,s*16.1),9.2,'frame');
        k.face([[s*7.1,-16.1,9.2],[s*7.1,16.1,9.2],[s*7.1,16.1,8.5],[s*7.1,-16.1,8.5]],[s*8,0,9],'band');
        k.face([[-7.1,s*16.1,9.2],[7.1,s*16.1,9.2],[7.1,s*16.1,8.5],[-7.1,s*16.1,8.5]],[0,s*17,9],'band');
    }
    plate(k,-7.1,7.1,-16.1,16.1,8.5,'band');
    // The mattress is dark below its cover, and the head cushion is separate.
    k.loft([8.5,9.55].map(z=>[[-4.4,-15,z],[6.2,-15,z],[6.2,15,z],[-4.4,15,z]]),'under',{caps:false});
    plate(k,-4.4,6.2,-15,15,9.55,'under');
    cushion(k,[-5,-6.6,9.5],[6.8,15.6,10.3],1.2,'pad');
    cushion(k,[-5,-15.6,9.5],[6.8,-7,10.7],1.6,'pillow');
}

// The console leans out over the foot, so its screen faces up a little.
function console(k) {
    const y=z=>19.2-(z-4.9)*.36, on=(x,z,out=0)=>[x,y(z)+out,z];
    k.prism([[16.6,5.6],[17.4,4.9],[y(4.9),4.9],[y(9.3),9.3],[16.6,9.3]],'x',-8,8,'frame');
    const panel=(x,X,z,Z,out,ink)=>k.face([on(x,z,out),on(X,z,out),on(X,Z,out),on(x,Z,out)],[0,0,7],ink);
    panel(-7.1,2.6,5.5,8.9,.06,'side');
    panel(-6.5,2,5.9,8.5,.14,'screen');
    // One plain trace across the glass.
    const trace=[[-6,7],[-4.4,7],[-3.7,8.1],[-2.9,6.3],[-2.2,7],[1.5,7]];
    for (let i=1;i<trace.length;i++) {
        const [[x,z],[X,Z]]=[trace[i-1],trace[i]];
        k.face([on(x,z-.12,.2),on(X,Z-.12,.2),on(X,Z+.12,.2),on(x,z+.12,.2)],[0,0,7],'trace');
    }
    panel(3.3,3.9,5.1,9.1,.06,'band');
    panel(4.6,7.4,5.6,7.4,.06,'side');
    panel(5.2,6.8,6,7,.14,'screen');
}

const rail=(k,y,Y)=>k.tube([[-7.5,y,9],[-7.5,y+.4,11.6],[-7.5,Y-.4,11.6],[-7.5,Y,9]],.36,'rail',3);

function shelf(k) {
    const outline=[[2.5,-20.8],[10.6,-20.8],[10.8,-17.4],[4.4,-10.2],[2.5,-10.2]];
    k.loft([4.9,5.3].map(z=>outline.map(([x,y])=>[x,y,z])),'band',{caps:false});
    k.face(outline.map(([x,y])=>[x,y,5.3]),[5,-16,5],'frame');
    k.prism([[2.8,-15.6],[4.4,-15.6],[4.4,-13],[2.8,-13]],'z',5.2,6.3,'side');
    // A small glass jar stands on the open corner.
    k.lathe([[1.1,5.3],[1.1,6.7],[.7,7]],'rail',{at:[8.6,-17.2],sides:2});
    k.lathe([[.8,7],[0,7.2]],'pillow',{at:[8.6,-17.2],sides:2});
}

function bed(k, shape) {
    // The same bed also comes with its rails on the other side.
    k.within(([x,y,z])=>[shape==='mirrored' ? -x : x,y,z],()=>{
        drum(k);
        tray(k);
        console(k);
        rail(k,-16.4,-1.4);
        rail(k,.4,15.4);
        shelf(k);
    });
}

export default {
    name:'Treatment bed',
    placed:95,
    copies:[
        {cells:{'03F250':[0,0,0],'03F249':[0,1,0]}},
        {cells:{'03F251':[0,0,0],'03F252':[1,0,0]},yaw:270,shape:'mirrored'},
    ],
    look:{frame:24,band:105,side:104,under:241,pad:22,pillow:17,rail:97,screen:103,trace:224,drum:234},
    surface:key=>({pad:'fabric',pillow:'fabric',under:'fabric',screen:'glass',trace:'plastic',drum:'steel',rail:'chrome',frame:'steel'})[key] ?? 'paint',
    build:bed,
};

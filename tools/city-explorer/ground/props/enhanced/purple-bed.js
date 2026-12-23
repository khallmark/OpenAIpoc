// A low modern bed over four cells: a plain purple cover, a red headboard with
// brass studs and a gilded foot rail. The back and the far side are inferred.
import {knob, mirror, plank} from './bed-parts.js';

const W=14.3, L=19.6;

function bed(k) {
    mirror(s=>mirror(t=>plank(k,[s*(W-1.6)-.7,t*(L-1.8)-.7,0],[s*(W-1.6)+.7,t*(L-1.8)+.7,2.9],'leg')));
    plank(k,[-W+.3,-L+1,2.7],[W-.3,L-.4,4.9],'frame');
    plank(k,[-W+.05,-L+1,4.4],[W-.05,L-.4,4.85],'edge');

    // Foot rail: a red band between two gilded moldings.
    plank(k,[-W,L-.6,2.7],[W,L,5],'red');
    for (const z of [2.6,4.5]) plank(k,[-W-.1,L-.5,z],[W+.1,L+.25,z+.6],'gold');
    for (let i=0;i<7;i++) knob(k,[-W+1.4+i*(2*W-2.8)/6,L+.02,3.85],.55,'gold',{sides:4,rows:2});

    k.box([-W+.1,-L+4.4,4.8],[W-.1,L-.2,6.2],'cover',.55);
    // A full-width bolster rises to the headboard.
    const outline=[[-L+.9,4.8],[-L+.9,8.2],[-L+1.4,8.55],[-L+2.1,8.45],[-L+4.6,6.8],[-L+5.3,6.2],[-L+5.4,4.8]];
    k.prism(outline,'x',-W+.1,W-.1,'cover');
    k.face([[-W+.6,-L+5.3,6.24],[W-.6,-L+5.3,6.24],[W-.6,-L+5.6,6.24],[-W+.6,-L+5.6,6.24]],[0,0,0],'crease');

    plank(k,[-W-.1,-L,0],[W+.1,-L+.9,10.6],'red');
    k.box([-W-.2,-L-.1,10.4],[W+.2,-L+1,10.9],'cap',.15);
    for (const x of [-.82,-.42,0,.42,.82]) knob(k,[x*W,-L+.95,9.55],.65,'gold',{sides:6,rows:3});
}

export default {
    name:'Purple bed',
    placed:18,
    copies:['14F64 14F65 14F66 14F67','15F135 15F136 15F137 15F138'].map(tags=>({
        cells:Object.fromEntries(tags.split(' ').map((tag,i)=>[tag,[i&1,i>>1,0]])),at:[25,24.2]})),
    look:{leg:89,frame:78,edge:89,red:15,cap:163,gold:212,cover:4,crease:5},
    surface:key=>({leg:'wood',frame:'paint',edge:'wood',red:'paint',cap:'paint',gold:'gold'})[key] ?? 'fabric',
    build:bed,
};

// An eight-sided gaming table on a pedestal, four tiles in all. Every side is a
// station: a sloping desk of keys, a small upright display, and a pale fin on
// each side of it. The sprite shows the front ones; the rest repeat them.
import {quad, picture, slope} from '../machines.js';

const step=Math.PI/4, corner=1/Math.cos(step/2);
const ring=(r,z,sides=8)=>Array.from({length:sides},(_,i)=>{
    const a=(i+.5)*step;
    return [r*corner*Math.cos(a),r*corner*Math.sin(a),z];
});

// Two kinds of desk take turns round the table.
const desks=[
    ['ttttttt','tytotyt','ttttttt','totytot','ttttttt'],
    ['pppppp','pwkwkp','pkwkwp','pwkwkp','pppppp'],
];
const keys={t:115,y:245,o:214,p:221,w:222,k:240};
const shows=[['yoyoyo','oyyoyy'],['gkrykg','kgkwrk']], lights={y:245,o:214,g:152,k:240,r:216,w:230};

function island(k) {
    // Pedestal with a dark panel on each side, spreading under the table.
    k.loft([ring(11.6,0),ring(11.6,8.4),ring(12.6,8.8),ring(19.4,9.9)],b=>b<1 ? 'pedestal' : 'under',{caps:false});
    k.loft([ring(19.4,9.9),ring(19.8,10),ring(19.8,12.4),ring(19.9,12.5),ring(19.9,12.9),ring(19.2,13)],b=>b<3 ? 'skirt' : 'edge',{caps:false});
    k.loft([ring(19.2,13),ring(9.4,14.4),ring(8.4,16.3),ring(5.2,16.6)],b=>b===0 ? 'desk' : 'shell',{caps:false});
    for (let i=0;i<8;i++) k.at([0,0],i*45,()=>{
        // Here the station faces +y.
        for (const x of [-3,0,3]) k.face([[x-1.1,11.65,.8],[x+1.1,11.65,.8],[x+1.1,11.65,7.8],[x-1.1,11.65,7.8]],[x,0,4],'panel');
        for (let n=0;n<8;n++) {
            const x=-7.1+n*2.03;
            k.loft([10.15,12.3].map(z=>[[x-.55,19.75,z],[x-.4,20,z],[x+.4,20,z],[x+.55,19.75,z]]),'rib',{caps:false,open:true});
        }
        slope(k,[18.9,13.05],[9.7,14.4],n=>{
            // The desk narrows toward the middle, so its picture does too.
            k.within(([x,y,z])=>[x*(1-.42*(y+n)/(2*n)),y,z],()=>picture(k,5.7,n-.5,desks[i%2],keys,.12));
        });
        slope(k,[9.4,14.4],[8.4,16.3],n=>quad(k,-3.1,-n+.25,3.1,n-.25,'edge',.05));
    });
    // One part holds all the displays. The renderer draws the old sprite for a
    // part with no faces, so every tile needs some of each animated part.
    k.moving({kind:'screen'},()=>{
        for (let i=0;i<8;i++) k.at([0,0],i*45,()=>slope(k,[9.4,14.4],[8.4,16.3],n=>picture(k,2.7,n-.45,shows[i%2],lights,.15)));
    });
    // Fins from the rim to the middle, rising inward.
    for (let i=0;i<8;i++) k.at([0,0],i*45+22.5,()=>
        k.loft([[20.5,13,.35,.5],[16,14.2,.75,1.2],[10.4,16.1,1,1.5],[7,16.8,.7,.9]].map(([y,top,a,b])=>[[-b,y,13],[-a,y,top-.3],[0,y,top],[a,y,top-.3],[b,y,13]]),'fin'));
    // A turret of colored lamps.
    k.lathe([[5.2,16.4],[4.9,16.9],[3.4,17.1],[3.2,17.5],[0,17.6]],'edge',{sides:4});
    k.moving({kind:'lamp'},()=>{
        for (let i=0;i<8;i++) {
            const a=i*step;
            k.lathe([[.75,16.9],[.6,17.45],[0,17.6]],[216,158,152,214,191,224,216,158][i],{at:[4.2*Math.cos(a),4.2*Math.sin(a)],sides:2});
        }
        k.lathe([[1.5,17.5],[1.2,17.75],[0,17.9]],216,{sides:4});
    });
}

const cells=(set,n)=>({[`${set}F${n+3}`]:[0,0,0],[`${set}F${n+1}`]:[1,0,0],[`${set}F${n+2}`]:[0,1,0],[`${set}F${n}`]:[1,1,0]});

export default {
    name:'Gaming island',
    placed:31,
    copies:[{cells:cells('05',80)},{cells:cells('08',238)}],
    look:{pedestal:208,panel:241,under:243,skirt:168,rib:90,edge:236,desk:123,shell:237,fin:222},
    surface:key=>({rib:'wood',skirt:'wood',edge:'steel',fin:'plastic',pedestal:'paint',under:'matte'})[key] ?? 'plastic',
    build:island,
};

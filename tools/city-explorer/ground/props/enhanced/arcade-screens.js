// The lit parts of the casino and arcade machines. The library files hold the
// machines, but the renderer animates only screens and lamps drawn with `moving`,
// so these pictures lie just above the ones in the files.
import {flat, slope} from '../machines.js';

// Colored cells, joined along each row. `warp` moves the corners.
function picture(k, w, h, rows, inks, lift, warp=p=>p) {
    const dy=2*h/rows.length, dx=2*w/rows[0].length;
    rows.forEach((row,i)=>{
        for (let j=0,n;j<row.length;j=n) {
            for (n=j+1;row[n]===row[j];) n++;
            const [x,X,y,Y]=[j*dx-w,n*dx-w,h-(i+1)*dy,h-i*dy];
            flat(k,[[x,y],[X,y],[X,Y],[x,Y]].map(warp),inks[row[j]],lift);
        }
    });
}

export function slotScreen(k, shape) {
    const inks=shape==='dark' ? {b:41,w:235,y:235,d:52} : {b:99,w:230,y:158,d:36};
    slope(k,[5,10.1],[5,17.1],n=>k.moving({kind:'screen'},()=>picture(k,6.3,n-1.1,['bbwbbb','bwwbyb','bdbbwb','dbybbd'],inks,.26)));
}

// The renderer draws the old sprite for a part with no faces, so every tile
// needs some of each part: one holds all eight displays, the other all lamps.
export function islandLights(k) {
    const shows=[['yoyoyo','oyyoyy'],['gkrykg','kgkwrk']], inks={y:245,o:214,g:152,k:240,r:216,w:230};
    k.moving({kind:'screen'},()=>{
        for (let i=0;i<8;i++) k.at([0,0],i*45,()=>slope(k,[9.4,14.4],[8.4,16.3],n=>picture(k,2.7,n-.45,shows[i%2],inks,.18)));
    });
    k.moving({kind:'lamp'},()=>[216,158,152,214,191,224,216,158].forEach((ink,i)=>{
        const a=i*Math.PI/4;
        k.lathe([[.95,16.85],[.85,17.5],[.45,17.78],[0,17.85]],ink,{at:[4.2*Math.cos(a),4.2*Math.sin(a)],sides:2});
    }));
}

export const hoodedLights=k=>k.within(p=>p.map(v=>v*.95),()=>{
    slope(k,[.3,9.9],[-1.6,14.2],n=>k.moving({kind:'screen'},()=>
        picture(k,4.8,n-1,['kkwkkk','kckkrk','kkkykk','gkkkkg','ggkggg'],{k:204,w:6,c:7,r:216,y:158,g:151},.36)));
    slope(k,[4.53,15.18],[4.53,16.04],()=>k.moving({kind:'lamp'},()=>picture(k,5,.68,['oooyooo','yoyoyoy'],{o:214,y:158},.12)));
});

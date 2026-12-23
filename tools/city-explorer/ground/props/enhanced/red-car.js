// A finned 1950s sedan that covers 7 by 2 tiles. Its two sets of sprites show the
// same car facing opposite ways, so together they cover both ends, the roof and
// one side of each. The underside is inferred. Lengths run from the tail at 0 to
// the nose at 160, widths from the middle, and heights are in map units.
import {smooth} from './parts.js';

const mirror=draw=>[-1,1].forEach(draw);
const wire=(k,path,r,ink)=>k.tube(path,r,ink,3);

// [length, half width, middle height, crown of the wing, crown and gutter as a share of the width]
const shell=[[0,20.4,9,16.6,.95,.86],[3,21,9.4,16.8,.95,.84],[14,21.5,10.1,16.3,.95,.8],[29,21.8,10.8,14.6,.94,.75],[46,22,11.3,12.5,.92,.7],
    [60,22,11.4,11.5,.9,.66],[100,22,11.6,11.7,.88,.64],[115,22,11.6,12.4,.85,.6],[138,21.7,11,13.2,.82,.55],[150,21.2,10.2,13.4,.82,.53],
    [155.5,20.9,9.75,13.2,.82,.46],[158.4,20.5,9.4,13,.81,.38],[160.5,20,9.15,12.8,.8,.34]];

// Half a cross-section, from the middle of the lid round to the middle of the floor.
function section(s) {
    const [,w,middle,crown,top,gutter]=smooth(shell,s), low=Math.min(middle,crown);
    return [[0,middle+.25],[w*gutter*.55,middle+.15],[w*gutter*.88,middle],[w*gutter,low-.1],[w*(gutter+(top-gutter)*.45),low+(crown-low)*.45],
        [w*(top-.025),crown-.12],[w*top,crown],[w*(top+.03),crown-.25],[w*Math.max(.985,top+.035),Math.min(9.6,crown-1)],[w,8],[w*.995,6],[w*.985,4],
        [w*.965,2.2],[w*.92,1],[w*.8,.5],[0,.5]];
}
const flank=(s,h)=>{
    const side=section(s).slice(8,14), i=Math.max(1,side.findIndex(p=>p[1]<=h)), [a,b]=[side[i-1],side[i]];
    return a[0]+(b[0]-a[0])*(a[1]-h)/(a[1]-b[1]);
};

function bodywork(k) {
    const stations=[0,1.5,3,6,10,14,19,24,29,35,41,46,53,60,70,80,90,100,108,115,122,130,138,144,150,153,155.5,157,158.4,160.5];
    mirror(m=>{
        // The gutters beside the lids face inward, so each strip takes its side
        // from the way the section runs.
        for (let i=1;i<stations.length;i++) {
            const [s,S]=[stations[i-1],stations[i]], a=section(s), b=section(S);
            for (let j=1;j<a.length;j++) {
                const quad=[[s,...a[j-1]],[S,...b[j-1]],[S,...b[j]],[s,...a[j]]], mid=[0,1,2].map(n=>quad.reduce((sum,p)=>sum+p[n],0)/4);
                const dy=a[j][0]-a[j-1][0], dz=a[j][1]-a[j-1][1];
                k.face(quad.map(([x,y,z])=>[x,m*y,z]),[mid[0],m*(mid[1]+dz),mid[2]-dy],j>13 ? 'under' : 'paint');
            }
        }
        for (const [s,x] of [[stations[0],1],[stations.at(-1),-1]]) {
            const p=section(s).map(([y,z])=>[s,m*y,z]);
            k.face([p[0],p[1],p[2],p[3],...p.slice(9)],[s+x,m*5,5],'paint');
            k.face(p.slice(3,10),[s+x,m*18,9],'paint');
        }
        // Gilt strips along the front wings, and chrome along the fin edges.
        const crest=(from,to,ink,r)=>wire(k,Array.from({length:13},(_,i)=>{
            const s=from+(to-from)*i/12, [,w,,crown,top]=smooth(shell,s);
            return [s,m*w*(top-.01),crown+.06];
        }),r,ink);
        crest(104,150,'gilt',.22);
        crest(2,44,'chrome',.16);
        // Door gaps, a handle, and a rub strip below the belt.
        for (const s of [63,87]) for (let h=1.2;h<9.4;h+=.4) {
            const p=[[s-.14,h],[s+.14,h],[s+.14,h+.4],[s-.14,h+.4]].map(([a,b])=>[a,m*(flank(a,b)+.09),b]);
            k.face(p,[s,0,h],'gap');
        }
        wire(k,[[66,m*22.1,8.5],[66.4,m*22.5,8.6],[69.6,m*22.5,8.6],[70,m*22.1,8.5]],.22,'chrome');
        // The jet-shaped bulge on the rear wing, open at the front.
        const jet=Array.from({length:14},(_,i)=>{
            const t=i/13, s=9+t*50, r=Math.sin(Math.min(1,t*1.25)*Math.PI/2)**.8;
            return Array.from({length:14},(_,j)=>{
                const a=j*Math.PI*2/14;
                return [s,m*(20.9+2.2*r*Math.cos(a)),6.1+2.1*r*Math.sin(a)];
            });
        });
        k.loft(jet,(band,side)=>side<0 && band ? 'gap' : 'paint');
        k.tube(Array.from({length:15},(_,j)=>{
            const a=j*Math.PI*2/14+Math.PI;
            return [59,m*(20.9+2.2*Math.cos(a)),6.1+2.1*Math.sin(a)];
        }),.32,'chrome',4);
    });
}

// The glasshouse: a rounded outline at the belt drawn in to a smaller one at the
// roof. Windows and posts are told apart by where they start along the belt.
function cabin(k) {
    const power=3.2, side=[100,94,89,86.5,85.3,79,72,65.5,63.8,58,52.5,51.2,48,44.5];
    const outline=(middle,length,width,h)=>u=>{
        const c=Math.cos(u), s=Math.sin(u), e=2/power;
        return [middle+length*Math.sign(c)*Math.abs(c)**e,width*Math.sign(s)*Math.abs(s)**e,h];
    };
    const belt=outline(73,33,19.4,11.2), roof=outline(71,20.5,15.4,16.5);
    const angle=s=>{ const v=(s-73)/33; return Math.acos(Math.sign(v)*Math.abs(v)**(power/2)); };
    const half=[0,.1,.2,.32,...side.map(angle),2.9,3.03,Math.PI], ring=[...half,...half.slice(1,-1).reverse().map(a=>2*Math.PI-a)];
    const at=(u,f)=>{
        const a=belt(u), b=roof(u), swell=.7*Math.sin(Math.PI*f);
        return [a[0]+(b[0]-a[0])*f+swell*Math.cos(u),a[1]+(b[1]-a[1])*f+swell*Math.sin(u),a[2]+(b[2]-a[2])*f];
    };
    const levels=[0,.09,.35,.65,.92,1];
    const pane=(i)=>{
        const s=(belt(ring[i])[0]+belt(ring[(i+1)%ring.length])[0])/2;
        return s>86.5 || (s<85.3 && s>65.5) || s<51.2 ? 'glass' : s>85 ? 'chrome' : 'paint';
    };
    const dome=[[.93,16.95],[.8,17.25],[.55,17.45],[.25,17.52]].map(([f,h])=>ring.map(u=>{
        const [x,y]=roof(u);
        return [71+(x-71)*f,y*f,h];
    }));
    k.loft([...levels.map(f=>ring.map(u=>at(u,f))),...dome],(band,i)=>i<0 ? 'paint' : band>0 && band<4 ? pane(i) : 'paint');
    // Bright frames round the windscreen, the rear window and the side glass.
    const run=(from,to,f)=>wire(k,ring.filter(u=>u>=from-1e-6 && u<=to+1e-6).map(u=>at(u,f)),.24,'chrome');
    const [A,B,C,D]=[86.5,85.3,65.5,51.2].map(angle);
    for (const f of [.09,.92]) {
        for (const [from,to] of [[0,A],[B,C],[D,Math.PI]]) {
            run(from,to,f);
            run(2*Math.PI-to,2*Math.PI-from,f);
        }
        wire(k,[at(2*Math.PI-.1,f),at(0,f)],.24,'chrome');
    }
    for (const a of [A,B,C,D]) for (const u of [a,2*Math.PI-a]) wire(k,levels.slice(1,5).map(f=>at(u,f)),.24,'chrome');
}

function nose(k) {
    // A double bumper bends round both wings.
    const curve=(out,h,r)=>{
        const p=[[146,22.1],[152,22],[156.5,21.6],[159.4,20.7],[161.2,18.6],[162,14.5],[162.3,8]].map(([s,y])=>[s+out,y+out*.4]);
        k.tube([...p.map(([s,y])=>[s,-y,h]),...p.reverse().map(([s,y])=>[s,y,h])],r,'chrome',5);
    };
    curve(0,1.9,1.15);
    curve(.2,3.3,1);
    k.box([159.4,-13.5,4.1],[161,13.5,6.1],'gap');
    for (let y=-12;y<=12;y+=2) k.box([160.8,y-.18,4.1],[161.25,y+.18,6.1],'chrome');
    k.box([159.6,-14,6.1],[161.4,14,6.7],'chrome');
    mirror(m=>{
        k.ball([161,m*9,4.7],[2.3,2,1.35],'chrome',{sides:16,rows:9});
        k.ball([162.9,m*9,4.7],[.7,.95,.62],'gap',{sides:12,rows:7});
        // Paired headlamps under the brow of the wing.
        for (const [y,s] of [[12.2,160.3],[16.6,160.3]]) k.within(([a,b,z])=>[s+z*k.tall,m*y+a,9+b/k.tall],()=>{
            k.lathe([[2,-.4],[2,.35],[1.87,.5],[1.62,.5],[1.52,.36]],'chrome',{sides:16});
            k.lathe([[1.52,.36],[1.3,.54],[.85,.68],[.4,.73],[0,.74]],'lamp',{sides:16});
        });
        k.tube([[158.6,0,9.7],[157.2,m*2.2,9.8],[156,m*4,9.9]],.26,'gilt',6);
    });
    k.tube([[157.4,0,9.6],[156.2,0,10.9],[154,0,12]],[.45,.38,.12],'chrome',8);
}

function tail(k) {
    k.box([-1,-16.5,1.6],[.6,16.5,8.7],'gap');
    k.box([-1.5,-17,.5],[.4,17,1.5],'chrome',.2);
    for (let i=0;i<6;i++) k.box([-1.5,-16.7,1.6+i*1.2],[.4,16.7,2.4+i*1.2],'chrome',.18);
    mirror(m=>{
        // Bright housings close the fins, hollowed toward the middle, over a block at the bumper.
        const rows=[[1.2,16.2,21.2,-1.7],[4,16.2,21.4,-1.9],[6.4,16.3,21.2,-1.5],[8.6,16.8,21,-.7],[11,17.3,20.9,-.3],[13.4,17.8,20.7,-.5],[15.4,18.2,20.6,-1.1],[17,18.5,20.5,-1.7]];
        k.loft(rows.map(([h,a,b,s])=>[[1.2,a],[s+.3,a],[s,a+.3],[s,b-.3],[s+.3,b],[1.2,b]].map(([x,y])=>[x,m*y,h])),'chrome');
        k.ball([-.35,m*19.4,12.4],[.75,.75,1.5],'tail',{sides:14,rows:9});
        k.ball([-.75,m*19.2,9.6],[.8,.95,.8],'tail',{sides:14,rows:9});
        k.ball([-1.8,m*18.8,4.6],[.5,1.5,.95],'lamp',{sides:14,rows:9});
        k.tube([[8,m*21.7,2.2],[2,m*21.7,2.3],[-.6,m*21.2,2.4],[-1.4,m*19.6,2.4]],.95,'chrome',8);
    });
    k.tube([[1.6,-17,9.35],[1.6,17,9.35]],.22,'chrome',6);
}

function car(k) {
    k.within(([s,y,z])=>[s-81,y,z-.45],()=>{
        bodywork(k);
        cabin(k);
        nose(k);
        tail(k);
    });
}

// The nose points up the x axis in 12F170-183 and down it in 12F156-169.
const cells=last=>Object.fromEntries(Array.from({length:14},(_,i)=>[`12F${last-i}`,[i>>1,i&1,0]]));

export default {
    name:'Red car',
    placed:8,
    copies:[{cells:cells(183)},{cells:cells(169),yaw:180}],
    look:{paint:216,under:135,chrome:223,gilt:169,gap:208,glass:80,lamp:230,tail:163},
    surface:key=>({paint:'paint',under:'matte',chrome:'chrome',gilt:'gold',gap:'plastic',glass:'glass',lamp:'glaze',tail:'glaze'})[key],
    build:car,
};

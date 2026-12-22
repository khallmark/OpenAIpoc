// GND1 and GND2 retain the atlas index, not the CD part number. Keep these
// runs tied to the canonical feature tags checked against assemble.py in validate.
const sand=['01F170','01F171','01F172','01F173'];
const teal=['01F174','01F175','01F176','01F177'];
const black=['01F152','01F153','01F155'];
export const chairRuns={
    '01':[[300,'01F152','01F153','01F154','01F155'],[316,...sand,...teal]],
    '02':[[248,'02F47','02F48','02F49'],[254,'02F54','02F55'],[265,'02F66','02F67']],
    '03':[[116,'03F108'],[120,'01F155'],[128,...sand,'03F127','02F55','03F129','02F67']],
    '04':[[228,...teal]], '05':[[184,...sand]],
    '06':[[292,...sand,'01F174','01F175','06F90','01F177']],
    '07':[[292,'01F153','01F155'],[309,'07F113','07F114','07F115','07F116',...teal]],
    '08':[[283,...sand,...teal],[301,...black]],
    '10':[[303,'10F117','10F118','10F119'],[317,...sand]],
    '11':[[142,'01F155'],[164,...sand]], '12':[[248,...sand,...teal]],
    '20':[[119,'01F152','01F177']], '21':[[180,...teal]], '22':[[221,...teal]],
    '23':[[235,...teal]], '25':[[131,'25F76','25F78']], '26':[[157,...teal]],
    '27':[[197,...teal]], '28':[[318,'28F94','28F95','28F96','28F97']],
    '30':[[89,'01F152','01F153','30F85','01F155']], '32':[[135,...sand]],
    '33':[[152,...sand,'01F174','01F175']], '36':[[135,...sand]],
    '37':[[343,...sand]], '50':[[206,'01F170','01F175','01F177']]
};

// Centre, yaw, half width/depth, seat height, back rise, rake. The taller
// oxblood chairs have separate sleds and a grab rail instead of arms.
const fits={
    '01F170':[13,12,0,6,7,5.75,4.75,.05], '01F171':[14.5,13,105,6,5.63,6.13,4,.03],
    '01F172':[12.5,15,-155,4.75,6.5,5.63,5.5,.45], '01F173':[14,14,142.5,6.25,6.57,5.75,5.5,.28],
    '01F174':[14.25,13,100,6.63,5.38,6.63,4,.22], '01F175':[11.38,12.88,-150,5.69,6.75,5.38,5,.35],
    '01F176':[13,13,145,6.25,6.13,5.38,6.13,.02], '01F177':[13,12.75,2.5,6.13,6.25,6.75,4.25,.12],
    '02F47':[16.13,17.5,180,6.94,4.25,5.5,7,.2], '02F48':[13.5,14.13,315,6.48,6.06,4.25,10.25,.06],
    '02F49':[18.5,13.5,90,6.93,5.23,4.63,6.5,.02],
    '02F54':[12,11.5,10,6.38,6.5,6.75,3.75,.08], '02F55':[12,15,-152.5,4.88,6.63,6.25,5,.45],
    '02F66':[13,11,140,6.5,6.5,6.13,5.5,.12], '02F67':[12,12,0,6,6.5,6.63,4.75,.15]
};
// Shifted copies: invert the sprite displacement (x-y, (x+y)/2), keeping
// the lateral offset when the full depth shift would cross the cell edge.
const aliases={
    '01F152':['02F47',-.5,.5], '01F153':['02F48',.7,-1.3],
    '01F154':['02F47',0,-3], '01F155':['02F49',-2,0],
    '03F108':['02F47',-.5,.5], '03F127':['01F174',-.5,-1.5],
    '03F129':['01F176',0,2], '06F90':['01F176',.5,-.5],
    '07F113':['01F170'], '07F114':['01F171'], '07F115':['01F172'], '07F116':['01F173'],
    '10F117':['02F47',-4.5,-3.5], '10F118':['02F48',-2,-4], '10F119':['02F49',-6,-4],
    '25F76':['01F174'], '25F78':['01F176'], '28F94':['01F174'], '28F95':['01F175'],
    '28F96':['01F176'], '28F97':['01F177'], '30F85':['02F47']
};

// The reduced bake omits unused palette entries. Restore only missing
// swatches in its reserved first row, never pixels in a sprite.
const inks={19:0xcfbaa6,31:0x717986,41:0x616161,45:0x595151,
    68:0x2c2828,70:0x283030,73:0x413838,83:0x304541,92:0x928669,123:0x8a968e,
    135:0x201818,208:0x181818,222:0xbebebe,234:0xb6b6b6,242:0x303034};

const circle=n=>Array.from({length:n},(_,i)=>[Math.cos(i*2*Math.PI/n),Math.sin(i*2*Math.PI/n)]);
const round=circle(8), cushion=circle(24).map(p=>p.map(v=>Math.sign(v)*Math.abs(v)**.36));
const aspect=1.633;

function chair(out,tag) {
    const [fit,dx=0,dy=0]=aliases[tag] ?? [tag];
    const [cx,cy,yaw,w,d,h,rise,rake]=fits[fit];
    const tall=['02F47','02F48','02F49'].includes(fit);
    const [fabric,edge]=tag.startsWith('07') ? [222,123] : tag.startsWith('28') ? [242,45] :
        tag.startsWith('25') ? [68,45] : tall ? [tag==='30F85'?208:135,73] : sand.includes(fit) ? [19,92] : [70,83];
    const a=yaw*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
    const point=([x,y,z])=>[cx+dx+c*x-s*y,cy+dy+s*x+c*y,2+z];
    function quad(points,inside,ink) {
        const [p,q,r,t]=points.map(point);
        const [x,y,z]=r.map((v,i)=>v-p[i]), [u,v,b]=t.map((k,i)=>k-q[i]);
        const n=[y*b-z*v,z*u-x*b,x*v-y*u];
        const center=point(inside);
        const sign=n.reduce((sum,k,i)=>sum+k*(p[i]-center[i]),0)<0 ? -1 : 1;
        n[2]/=aspect;
        const length=Math.hypot(...n);
        const normal=n.map(k=>sign*k/length);
        // Each end of a sweep collapses one ring to its centre.
        const vertices=points[0]===points[1] ? [p,r,t] : points[2]===points[3] ? [p,q,r] : [p,q,r,p,r,t];
        for (const vertex of vertices) out.push(...vertex,...normal,-ink,0);
    }
    function join(first,last,inside,ink) {
        for (let i=0;i<first.length;i++) {
            const j=(i+1)%first.length;
            quad([first[i],first[j],last[j],last[i]],inside,ink);
        }
    }
    // Rounded rectangle sections roll over a piped edge into a shallow
    // bucket. The same section stands upright for the bowed lumbar pad.
    function pad(surface) {
        let prev;
        for (const [size,height,ink] of [[0,-1],[.88,-1,fabric],[.97,-.8,edge],[1,-.35,fabric],
            [1,0,edge],[.98,.12,edge],[.94,.67,fabric],[.83,.94,fabric],[.56,1,fabric],[0,1,fabric]]) {
            const ring=size ? cushion.map(([x,y])=>surface(x*size,y*size,height)) :
                Array(cushion.length).fill(surface(0,0,height));
            if (prev) join(prev,ring,surface(0,0,0),ink);
            prev=ring;
        }
    }
    const top=h+rise, bottom=tall ? Math.max(h+.75,top-6) : h+1.15;
    const back=z=>d-.7+(z-h)*rake;
    pad((x,y,z)=>[x*w,y*d,h-.8+.8*z+.28*x*x-.18*y]);
    pad((x,y,z)=>{
        const level=bottom+(top-bottom-(tall ? 1.25 : 0))*(y+1)/2;
        return [x*w*(.97+.03*y),back(level)-.8*z-.7*x*x-.2*(1-y*y),level];
    });

    const side=w+.18, front=-d+.65, rear=d-.65, rail=h-1.72, radius=.3*aspect;
    function cross(y,z,width,radius,ink) {
        const end=x=>round.map(([u,v])=>[x,y+radius*u,z+radius*v/aspect]);
        join(end(-width),end(width),[0,y,z],ink);
        for (const x of [-width,width]) join(end(x),Array(round.length).fill([x,y,z]),[0,y,z],ink);
    }
    // Sweep a round tube through the bends in the side elevation. Average
    // tangents at the joints so adjacent segments share an entire ring.
    function tube(x,path,radius,ink) {
        let prev;
        path.forEach(([y,z],i)=>{
            const [a,b]=path[Math.max(i-1,0)], [c,d]=path[Math.min(i+1,path.length-1)];
            const dy=c-a, dz=(d-b)*aspect, scale=radius/Math.hypot(dy,dz);
            const ring=round.map(([u,v])=>[x+radius*u,y-v*dz*scale,z+v*dy*scale/aspect]);
            if (prev) join(prev,ring,[x,(a+y)/2,(b+z)/2],ink);
            if (!i || i===path.length-1)
                join(ring,Array(round.length).fill([x,y,z]),[x,(a+c)/2,(b+d)/2],ink);
            prev=ring;
        });
    }
    const arm=h+Math.min(3,rise*.6);
    for (const x of [-side,side]) {
        tube(x,[[rear,.3],[front+1,.3],[front+.3,.5],[front,.95],[front,rail-.6],
            [front+.3,rail-.17],[front+1,rail],[rear-1,rail],[rear-.25,rail+.2],
            [rear,rail+.7],[back(h),h],[back(top),top]],radius,234);
        if (!tall) tube(x,[[front,rail-.6],[front,arm-.72],[front+.3,arm-.2],
            [front+1,arm],[back(arm),arm]],.42,123);
        for (const y of [front+1.5,rear-1]) tube(x,[[y-.62,.34],[y+.62,.34]],.34*aspect,41);
    }
    for (const y of [front+1.4,rear-1.2]) cross(y,rail,side,.58,31);
    cross(back(top),top,side+.35,radius,234);
    cross(back(bottom+.55)+.56,bottom+.55,side+.25,.47,123);
    if (tall) cross(back(top-1.9)+.56,top-1.9,side+.25,.47,123);
    if (!tall) cross(rear,.3,side+radius,radius,234);
}

// Keep the original batches for damage indices and fall heights. Only the
// GPU sees the extra geometry, once per sprite regardless of room size.
export function chairModels({set,vertices,atlas}) {
    const runs=chairRuns[set.id.slice(0,2)];
    if (!runs) return {vertices,scene:map=>map};
    const models=new Map(), extra=[];
    for (const [first,...tags] of runs) tags.forEach((tag,i)=>{
        const start=(vertices.length+extra.length)/8;
        chair(extra,tag);
        models.set(first+i,{start,count:(vertices.length+extra.length)/8-start});
    });
    const data=new Float32Array(vertices.length+extra.length);
    data.set(vertices);
    data.set(extra,vertices.length);
    if (atlas.width===1024) for (const [index,rgb] of Object.entries(inks)) {
        const p=index*4;
        if (atlas.pixels[p*4+3]) continue;
        for (let y=0;y<4;y++) for (let x=0;x<4;x++)
            atlas.pixels.set([rgb>>16,(rgb>>8)&255,rgb&255,255],4*(p+x+y*atlas.width));
    }
    function scene(map) {
        const batches=[];
        for (const batch of map.batches) {
            // Generic masks can share a batch with unrelated features.
            const at=i=>{
                const cell=map.instances[batch.offset/2+i*4+3];
                return (cell&3)===3 ? models.get(cell>>3) : undefined;
            };
            for (let i=0;i<batch.copies;) {
                const mesh=at(i), first=i++;
                while (i<batch.copies && at(i)===mesh) i++;
                batches.push(!mesh && i-first===batch.copies ? batch :
                    {...batch,...mesh,offset:batch.offset+first*8,copies:i-first});
            }
        }
        return {...map,batches};
    }
    return {vertices:data,scene};
}

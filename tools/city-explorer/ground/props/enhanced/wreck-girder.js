// Steel H-beams from the ruins: rust brown in the Slums, green with moss at the
// crash sites. Plates stiffen the web. A beam fills its tile from edge to edge and
// a post from floor to floor, so a run of either has no gaps.
// A hair short of the tile, or turning a beam rounds its end out of it.
const flange=6.999, web=2, skin=1.15;

// Half the outline of an H, [across, up] from the middle of the web.
const outline=(w,h,t,s)=>[[-w,-h],[w,-h],[w,t-h],[s,t-h],[s,h-t],[w,h-t],[w,h],[-w,h],[-w,h-t],[-s,h-t],[-s,t-h],[-w,t-h]];

// `to` lays the H out: it takes [along, across, up].
function beam(k,[from,till],[w,h],t,plates,to) {
    const ring=a=>outline(w,h,t,web).map(([b,c])=>to([a,b,c])), rings=[ring(from),ring(till)];
    for (let i=0;i<12;i++) {
        const n=(i+1)%12, [p,q]=[outline(w,h,t,web)[i],outline(w,h,t,web)[n]];
        // Step inward from each side, which a hollow outline needs.
        const inside=[(p[0]+q[0])/2-(q[1]-p[1])*.01,(p[1]+q[1])/2+(q[0]-p[0])*.01];
        k.face([rings[0][i],rings[0][n],rings[1][n],rings[1][i]],to([(from+till)/2,...inside]),i===3 || i===9 ? 'web' : 'steel');
    }
    // The ends, as two flanges and the web between them.
    for (const [a,s] of [[from,1],[till,-1]]) for (const [b,c,B,C] of [[-w,-h,w,t-h],[-web,t-h,web,h-t],[-w,h-t,w,h]])
        k.face([[a,b,c],[a,B,c],[a,B,C],[a,b,C]].map(to),to([a+s,(b+B)/2,(c+C)/2]),'steel');
    for (const a of plates) for (const s of [-1,1]) {
        const p=(e,b,c)=>to([a+e,s*b,c]), mid=to([a,s*web,0]);
        k.face([p(-.3,web,t-h),p(-.3,w-1.2,t-h),p(-.3,w-1.2,h-t),p(-.3,web,h-t)],mid,'plate');
        k.face([p(.3,web,t-h),p(.3,w-1.2,t-h),p(.3,w-1.2,h-t),p(.3,web,h-t)],mid,'plate');
        k.face([p(-.3,w-1.2,t-h),p(.3,w-1.2,t-h),p(.3,w-1.2,h-t),p(-.3,w-1.2,h-t)],mid,'plate');
    }
}

const rust={steel:118,web:119,plate:173}, moss={steel:145,web:148,plate:143};
const surface=()=>'matte';

// Beams lie along x. Their sprites show them against one side of the tile.
export const girder={
    name:'Ruined girder',
    placed:763,
    copies:[
        {cells:{'28F1':[0,0,0]},at:[7,12,0],yaw:90,look:rust},
        {cells:{'28F2':[0,0,0]},at:[12,7,0],look:rust},
        {cells:{'51F110':[0,0,0]},at:[12,7,0],look:moss},
        {cells:{'55F110':[0,0,0]},at:[12,7,0],look:moss},
        {cells:{'52F109':[0,0,0]},at:[7,12,0],yaw:90,look:moss},
    ],
    surface,
    hangs:true,
    build:k=>beam(k,[-11.999,11.999],[flange,4.25],skin,[-7,0,7],([a,b,c])=>[a,b,c+4.25]),
};

export const post={
    name:'Ruined girder post',
    placed:167,
    copies:[
        {cells:{'28F3':[0,0,0]},at:[11.2,11.2,0],look:rust},
        {cells:{'28F4':[0,0,0]},at:[11.2,11.2,0],yaw:90,look:rust},
        {cells:{'52F111':[0,0,0]},at:[11.2,11.2,0],look:moss},
    ],
    surface,
    hangs:true,
    build:k=>beam(k,[0,19.99],[flange-.2,flange-.2],1.6,[2,6,10,14,18],([a,b,c])=>[c,b,a]),
};

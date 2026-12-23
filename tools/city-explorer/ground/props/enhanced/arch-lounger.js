// A padded lounger hung in a white tube arch with splayed feet. The feet end is
// +y. It is drawn longer than its tile in the sprites, so it is shortened here.
// The tube feet reach down to a belt.
const line=[[9,4.5],[8,3.4],[6,2.8],[1,2.5],[-2.4,2.8],[-4.2,4.1],[-6,5.9],[-9,9.2]];

function lounger(k) {
    // Rounded pads, each a slab between two points of the side line.
    const pad=(i,j,w,t,ink)=>{
        const part=line.slice(i,j+1), n=part.length;
        const rows=part.map(([y,z],m)=>{
            const [a,b]=[part[Math.max(0,m-1)],part[Math.min(n-1,m+1)]], dy=b[0]-a[0], dz=(b[1]-a[1])*k.tall, l=Math.hypot(dy,dz);
            const [u,v]=[dz/l,-dy/l].map(e=>e*t), end=m===0 || m===n-1 ? .9 : 1;
            return [[-w*end,0],[-w*end+.5,-1],[w*end-.5,-1],[w*end,0],[w*end-.5,1],[-w*end+.5,1]].map(([x,s])=>[x,y+u*s*end,z+v*s*end/k.tall]);
        });
        k.loft(rows,ink);
    };
    pad(0,3,7.1,.75,'cloth');
    pad(3,6,7.1,.8,'cloth');
    pad(6,7,7.3,.95,'head');
    // Seams across the pads, and a frame rail under both edges.
    for (const s of [-1,1]) k.tube(line.map(([y,z])=>[s*6.3,y-.2,z-.65]),.3,'tube',3);
    // The arch over the lap, and its feet.
    const y=-1, side=8.1;
    k.tube([[-side,y,2.6],[-side,y,6.9],[-side+.5,y,7.5],[side-.5,y,7.5],[side,y,6.9],[side,y,2.6]],.42,'tube',4);
    for (const s of [-1,1]) {
        for (const e of [-4.6,3.4]) k.tube([[s*side,y,3],[s*side,y+e*.75,.6],[s*side,y+e,-1.75]],.4,'tube',4);
        k.tube([[s*side,y,3],[s*6.2,y,2.2]],.4,'tube',3);
    }
}

export default {
    name:'Arch lounger',
    placed:23,
    copies:[
        {cells:{'21F176':[0,0,0]},at:[15.3,14],yaw:0},
        {cells:{'21F177':[0,0,0]},at:[12.6,14.1],yaw:294},
        {cells:{'21F178':[0,0,0]},at:[15,14.1],yaw:180},
    ],
    look:{cloth:84,head:107,tube:233},
    surface:key=>key==='tube' ? 'chrome' : 'fabric',
    build:lounger,
};

// White storage hulls with ribbed bands, from models/source/arch_hulls.py. The maps build
// them from slices one tile deep, and a hull loses its tiles one by one. So every tile is a
// copy of its own that draws its part of a slice. A slice is listed from -x to +x.
const slices=[
    ['arch-hull-band',0,'05F117','05F114','05F111'],
    ['arch-hull-plain',0,'23F183','23F178','23F173'],
    ['arch-hull-end',0,'05F116','05F113','05F110'],
    ['arch-hull-end',180,'05F118','05F115','05F112'],
];
const part=(model,yaw,wide,x,cells)=>({model,yaw,size:[wide,1,1],tile:[x,0,0],at:[12*wide-24*x,12,0],cells});

export default {
    runs:{
        5:'236:05F110-118',
        23:'281:05F110-111 283:23F173 284:05F111-114 288:23F178 289:05F114-117 293:23F183 294:05F117-118',
        27:'140:05F110-111 142:23F173 143:05F111-114 147:23F178 148:05F114-117 152:23F183 153:05F117-118',
    },
    kinds:[
        // Four tiles wide, the middle sprite stands twice. Both tiles share one crown.
        {name:'Arch hull, wide crown',placed:25,copies:slices.map(([model,yaw,,middle])=>
            part(`${model}-wide`,yaw,4,1,{[middle]:[[0,0,0],[1,0,0]]}))},
        {name:'Arch hull',placed:978,copies:slices.flatMap(([model,yaw,...tags])=>
            tags.map((tag,x)=>part(model,yaw,3,x,{[tag]:[0,0,0]})))},
    ],
};

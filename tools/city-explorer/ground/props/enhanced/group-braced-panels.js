// Wall panels with an X of girders, from models/source/braced_panels.py. The model
// replaces the whole wall. It runs along x with its back on the edge of the tile, and a
// left wall is its mirror image. That one lies a hair higher, as two walls of one
// tile share the corner. The wall goes on below, so nothing darkens its foot.
const panels=(model,tags)=>tags.map(tag=>({model,cells:{[tag]:[0,0,0]},at:[12,0,tag[2]==='L' ? .005 : 0],mirrored:tag[2]==='L'}));

export default {
    runs:{
        2:'80:02L6 137:02L68 150:02R5 194:02R51',
        21:'35:21L3 37:21L5 75:21L5 81:21R1 84:21R5 110:21R37',
        23:'38:02L6 73:02L68 85:02R5 111:02R51',
        26:'29:02L6 68:02R5',
        27:'45:27L4 50:27L9 101:21R5 108:27R11',
    },
    kinds:[
        {name:'Braced panel',placed:3014,fence:true,hangs:true,copies:[
            ...panels('braced-panel-steel',['21L5','27L4','21R5']),
            ...panels('braced-panel-steel-upper',['21L3','27L9','21R1','21R37','27R11']),
            ...panels('braced-panel-blue',['02L6','02R5']),
            ...panels('braced-panel-blue-upper',['02L68','02R51']),
        ]},
    ],
};

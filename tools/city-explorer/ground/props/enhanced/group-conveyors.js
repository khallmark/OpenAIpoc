// Factory conveyors, a tile at a time, from models/source/conveyors.py. The Arms
// Factory repeats the sprites 4 steps higher, clear of the floor, so its belts have
// legs in place of a plinth. Goods from the storey above reach the same belt in both.
const BACK=180;
const on=(tags,model,yaw=0)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},model,yaw}));

export default {
    runs:{21:'199:21F120-128',22:'152:22F35-39',23:'256:21F120-128',26:'177:21F120-128'},
    kinds:[{
        name:'Belt conveyor',
        placed:3613,
        copies:[
            on('21F124','conveyor-belt'),on('22F38','conveyor-belt-legs'),
            on('21F121','conveyor-belt-end'),on('21F127','conveyor-belt-end',BACK),
            on('21F123','conveyor-drive'),on('21F125','conveyor-drive',BACK),
            on('22F37','conveyor-drive-legs'),on('22F39','conveyor-drive-legs',BACK),
            on('21F120','conveyor-drive-left'),on('21F128','conveyor-drive-left',BACK),
            on('21F126','conveyor-drive-right'),on('21F122','conveyor-drive-right',BACK),
            on('22F35','conveyor-drive-left-legs'),on('22F36','conveyor-drive-right-legs',BACK),
        ].flat(),
    }],
};

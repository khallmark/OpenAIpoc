// Solid blocks that fill their tile and storey, from models/source/building_blocks_07.py.
// The maps stack them, so the foot is as open to the light as the top: with a shadow
// there, every storey of a wall would end in a dark band.
const block=(name,placed,model,tag)=>
    ({name,placed,model,hangs:true,copies:[{cells:{[tag]:[0,0,0]},at:[12,12,0]}]});

export default {
    runs:{
        7:'398:07F216-217',
        28:'407:07F216 408:07F216 409:07F216',
    },
    kinds:[
        block('Rubble block',9855,'rubble-block','07F216'),
        block('Reinforced block',2904,'reinforced-block','07F217'),
    ],
};

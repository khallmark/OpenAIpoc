// Blocks, walls and corners of the alien corridors, from models/source/alien_block.py. The
// files are built from the storey's own zero, because the storeys stack without a gap.
// The pebble corner 44F109 is not here: its plain block already matches the cliff around it.
const one=(tags,model)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},model,at:[12,12,0]}));
const kind=(name,placed,...copies)=>({name,placed,hangs:true,dull:true,copies:copies.flat()});

export default {
    runs:{44:'107:44F26 119:44F48',46:'180:46F168',47:'70:47F4 73:47F7 78:47F12-13 81:47F15 88:47F22-23 90:47F28 103:47F48'},
    kinds:[
        kind('Alien block, notched',113,one('47F12','alien-block-notched')),
        kind('Alien block, round corner',138,
            one('47F28','alien-block-round-pale'),one('47F22','alien-block-round-scabby'),one('47F23','alien-block-round-worn'),
            one('47F15','alien-block-round-plain'),one('47F13','alien-block-round-cut')),
        kind('Alien block, straight wall',40,one('47F4','alien-block-wall-pale'),one('47F7','alien-block-wall-dim')),
        kind('Alien block, overhang',3,one('44F48 47F48','alien-block-overhang')),
        kind('Alien block, wedge',2,one('44F26','alien-block-wedge')),
        kind('Alien stair spur',1,one('46F168','alien-stair-spur')),
    ],
};

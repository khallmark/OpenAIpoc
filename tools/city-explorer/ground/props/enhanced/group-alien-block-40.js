// Hollow corners and low ramps of the alien buildings, from models/source/alien_block_40.py.
// The files are built from the storey's own zero, so that a corner meets the one below.
const block=(name,placed,models)=>({
    name, placed, hangs:true, dull:true,
    copies:Object.entries(models).flatMap(([model,tags])=>Object.entries(tags).map(([tag,yaw])=>
        ({model,cells:{[tag]:[0,0,0]},at:[12,12,0],yaw}))),
});

export default {
    runs:{
        40:'130:40F116-118 154:40F201',
        41:'127:41F116-118 153:41F201',
        42:'173:41F116-118',
        43:'151:43F116-118',
        44:'106:44F25 167:44F116-118 209:44F201',
        45:'129:45F117 146:45F201',
        46:'156:46F116 157:45F117 158:46F118 200:46F201',
    },
    kinds:[
        // The solid corner lies at high x and high y at 0.
        block('Alien hollow corner',145,{
            'alien-hollow-corner-amber':{'40F116':0,'40F117':270,'40F118':90},
            'alien-hollow-corner-rust':{'41F116':0,'41F117':270,'41F118':90},
            'alien-hollow-corner-violet':{'43F116':0,'43F117':270,'43F118':90},
            'alien-hollow-corner-olive':{'44F116':0,'46F116':0,'44F117':270,'45F117':270,'44F118':90,'46F118':90},
            'alien-hollow-corner-flesh':{'44F25':0},
        }),
        // It climbs along x.
        block('Alien low ramp',52,{
            'alien-low-ramp-amber':{'40F201':0},
            'alien-low-ramp-rust':{'41F201':0},
            'alien-low-ramp-olive':{'44F201':0,'45F201':0,'46F201':0},
        }),
    ],
};

// The cobbled rock of the alien buildings, from models/source/alien_blocks.py. Each
// piece fills its tile, from the storey's own zero to the next one, so that runs close.
// The sprites of 44 to 47 share one color.
const colors={39:'red',40:'gold',41:'dark',42:'dark',43:'pink',44:'olive',45:'olive',46:'olive',47:'olive'};
const rock=(name,placed,piece,yaws,sets)=>({
    name, placed,
    copies:sets.flatMap(set=>Object.entries(yaws).map(([n,yaw])=>
        ({cells:{[`${set}F${n}`]:[0,0,0]},model:`alien-rock-${piece}-${colors[set]}`,at:[12,12,0],yaw}))),
    hangs:true, dull:true,
});

const most=[39,40,41,43,44,45];
const [face,south,east]=['Alien rock face',{90:0},{98:270}];
const faces=rock(face,239,'face',south,[39,40,43,44,47]);
faces.copies.push(...rock(face,0,'face',east,[39,43,44,46]).copies);

export default {
    runs:{
        39:'99:39F81-85 105:39F90 108:39F93-96 112:39F98 121:39F109 122:39F111-112',
        40:'107:40F81-85 112:40F90 115:40F93-96 125:40F111-112',
        41:'110:41F82-85 114:41F93-96 121:41F109 122:41F111-112',
        42:'147:42F81 148:41F82-85 157:41F93-96 167:41F109 168:41F111-112',
        43:'122:43F81-85 128:43F90 131:43F93-96 136:43F98 146:43F111-112',
        44:'139:44F81-85 145:44F90 148:44F93-96 152:44F98 162:44F111-112',
        45:'111:45F82-85 116:45F93-96 124:45F111-112',
        46:'129:46F81 130:45F82-85 137:45F93-96 141:46F98 150:46F109 151:45F111-112',
        47:'134:46F81 135:45F82-85 141:47F90 144:45F93-96 148:46F98 157:45F111-112',
    },
    kinds:[
        // A tunnel wall leans over in a vault above and runs out in a foot below.
        rock('Alien rock vault',1890,'vault',{82:0,94:90,93:180,83:270},most),
        rock('Alien rock foot',2142,'foot',{84:0,96:90,95:180,85:270},most),
        rock('Alien rock block',156,'block',{81:0},[39,40,42,43,44,46]),
        faces,
        // A quarter of a round pillar, and half a block cut straight across.
        rock('Alien rock corner',805,'rounded',{111:0,112:270},most),
        rock('Alien rock half block',133,'slanted',{109:0},[39,41,46]),
    ],
};

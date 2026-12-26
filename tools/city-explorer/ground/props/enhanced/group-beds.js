// Beds. Each is a file in models/glb, built by a script of the same name in
// models/source. `at` puts a bed where its sprites show it on the tiles.
import fourPosterBed from './four-poster-bed.js';

// One pair of sprites paints the ends gray and the sides navy, the other the reverse.
const policeBunk={
    name:'Police bunk bed',
    placed:34,
    model:'police-bunk',
    copies:[
        {cells:{'02F213':[0,0,0],'02F212':[0,1,0]},at:[15.3,25]},
        {cells:{'02F214':[0,0,0],'02F215':[1,0,0]},at:[26,14],yaw:-90,model:'police-bunk-navy-ends'},
    ],
};
const patchworkBed={
    name:'Patchwork bed',
    placed:22,
    model:'patchwork-bed',
    copies:[{cells:{'05F135':[0,0,0],'05F137':[1,0,0],'05F134':[0,1,0],'05F136':[1,1,0]},swaps:{'14F41':'05F135'},at:[28,27.5]}],
};
const pineBed={
    name:'Pine bed',
    placed:9,
    model:'pine-bed',
    copies:[
        {cells:{'05F145':[0,0,0],'05F147':[1,0,0],'05F144':[0,1,0],'05F146':[1,1,0]},at:[24.5,25]},
        {cells:{'14F113':[0,0,0],'14F115':[1,0,0],'14F112':[0,1,0],'14F114':[1,1,0]},at:[24.5,25]},
    ],
};
const purpleBed={
    name:'Purple bed',
    placed:18,
    model:'purple-bed',
    copies:[
        {cells:{'14F64':[0,0,0],'14F65':[1,0,0],'14F66':[0,1,0],'14F67':[1,1,0]},at:[30.2,22.7]},
        {cells:{'15F135':[0,0,0],'15F136':[1,0,0],'15F137':[0,1,0],'15F138':[1,1,0]},at:[30.2,22.7]},
    ],
};
const caneBed={
    name:'Cane bed',
    placed:35,
    model:'cane-bed',
    copies:[{cells:{'28F171':[0,0,0],'28F174':[1,0,0],'28F172':[0,1,0],'28F173':[1,1,0]},at:[24,25]}],
};
// The maps also join two foot halves and leave a head on its own, so each half is
// an object and `placed` counts halves.
const curtainedCot={
    name:'Curtained cot',
    placed:129,
    copies:[
        {cells:{'28F183':[0,0,0]},model:'curtained-cot-head',at:[9,12]},
        {cells:{'28F184':[0,0,0]},model:'curtained-cot-foot',at:[9,12]},
        {cells:{'28F185':[0,0,0]},model:'curtained-cot-foot',at:[12,13],yaw:90},
        {cells:{'28F186':[0,0,0]},model:'curtained-cot-head',at:[12,13],yaw:90},
    ],
};
const quartersBed={
    name:'Quarters bed',
    placed:25,
    model:'quarters-bed',
    copies:[
        {cells:{'37F152':[0,0,0],'37F154':[0,1,0]}},
        {cells:{'37F155':[0,0,0],'37F153':[1,0,0]},yaw:90},
    ],
};

export default {
    breaks:'drape',
    runs:{
        2:'406:02F212-215',
        5:'260:05F134-137 270:05F144-147',
        14:'109:05F134 110:14F41 111:05F136-137 132:14F64-67 145:14F83-86 173:14F112-115',
        15:'280:15F135-138 298:14F83-86',
        28:'368:28F171-174 380:28F183-186',
        37:'395:37F152-155',
        50:'250:05F134 251:14F41 252:05F136-137',
    },
    kinds:[fourPosterBed,policeBunk,patchworkBed,pineBed,purpleBed,caneBed,curtainedCot,quartersBed],
};

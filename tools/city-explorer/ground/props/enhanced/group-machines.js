// Consoles, lab and plant machines, and the engines in the warehouse. Every shape
// is a file in models/glb, built by models/source/machine_*.py and wraparound_desk.py.
const FRONT=0, SIDE=-90, BACK=180, FAR=90;

// One copy per tag. `at` is the middle of its floor space; most stand in the
// middle of their tile.
const on=(tags,yaw,at=[12,12],model)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},at,yaw,...model && {model}}));
const kind=(name,placed,model,...copies)=>({name,placed,model,copies:copies.flat()});

const cabinets=[
    kind('Warning pylon',221,'warning-pylon',
        on('01F15',FRONT,[13.5,8.6],'warning-pylon-red'),on('02F105',FRONT,[13.5,8.6]),on('02F104 28F74 30F177',SIDE,[8.6,13.5])),
    kind('Control wall',290,'control-wall',
        on('03F158',SIDE,[4.2,12]),on('03F159 05F77 11F191 33F2',FRONT,[12,4.2],'control-wall-yellow')),
    kind('Server cabinet',211,'server-cabinet',
        on('04F60',SIDE,[8.2,12]),on('19F32',SIDE),on('19F35',FAR,[15.8,12]),
        on('04F61',FRONT,[12,8.2],'server-cabinet-vented'),on('19F33',FRONT,[12,11],'server-cabinet-vented'),
        on('04F62',BACK,[12,13],'server-cabinet-vented'),on('19F34',BACK,[12,15.8],'server-cabinet-vented')),
    kind('Slim drink machine',37,'slim-drink-machine',
        on('21F30 27F48',FRONT,[11.4,4]),on('21F31',SIDE,[4,11.4],'slim-drink-machine-small')),
    kind('Site lamp housing',211,'site-lamp-housing',
        on('27F102 27F105 22F29',FRONT),on('27F104 22F28',SIDE),on('27F103',FAR),on('27F106 22F30',BACK)),
    kind('Key wall',72,'key-wall',
        on('32F99',SIDE,[6,12]),on('32F102',FRONT,[12,6]),on('32F100',FAR,[6,12],'key-wall-grey'),on('32F101',BACK,[12,6],'key-wall-grey')),
];

const tanks=[
    kind('Specimen tank',236,'specimen-tank',on('03F160',-5)),
    kind('Specimen jar',7,'specimen-jar',on('03F161',FRONT)),
    kind('Lit capsule',93,'lit-capsule',
        on('03F154',SIDE,[8.6,12]),on('03F155',FRONT,[12,8.6]),on('26F32',SIDE,[12,14.6],'lit-capsule-boxed')),
    kind('Gas bottles',143,'gas-bottles',on('02F88',-45),on('02F89',135)),
    kind('Loose gas bottle',10,'loose-gas-bottle',on('02F90',FRONT,[16,12])),
    kind('Loose bottle tip',5,'loose-bottle-tip',on('02F91',-45)),
    kind('Blue ribbed canister',17,'blue-ribbed-canister',on('04F86',20)),
    kind('Beaded coil',53,'beaded-coil',on('05F46 50F52',FRONT)),
    kind('Drum pump',405,'drum-pump-blue',
        on('02F82',SIDE),on('02F83',FRONT),on('02F85',FAR),on('02F84 18F236',BACK,[12,12],'drum-pump')),
    // A length fills its tile from end to end, so a row of them joins. At full size
    // the cut at the tile's edge would take the rim at one end with it.
    {...kind('Insulated pipe length',154,'insulated-pipe-length',on('20F188',FRONT),on('20F189',SIDE)),scale:.9995},
    kind('Pipe post',24,'pipe-post',on('20F190',FRONT,[12,12],'pipe-post-footed'),on('20F191',FRONT,[12,12,0])),
    kind('Seamed lid',1,'seamed-lid',on('20F199',FRONT)),
];

const twin=(bays,side,front)=>[side && on(side,SIDE,[5.9,12],`twin-bay-console-${bays}`),front && on(front,FRONT,[12,5.9],`twin-bay-console-${bays}`)].filter(Boolean).flat();
const consoles=[
    // 33F5 and 33F6 stand on the raised floor of the control room.
    kind('Hooded console',204,'hooded-console',
        on('03F164 05F78',SIDE,[12,12],'hooded-console-mirrored'),on('03F165',FRONT),on('33F5',SIDE,[12,12,4],'hooded-console-mirrored'),on('33F6',FRONT,[12,12,4]),
        on('11F198',SIDE,[12,12],'hooded-console-cool-mirrored'),on('11F199',FRONT,[12,12],'hooded-console-cool')),
    kind('Twin bay console',98,'twin-bay-console-hatch',
        twin('hatch','11F202','11F203'),twin('globe','11F205','11F204'),twin('meters','11F213 33F7','11F214 33F8'),
        twin('traces','','11F215 33F9'),twin('bars','11F216 33F10','')),
    kind('Wooden kiosk',67,'wooden-kiosk',on('02F134',SIDE,[8.4,12]),on('02F135',FRONT,[12,8.4]),on('03F148',FRONT,[11,9.4])),
    kind('Orange control booth',97,'orange-control-booth',
        on('02F205 05F68',FRONT,[12,8]),on('02F206 03F136',SIDE,[8,12],'orange-control-booth-mirrored')),
    kind('Lab monitor desk',53,'lab-monitor-desk',on('03F166',FRONT,[10,10])),
    kind('Lab flask desk',76,'lab-flask-desk',on('03F167 04F206 05F65',FRONT,[12,8])),
    kind('Wraparound control desk',18,'wraparound-control-desk',
        {cells:{'19F11':[0,0,0],'19F9':[1,0,0],'19F10':[2,0,0]},yaw:FRONT},
        // One water plant has a desk with two middle tiles.
        {cells:{'20F11':[0,0,0],'20F9':[[1,0,0],[2,0,0]],'20F10':[3,0,0]},yaw:FRONT,model:'wraparound-control-desk-wide'},
        on('20F11',FRONT,[12,12],'wraparound-control-desk-left'),on('20F9',FRONT,[12,12],'wraparound-control-desk-middle'),
        on('20F10',FRONT,[12,12],'wraparound-control-desk-right')),
];

const plant=[
    kind('Stone power core',85,'stone-power-core',on('01F92',FRONT)),
    kind('Display stand',79,'display-stand',on('02F128 03F137 05F70',FRONT,[12,8.2]),on('02F129',SIDE,[8.2,12],'display-stand-mirrored')),
    kind('Floor intake',44,'floor-intake',
        {cells:{'02F93':[0,0,0],'02F92':[0,1,0]},at:[8.4,24],yaw:FRONT},{cells:{'05F172':[0,0,0],'05F171':[0,1,0]},at:[8.4,24],yaw:FRONT}),
    kind('Blue barrel machine',190,'blue-barrel-machine',on('04F85 27F49',FRONT),on('21F29',SIDE,[6,12],'blue-barrel-machine-gray')),
    kind('Twin instrument tower',25,'twin-instrument-tower',on('04F83',SIDE,[6.8,12.3]),on('04F84',FRONT,[13.2,6.6])),
    kind('Dark floor unit',205,'dark-floor-unit',on('28F154',FRONT),on('28F155',FRONT,[12,12],'dark-floor-unit-tall')),
    kind('Bed scanner',121,'bed-scanner-desk',
        on('03F170 05F47',FRONT),on('03F171 05F48',FRONT,[12,12],'bed-scanner-bed'),on('03F172 05F49',FRONT,[12,12],'bed-scanner-cabinet')),
    kind('Exam lamp',22,'exam-lamp',on('02F132',-57,[12.7,9.3])),
    kind('Treatment chair',1,'treatment-chair',on('03F210',FRONT,[11,9])),
];

const engines=[
    kind('Slim engine',68,'metro-powergrav-fitted',{cells:{'30F102':[0,0,0],'30F104':[1,0,0]},yaw:SIDE}),
    // The same engine on end is two storeys tall. The maps also stand its top half
    // on the floor alone, so each half is an object of its own.
    kind('Slim engine tail',33,'metro-powergrav-fitted-lower',on('30F106',-45)),
    kind('Slim engine bell',61,'metro-powergrav-fitted-upper',on('30F107',-45,[12,12,0])),
    kind('Upright turbine',110,'sd-turbo-fitted',on('30F100',45)),
    kind('Booster engine',59,'warehouse-booster-engine',{cells:{'30F103':[0,0,0],'30F105':[1,0,0]},yaw:SIDE}),
];

export default {
    breaks:'frame',
    runs:{
        1:'177:01F15 247:01F92',
        2:'280:02F82-85 286:02F88-93 301:02F104-105 324:02F128-129 328:02F132 330:02F134-135 399:02F205-206',
        3:'140:03F136-137 145:02F132 147:02F134 148:03F148 154:03F154-155 156:03F158-161 162:03F164-167 168:03F170-172 194:03F210 195:02F105',
        4:'216:04F60-62 237:04F83-86 321:04F206',
        5:'180:05F46-49 189:02F134 190:03F148 195:03F166 196:05F65 199:05F68 200:05F70 201:02F129 206:03F158 207:05F77-78 209:03F165 235:02F88 292:02F89 293:05F171-172',
        6:'239:02F88-89',
        8:'324:02F205-206 326:02F128-129 333:02F85 358:03F164-165 360:03F158-159 362:03F166-167 370:03F170-172',
        10:'325:02F128-129',
        11:'237:03F158 238:11F191 241:03F160-161 245:11F198-199 247:03F166 248:04F206 249:11F202-205 257:03F170-172 260:11F213-216',
        18:'116:02F88 221:02F82-83 223:18F236 224:02F85',
        19:'113:19F9-11 128:19F32-35',
        20:'111:20F9-11 114:19F33 204:20F188-191 208:20F199',
        21:'137:21F29-31',
        22:'145:22F28-30 211:19F32-35',
        23:'216:19F32-35',
        25:'95:02F132 122:19F33',
        26:'105:02F135 107:02F205-206 109:03F137 110:02F129 116:03F154-155 118:26F32 141:19F32-35',
        27:'183:27F48-49 191:19F32-33 221:27F102-106',
        28:'299:28F74 300:02F105 358:28F154-155',
        30:'99:30F100 100:30F102-107 144:30F177',
        32:'141:30F177 142:02F105 143:02F82-83 145:18F236 146:02F85 154:02F205-206 157:02F129 162:32F99-102',
        33:'70:03F158 71:33F2 74:33F5-10 119:02F88-89',
        50:'211:50F52 212:02F205-206 218:02F134-135 229:02F82-83 231:18F236 261:03F166-167 336:03F170',
    },
    kinds:[...cabinets,...tanks,...consoles,...plant,...engines],
};

// Arcade, casino and gym. 10F159 and 27F232 are listed with this family but are
// door sills lying in a gap in a wall, so they have no model here.
import {hoodedLights, islandLights, slotScreen} from './arcade-screens.js';

const one=(tag,at,more)=>({cells:{[tag]:[0,0,0]},at,...more});
const right={yaw:90}, left={yaw:270}, round={yaw:180,model:'exercise-bike-round-front'};

// A billiard table is two tiles long. Each facing has its own balls.
const long=(first,second,more)=>({cells:{[first]:[0,0,0],[second]:[0,1,0]},at:[12,26.4],...more});
const wide=(first,second,model)=>({cells:{[first]:[0,0,0],[second]:[1,0,0]},at:[23.6,12],yaw:270,model});
const island=(set,n)=>({cells:{[`${set}F${n+3}`]:[0,0,0],[`${set}F${n+1}`]:[1,0,0],[`${set}F${n+2}`]:[0,1,0],[`${set}F${n}`]:[1,1,0]}});

// One facing of the slot machine has a white door below, the other a dark grille.
const door=(tag,more)=>one(tag,[13.9,14.7],more);
const grille=(tag,more)=>one(tag,[15.2,15.8],{yaw:270,model:'slot-machine-grille',...more});
const lit=()=>'glaze';

export default {
    runs:{
        2:'267:02F68-74 303:02F106-108',
        3:'171:03F173-175 174:02F70 175:02F73 176:03F180 177:03F182-183 179:02F68-69',
        4:'196:04F40-49 206:03F180 207:04F51 208:03F182-183',
        5:'210:05F80-83 214:03F183 215:05F88-91 219:02F73 220:04F41 274:05F149-155 281:05F157',
        8:'313:08F182-183 315:05F154-155 321:08F190-191 366:08F238-241',
        10:'341:02F69 342:05F88-90 345:10F166-168 348:02F73 349:10F170 350:04F51 351:03F182-183 376:10F200-204 384:10F210',
        11:'253:08F238-241',
        12:'317:08F190-191',
        15:'225:15F76 226:02F72-74 229:03F180 230:04F51 231:03F182-183 233:02F68-69 380:15F247 381:15F249',
        28:'362:28F164-165',
        35:'266:35F182-189',
    },
    kinds:[
        {name:'Vaulting box',placed:37,model:'vaulting-box',
            copies:[one('02F68',[7,12.1]),one('02F69',[11.9,13],right),one('04F40',[8.9,11.9]),one('04F41',[11.9,10.5],right)]},
        {name:'Gym weights',placed:68,
            copies:Object.entries({
                'spoked-dumbbell':[['02F70',8.6,13],['04F45',10.6,12],['10F166',8.6,12.5]],
                'barbell-set':[['03F173',11.6,13.8],['04F42',13.6,12],['05F88',12.4,13.6]],
                'weight-stack':[['03F174',7.4,14.4],['04F43',9.4,13.4],['05F89',9.4,16]],
                'leaning-weights':[['03F175',8.6,12.6],['04F44',10.1,11.2],['05F90',9.4,14]],
                'barbell-pair':[['15F249',12,12]],
                'barbell-trio':[['15F247',12,11.7]],
            }).flatMap(([model,spots])=>spots.map(([tag,...at])=>one(tag,at,{model})))},
        {name:'Parallel bars',placed:34,model:'parallel-bars',
            copies:[one('03F180',[8,12]),one('05F91',[9.9,12]),one('04F51',[12,11.5],right)]},
        // The sprites round the housing under the saddle in one facing and under the handlebars in the other.
        {name:'Exercise bike',placed:58,model:'exercise-bike',
            copies:[one('02F73',[12.5,17.1]),one('04F48',[14.5,15.6]),
                one('02F74',[12.5,17.1],round),one('04F49',[14.5,15.6],round),one('10F170',[12,13],round)]},
        {name:'Treadmill',placed:52,model:'treadmill',
            copies:[one('03F183',[8.7,12]),one('03F182',[12,10.8],right)]},
        {name:'Gym rings',placed:7,model:'gym-rings',hangs:true,
            copies:[one('02F71',[4,10]),one('04F46',[6,8.3]),one('10F167',[4,10]),one('15F76',[4,10])]},
        // Lengths of rope stack from storey to storey, so each one fills its tile.
        {name:'Gym ropes',placed:15,model:'gym-ropes',hangs:true,
            copies:[one('02F72',[4,10,0]),one('04F47',[6,8.3,0]),one('10F168',[4,10,0])]},
        {name:'Gunman target',placed:5,model:'gunman-target',
            copies:[one('02F106',[15,15.6]),one('02F107',[15.6,15],left)]},
        {name:'Bullseye target',placed:3,model:'bullseye-target',copies:[one('02F108',[14.6,16.8])]},
        {name:'Gaming island',placed:31,model:'gaming-island',surface:lit,build:islandLights,
            copies:[island('05',80),island('08',238)]},
        {name:'Pool table',placed:37,model:'pool-table',
            copies:[long('05F151','05F150'),long('10F201','10F200'),
                ...[['05F152','05F153'],['08F182','08F183'],['10F202','10F203']].map(pair=>wide(...pair,'pool-table-full-frame'))]},
        {name:'Brown pool table',placed:14,model:'brown-pool-table',
            copies:[long('35F183','35F182'),wide('35F184','35F185','brown-pool-table-runners')]},
        {name:'Slot machine',placed:69,model:'slot-machine',surface:lit,build:slotScreen,
            copies:[door('08F190'),door('10F210'),door('28F164'),door('35F188',{model:'maroon-slot-machine'}),
                grille('05F149'),grille('08F191'),grille('28F165'),grille('35F189',{model:'maroon-slot-machine-grille',shape:'dark'})]},
        {name:'Cue rack',placed:38,model:'cue-rack',
            copies:[one('05F154',[12,2.6]),one('10F204',[12,2.6]),one('05F155',[2.6,13],left)]},
        {name:'Hooded cabinet',placed:3,model:'hooded-arcade-cabinet',surface:lit,build:hoodedLights,copies:[one('05F157',[14.5,16.5])]},
        // The People Tubes paint theirs blue all over.
        {name:'Blue hooded cabinet',placed:6,model:'blue-arcade-cabinet',surface:lit,build:hoodedLights,
            copies:[one('35F186',[14.5,16.5],left),one('35F187',[14.5,16.5])]},
    ],
};

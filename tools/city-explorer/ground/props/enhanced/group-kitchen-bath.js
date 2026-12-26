// Kitchen, bath and cleaning. The models come from models/source/: bath_tubs.py,
// washbasins.py, toilets.py, kitchen_appliances.py, cleaning_gear.py and
// coffee_machine.py.

// One sprite's place in its tile. Yaw 270 is the same object against the other wall.
const one=(tag,at,yaw=0,model)=>({cells:{[tag]:[0,0,0]},at,yaw,...model && {model}});

export default {
    runs:{
        1:'298:01F150',
        2:'311:02F115',
        3:'112:02F115 114:01F150',
        4:'195:04F39',
        5:'172:02F115',
        7:'285:07F81 287:02F115',
        8:'299:08F166',
        10:'299:10F109',
        11:'137:11F57-58',
        12:'209:02F115 244:12F60',
        14:'99:14F28-29 121:14F53-57 128:14F60 138:14F72 152:14F90-94 163:14F102-105 169:14F108',
        15:'216:02F115 252:15F104-106 258:15F111 260:15F113 267:15F120-124 276:15F129-132',
        19:'136:19F49 143:19F58-59',
        21:'133:21F22 134:02F115',
        22:'175:22F58-59 177:02F115',
        23:'165:02F115',
        25:'103:25F28',
        27:'164:27F29',
        28:'313:28F89 316:28F92-93 392:28F195-196',
        30:'93:01F150 153:12F60',
        33:'139:33F107 141:33F110-111',
        35:'145:35F15-18',
        37:'435:37F192-193',
        50:'256:50F115 257:14F55-56',
    },
    kinds:[
        {name:'Tiled basin',placed:143,copies:[
            one('12F60',[12,8],0,'white-tiled-basin'),
            one('19F58',[12,8],0,'sewer-tiled-basin'),
            one('19F59',[8,12],270,'sewer-tiled-basin'),
            one('21F22',[8,12],270,'rose-tiled-basin'),
            one('22F58',[12,8],0,'sand-tiled-basin'),
            one('22F59',[8,12],270,'sand-tiled-basin'),
            one('27F29',[8,12],270,'slate-tiled-basin'),
            one('28F92',[12,8],0,'slum-tiled-basin'),
            one('28F93',[8,12],270,'slum-tiled-basin'),
            one('33F110',[12,8],0,'scrap-tiled-basin'),
            one('33F111',[8,12],270,'scrap-tiled-basin'),
            one('35F15',[8,12],270,'peach-tiled-basin'),
        ]},
        {name:'Pedestal basin',placed:22,model:'pedestal-basin',copies:[
            one('14F60',[16,15]),
            one('15F113',[14.5,9.5]),
            one('28F196',[8.5,17.3],0,'broken-pedestal-basin'),
        ]},
        {name:'High toilet',placed:12,model:'cream-high-toilet',copies:[one('35F17',[12,10]),one('35F18',[10.5,14],270)]},
        {name:'Low toilet',placed:19,model:'tan-low-toilet',copies:[
            one('14F108',[15.8,14.8]),
            one('15F111',[14,13]),
            one('28F195',[12.5,12.5],0,'drab-low-toilet'),
        ]},
        {name:'Drum toilet',placed:7,copies:[one('37F192',[8.2,12],270,'drum-toilet'),one('37F193',[12,8.2],0,'drum-toilet-unchained')]},
        {name:'Clawfoot bath',placed:3,model:'clawfoot-bath',copies:[{cells:{'14F29':[0,0,0],'14F28':[0,1,0]},at:[14.5,27.4],yaw:90}]},
        {name:'Red bath',placed:7,model:'red-roll-bath',copies:[
            {cells:{'14F72':[0,0,0],'14F90':[1,0,0]},at:[24,12]},
            {cells:{'15F129':[0,0,0],'15F130':[1,0,0]},at:[25,15.9]},
        ]},
        {name:'Gilt bath',placed:17,model:'gilt-bath',copies:[
            {cells:{'14F92':[0,0,0],'14F91':[0,1,0]},at:[12.5,24.9],yaw:90},
            {cells:{'15F132':[0,0,0],'15F131':[0,1,0]},at:[8.5,23.1],yaw:90},
            {cells:{'14F93':[0,0,0],'14F94':[1,0,0]},at:[24.5,15.5],yaw:180},
        ]},
        {name:'Blue fridge',placed:20,model:'blue-fridge',copies:[one('14F53',[8.2,14],270),one('15F120',[14.1,16],270),one('50F115',[11.5,18],270)]},
        {name:'Tan fridge',placed:14,model:'tan-fridge',copies:[
            one('14F102',[8,15],270),
            one('14F103',[16.9,12.5]),
            one('15F104',[16,15],270),
            one('15F105',[15.5,14.5]),
        ]},
        {name:'Blue cooker',placed:27,model:'blue-cooker',copies:[
            one('14F54',[13.5,15.5],270),
            one('14F55',[16.8,12]),
            one('15F121',[15.5,14.5],270),
            one('15F122',[15,15]),
        ]},
        {name:'Tan cooker',placed:11,model:'tan-cooker',copies:[one('14F104',[16,13]),one('14F105',[14,16],270),one('15F106',[14,15.2])]},
        {name:'Blue sink unit',placed:44,model:'blue-sink-unit',copies:[
            one('14F56',[15.5,12.5]),
            one('14F57',[12,15.7],270,'blue-sink-unit-dark'),
            one('15F123',[15.5,15.7]),
            one('15F124',[14.5,13.5],270,'blue-sink-unit-dark'),
        ]},
        {name:'Wet floor sign',placed:129,model:'wet-floor-sign',copies:[
            one('02F115',[14.6,15]),
            one('10F109',[11.4,11.4]),
            one('35F16',[14.6,15.5],0,'wet-floor-sign-amber'),
        ]},
        {name:'Mop and bucket',placed:43,model:'mop-and-bucket',copies:[
            one('04F39',[16,13.5],0,'mop-and-red-bucket'),
            one('11F57',[17.3,11.5]),
            one('19F49',[10,12]),
            one('28F89',[17.3,11.5]),
            one('33F107',[16,13.6]),
        ]},
        // These two hang on the wall behind them, which is 3 units thick.
        {name:'Hand dryer',placed:4,model:'hand-dryer',copies:[one('11F58',[14.9,3,10])]},
        {name:'Mirror cabinet',placed:9,copies:[one('07F81',[3,14.9,8.9],270,'mirror-cabinet'),one('25F28',[3,14.9,8.9],270,'mirror-cabinet-pale')]},
        {name:'Coffee machine',placed:28,model:'coffee-machine',copies:[one('01F150',[12,14]),one('08F166',[14,12],90)]},
    ],
};

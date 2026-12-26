// Shelves, wardrobes and cabinets. The models come from shelving.py, cabinets.py,
// sideboards.py, lockers.py, smashed_appliances.py and shop_fittings.py in
// models/source. Most stand with their back just clear of the wall, which fills
// the first three units of a tile. `at` is the middle of the footprint.
const one=(tag,at,yaw=0,more={})=>({cells:{[tag]:[0,0,0]},at,yaw,...more});
// Two tiles side by side, facing south, or one behind the other, facing east.
const south=(left,right,at,more={})=>({cells:{[left]:[0,0,0],[right]:[1,0,0]},at,...more});
const east=(near,far,at,more={})=>({cells:{[near]:[0,0,0],[far]:[0,1,0]},at,yaw:-90,...more});

const kinds=[
    {
        name:'Wall shelving',
        placed:59,
        copies:[
            east('05F124','05F125',[7.95,26.5],{model:'wall-shelving-books',swaps:{'14F30':'05F124','14F31':'05F125','15F184':'05F125'}}),
            south('05F126','05F127',[26.5,7.95],{model:'wall-shelving-drawers',swaps:{'14F32':'05F126','14F33':'05F127'}}),
            // The maps place each of these halves once without its partner.
            one('15F184',[7.95,2.5],-90,{model:'wall-shelving-books',tile:[0,1,0],size:[1,2,1]}),
            one('14F33',[2.5,7.95],0,{model:'wall-shelving-drawers',tile:[1,0,0],size:[2,1,1]}),
        ],
    },
    {
        name:'Painted sideboard',
        placed:15,
        model:'painted-sideboard',
        copies:[
            south('05F128','05F129',[24,10.55],{swaps:{'14F35':'05F129'}}),
            east('05F131','05F130',[10.55,24]), east('50F101','50F100',[10.55,24]),
        ],
    },
    {
        name:'Sliding-door sideboard',
        placed:16,
        model:'sliding-door-sideboard',
        copies:[
            south('15F141','15F142',[25,10.35]),
            east('14F69','14F68',[10.35,27],{model:'sliding-door-sideboard-mirrored'}),
            east('15F140','15F139',[10.35,24.5],{model:'sliding-door-sideboard-mirrored'}),
        ],
    },
    {
        name:'Red lacquer cabinet',
        placed:5,
        model:'red-lacquer-cabinet',
        copies:[south('14F75','14F76',[26,10.03],{swaps:{'15F145':'14F75'}}), east('15F144','15F143',[16.73,23.5])],
    },
    {
        name:'Marble vanity',
        placed:6,
        model:'marble-vanity',
        copies:[south('14F81','14F82',[24.6,9.9]), east('15F150','15F149',[9.9,24.6],{model:'marble-vanity-mirrored'})],
    },
    {
        name:'Glass-front cabinet',
        placed:32,
        model:'glass-front-cabinet',
        copies:[
            one('14F88',[12,10.35]), one('15F158',[12,10.35]),
            one('15F157',[12,10.35],0,{model:'glass-front-cabinet-mirrored'}), one('14F89',[10.35,12],-90,{model:'glass-front-cabinet-mirrored'}),
            // This one stops short of the wall beside it.
            one('14F87',[13.5,10.35],0,{model:'glass-front-cabinet-short'}),
        ],
    },
    {
        name:'Bedside cabinet',
        placed:32,
        model:'bedside-cabinet',
        copies:[one('14F107',[17.9,17.95]), one('50F125',[13,12.95]), one('28F199',[14.5,9.05],0,{model:'bedside-cabinet-worn'})],
    },
    {
        name:'Legged cabinet',
        placed:36,
        model:'legged-cabinet',
        copies:[
            south('14F118','14F119',[24.4,12.25]),
            east('14F117','14F116',[13.25,26.4],{model:'legged-cabinet-open'}),
            south('28F187','28F188',[24.4,12.25],{model:'legged-cabinet-broken'}),
        ],
    },
    {
        name:'Plank sideboard',
        placed:48,
        model:'plank-sideboard',
        copies:[
            south('14F120','14F121',[25.5,10.97]),
            east('14F123','14F122',[10.97,25.5],{model:'plank-sideboard-left-bay'}),
            south('28F177','28F178',[25.5,10.8],{model:'plank-sideboard-wrecked'}),
            east('28F175','28F176',[10.8,25.5],{model:'plank-sideboard-wrecked'}),
            // One half stands alone.
            one('28F176',[10.8,1.5],-90,{model:'plank-sideboard-wrecked',tile:[0,1,0],size:[1,2,1]}),
        ],
    },
    {
        name:'Green lockers',
        placed:119,
        model:'green-lockers',
        copies:[
            one('02F98',[8.2,12.6],-90), one('28F70',[8.2,12.6],-90), one('02F99',[12.6,8.2]), one('28F71',[12.6,8.2]),
            one('02F101',[11.57,12.6],-90,{model:'green-lockers-open'}), one('28F73',[11.57,12.6],-90,{model:'green-lockers-open'}),
            one('28F72',[12.6,9.04],0,{model:'green-lockers-smashed'}), one('33F182',[12.6,9.04],0,{model:'gray-lockers-smashed'}),
        ],
    },
    {
        name:'Partitioned booths',
        placed:6,
        model:'partitioned-booths',
        copies:[one('02F96',[12,8.5]), one('02F97',[8.5,12],-90,{model:'partitioned-booths-mirrored'})],
    },
    {
        name:'Smashed fridge',
        placed:51,
        model:'smashed-fridge',
        copies:[one('28F191',[13.05,14.75],-90), one('28F192',[13.55,11.61],0,{model:'smashed-fridge-torn'})],
    },
    {
        name:'Smashed cooker',
        placed:34,
        model:'smashed-cooker',
        copies:[one('28F193',[12.83,11.8],-90), one('28F194',[12.2,10.63],0,{model:'smashed-cooker-torn'})],
    },
    {
        name:'Warehouse rack',
        placed:140,
        model:'warehouse-rack',
        copies:[
            one('30F163',[12.4,12]), one('30F165',[12,12.4],-90,{model:'warehouse-rack-oak'}),
            one('30F164',[13.5,12.7],321,{model:'warehouse-rack-maroon'}),
            one('30F167',[13.9,12.5],0,{model:'warehouse-rack-low'}), one('30F166',[13.4,13.5],298,{model:'warehouse-rack-low-pale'}),
        ],
    },
    {name:'Louvered counter',placed:1,model:'louvered-counter',copies:[east('08F134','08F133',[16,24])]},
    {
        name:'Uniform display case',
        placed:25,
        model:'uniform-display-case',
        copies:[one('07F28',[12,12],-90), one('07F27',[12,12],0,{model:'uniform-display-case-navy'})],
    },
    // The trellis hangs outside an upper wall, so it starts below the floor's surface.
    {name:'Flower trellis',placed:155,model:'flower-trellis',copies:[one('07F29',[13.4,4.13,.05]), one('07F30',[4.13,13.4,.05],-90)]},
];

export default {
    runs:{
        2:'294:02F96-99 298:02F101',
        5:'250:05F124-131',
        7:'234:07F27-30',
        8:'267:08F133-134',
        14:'101:14F30-33 105:05F128 106:14F35 136:14F68-69 139:14F75-76 143:14F81-82 149:14F87-89 168:14F107 177:14F116-123',
        15:'257:14F107 284:15F139-145 291:14F76 294:15F149-150 296:14F81-82 302:15F157-158 304:14F89 327:14F30 328:15F184 329:14F32-33',
        28:'295:28F70-73 372:28F175-178 384:28F187-188 388:28F191-194 396:28F199',
        30:'137:30F163-167',
        33:'182:33F182',
        50:'240:14F30 241:15F184 242:14F32-33 244:50F100-101 263:50F125',
    },
    kinds,
};

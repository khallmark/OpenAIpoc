// Counters, bars and desks, from the scripts beside models/source/counter_parts.py.
// The maps join runs and corners in many orders, so each piece is a model of its
// own. North is y-: a run has its outer side to the north, and a corner turns from
// north to east.
const at=(model,tag,yaw=0)=>({model,cells:{[tag]:[0,0,0]},yaw});
// Four sprites of one piece, turned by 0, 90, 180 and 270 degrees.
const turns=(model,set,numbers)=>numbers.map((n,i)=>at(model,set+n,i*90));

export default {
    runs:{
        1:'239:01F83-90 281:01F131-135',
        2:'237:02F36-43',
        4:'179:04F22-29',
        6:'237:06F27-28 285:06F77-79 290:06F82-83 304:06F96 373:06F185-192',
        7:'263:07F58-62 268:07F64-65 273:07F69-73',
        8:'200:08F54-55 202:06F79 203:08F57 204:06F28 205:06F96 206:06F82-83',
        10:'243:10F51-58',
        11:'126:11F39 127:11F42',
        12:'226:12F42-49 309:12F136',
        15:'195:15F45-52 206:15F57',
        28:'353:28F143-145',
        35:'133:35F1-8',
        50:'183:50F11-16 189:50F18',
    },
    kinds:[
        {name:'Senate counter',placed:80,copies:[
            ...turns('senate-counter-run','01F',[86,88,90,84]), ...turns('senate-counter-corner','01F',[89,87,83,85]),
        ]},
        {name:'Inlaid table',placed:132,copies:[
            ...turns('inlaid-table-run','02F',[41,38,37,42]), ...turns('inlaid-table-corner','02F',[40,36,39,43]),
            ...turns('inlaid-table-run','04F',[27,24,23,28]), ...turns('inlaid-table-corner','04F',[26,22,25,29]),
        ]},
        // The long desk spans three tiles, but many rooms lack its tip.
        {name:'Curved desk',placed:92,copies:[
            {model:'curved-desk-short-senate',cells:{'01F135':[0,0,0],'01F134':[0,1,0]},yaw:90},
            {model:'curved-desk-short-office',cells:{'07F73':[0,0,0],'07F72':[0,1,0]},yaw:90},
            {model:'curved-desk-long-senate',cells:{'01F132':[0,0,0],'01F131':[1,0,0]}},
            {model:'curved-desk-long-office',cells:{'07F70':[0,0,0],'07F69':[1,0,0]}},
            at('curved-desk-tip-senate','01F133'), at('curved-desk-tip-office','07F71'),
        ]},
        // Some rooms hold half a desk without its partner.
        {name:'Reception desk',placed:86,copies:[
            ...turns('reception-desk-right','06F',[28,79,77,82]), ...turns('reception-desk-left','06F',[96,27,78,83]),
            at('reception-desk-right','08F54',180), at('reception-desk-left','08F55',180), at('reception-desk-left','08F57',90),
        ]},
        {name:'White bar',placed:115,copies:[
            ...turns('white-bar-run','06F',[187,186,185,188]), ...turns('white-bar-corner','06F',[191,192,189,190]),
            ...turns('pale-bar-run','15F',[47,46,45,48]), ...turns('pale-bar-corner','15F',[51,52,49,50]),
            at('pale-bar-drinks','15F57',90),
        ]},
        {name:'Draped counter',placed:434,copies:[
            at('draped-counter-run','07F60'), at('draped-counter-run','07F58',270), at('draped-counter-front','07F61'),
            at('draped-counter-corner-nw','07F64'), at('draped-counter-corner-ne','07F59'),
            at('draped-counter-corner-se','07F65'), at('draped-counter-corner-sw','07F62'),
        ]},
        {name:'Splayed bar table',placed:195,copies:[
            ...turns('splayed-bar-run','12F',[45,47,48,43]), ...turns('splayed-bar-corner','12F',[44,46,49,42]),
            ...turns('splayed-bar-golden-run','35F',[4,6,7,2]), ...turns('splayed-bar-golden-corner','35F',[3,5,8,1]),
        ]},
        {name:'Lime counter',placed:38,copies:[
            ...turns('lime-counter-run','10F',[52,55,57,54]), ...turns('lime-counter-corner','10F',[56,58,53,51]),
        ]},
        {name:'Stone-topped park table',placed:6,copies:[at('park-table-plain','11F39'), at('park-table-grooved','11F42')]},
        {name:'Cash desk',placed:21,copies:[at('cash-desk','12F136')]},
        {name:'Slum counter',placed:22,copies:[
            at('slum-counter-across','28F145'), at('slum-counter-right','28F143'), at('slum-counter-left','28F144',180),
        ]},
        {name:'Club table',placed:638,copies:[
            at('club-table-row','50F12'), at('club-table-row','50F15',90), at('club-table-row','50F14',270),
            at('club-table-round','50F11'), at('club-table-round','50F13',90), at('club-table-round','50F16',270),
            at('club-table-square','50F18'),
        ]},
    ],
};

// Banks of earth in the Astrodome, from models/source/building_block_10.py. A bank falls to
// +x at 0 and to +y at 90. A corner falls to both, so one file serves every turn.
const banks=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));

export default {
    runs:{10:'251:10F59-72'},
    kinds:[
        // They stand on the storey below, or go on through the floor, so their feet are not in the dark.
        {name:'Earth bank',placed:416,hangs:true,copies:[
            ...banks('earth-bank-lower',{'10F59':0,'10F60':90,'10F61':180,'10F62':-90}),
            ...banks('earth-bank-upper',{'10F63':0,'10F64':90,'10F65':180,'10F66':-90}),
            ...banks('earth-bank-corner',{'10F67':0,'10F69':90,'10F68':180,'10F70':-90}),
            ...banks('earth-bank-inner-corner',{'10F71':0,'10F72':90}),
        ]},
    ],
};

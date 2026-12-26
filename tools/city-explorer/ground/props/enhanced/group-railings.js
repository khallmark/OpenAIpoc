// Railings, from models/source/railings.py. A railing is a wall of the maps, and its
// model stands in for the whole wall. The model runs along x on the middle of its tile's
// edge, 13 steps along and one step in, so its ends meet the next railing's.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        2:'82:02L8-14 152:02R7-13',
        5:'73:02L8-9 76:02L11 78:02L13 130:02R7-9 135:02R12-13',
        8:'108:02L8 112:08L45-47 154:02R7-9',
        10:'102:02L8-9 105:02L11-14 174:02R7-9 179:02R12-13',
        18:'78:02L8-9 81:02L11 83:02L13 98:02R7',
        20:'56:02L8 59:02L11-12 61:02L9 62:02L13-14 64:02L9 67:02L8 88:02R7 89:02R9-11 92:02R8 93:02R8 94:02R12-13 98:02R7',
        21:'43:02L8-9 46:02L11 48:02L13 90:02R7-9 95:02R12-13',
        23:'47:02L11',
        26:'53:02L8 55:02L11-12 57:02L9 58:02L13-14 87:02R7 88:02R9 89:02R8 92:02R12-13',
        30:'22:02L8-9 43:02R7-9',
        32:'61:02L8 92:02R7 93:02R9',
        33:'34:02L8-9 37:02L11-14 59:02R7 60:02R9',
        50:'107:02L8-9 110:02L11 112:02L13 166:02R7-9 171:02R12-13',
    },
    kinds:[
        {name:'Deck railing',placed:16278,fence:true,over:2,copies:[
            ...rails('deck-railing',{'02L8':90,'02R7':0}),
            // On stairs they climb along x at 0 and along y at 90, and come down at half a turn more.
            ...rails('deck-railing-stairs',{'02L12':90,'02L13':-90,'02R13':0,'02R11':180}),
            ...rails('deck-railing-stairs-below',{'02L11':90,'02L14':-90,'02R12':0,'02R10':180}),
            ...rails('deck-railing-stairs-above',{'02L10':90,'02L9':-90,'02R8':0,'02R9':180}),
        ]},
        // One rail beside the ramp of the Port, over two tiles and two storeys.
        {name:'Ramp rail',placed:3,fence:true,copies:Object.entries({'08L45':[1,0],'08L47':[0,0],'08L46':[0,1]}).map(([tag,[y,z]])=>
            ({model:'ramp-rail',size:[1,2,2],tile:[0,y,z],yaw:-90,at:[1.25,24-24*y,18.2-20*z],cells:{[tag]:[0,0,0]}}))},
    ],
};

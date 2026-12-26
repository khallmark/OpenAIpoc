// Railings of the Sewage Works and the slums, from models/source/sewer_railings.py.
// They stand like the deck railings in group-railings.js.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        19:'57:19L21-27 91:19R22-28',
        28:'139:19L21 140:19L26-27 142:19L24-25 144:19L22-23 221:19R22 222:19R28 223:19R23-27',
    },
    kinds:[
        {name:'Sewer railing',placed:3710,fence:true,over:2,copies:[
            ...rails('sewer-railing',{'19L21':90,'19R22':0}),
            // On stairs they climb along x at 0 and along y at 90, and come down at half a turn more.
            ...rails('sewer-railing-stairs',{'19L25':90,'19L22':-90,'19R27':0,'19R25':180}),
            ...rails('sewer-railing-stairs-below',{'19L24':90,'19L23':-90,'19R26':0,'19R24':180}),
            ...rails('sewer-railing-stairs-above',{'19L27':90,'19L26':-90,'19R28':0,'19R23':180}),
        ]},
    ],
};

// Railings of the Arms Factory, from models/source/arms_railings.py. They stand and turn
// like the deck railings in group-railings.js.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{22:'48:22L10-11 51:22L14-16 77:22L48 95:22R11-17'},
    kinds:[
        {name:'Arms Factory railing',placed:581,fence:true,over:2,copies:[
            ...rails('arms-railing',{'22L10':90,'22R11':0}),
            ...rails('arms-railing-stairs',{'22L14':90,'22L15':-90,'22R17':0,'22R15':180}),
            ...rails('arms-railing-stairs-below',{'22L16':-90,'22R16':0,'22R14':180}),
            ...rails('arms-railing-stairs-above',{'22L48':90,'22L11':-90,'22R12':0,'22R13':180}),
        ]},
    ],
};

// The wooden stairs of the Corporate HQ, from models/source/stairs_07.py. A flight climbs
// along x at 0 and along y at 90, over two tiles. With a handrail it has a third part in the
// storey above. Every part is a model of its own and closed, so that it can break alone.
const part=(model,tags,more)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0],...more}));

export default {
    runs:{7:'212:07F4 213:07F6 216:07F9-22'},
    kinds:[
        {name:'Headquarters stairs',placed:169,copies:[
            ...part('hq-stairs-lower',{'07F10':0,'07F4':180}),
            ...part('hq-stairs-upper',{'07F9':0,'07F6':180}),
            // The handrail leaves its tile through the top, where the stairwell is open.
            ...part('hq-stairs-lower-railed',{'07F22':0,'07F19':90,'07F14':180,'07F11':270},{rises:1}),
            ...part('hq-stairs-upper-railed',{'07F21':0,'07F18':90,'07F16':180,'07F13':270}),
            ...part('hq-stairs-rail-above',{'07F20':0,'07F17':90,'07F15':180,'07F12':270}),
        ]},
    ],
};

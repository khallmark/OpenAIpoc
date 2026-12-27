// The grass slopes of the Corporate HQ grounds, from models/source/corphq_hills.py. A
// straight slope climbs towards x+ at yaw 0, and a corner towards x+ and y+.
const slope=(model,yaw,tag)=>({model:`corphq-hill-${model}`,yaw,at:[12,12,0],cells:{[tag]:[0,0,0]}});

export default {
    runs:{7:'349:07F159-172'},
    // Slopes that climb away from the original camera are drawn with a sprite of their own
    // behind the atlas, see slopeTwin in scenery.js. It has the same number in every pack.
    lent:{7:'416:07F165-166 418:07F169-172'},
    kinds:[{name:'Grass slope',placed:3700,hangs:true,copies:[
        slope('pale-lower',0,'07F169'),slope('pale-upper',0,'07F170'),
        slope('dark-lower',90,'07F165'),slope('dark-upper',90,'07F166'),
        slope('dark-lower',180,'07F160'),slope('dark-upper',180,'07F159'),
        slope('pale-lower',-90,'07F161'),slope('pale-upper',-90,'07F162'),
        slope('fold-pale-dark-lower',0,'07F171'),slope('fold-pale-dark-upper',0,'07F172'),
        slope('fold-dark-lower',90,'07F168'),slope('fold-dark-upper',90,'07F167'),
        slope('fold-dark-pale-lower',180,'07F164'),slope('fold-dark-pale-upper',180,'07F163'),
    ]}],
};

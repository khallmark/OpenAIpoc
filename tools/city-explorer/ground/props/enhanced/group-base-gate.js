// The steel frame round a door of the X-COM base, from models/source/base_gate.py.
// Like the other base equipment it stands at the storey's own zero.
const post='base-gate-post';

export default {
    runs:{37:'302:37F31-38'},
    kinds:[
        {name:'Base gate frame',placed:15,model:'base-gate-frame',copies:[
            {cells:{'37F38':[0,0,0],'37F37':[0,3,0],'37F36':[0,0,1],'37F35':[0,3,1],
                '37F34':[0,0,2],'37F33':[0,1,2],'37F32':[0,2,2],'37F31':[0,3,2]},at:[12,48,0]},
            // The wrecked sector 34 has one post without its top, and the upper half of another.
            {model:post,cells:{'37F37':[0,0,0],'37F35':[0,0,1]},at:[12,12,0]},
            {model:post,cells:{'37F35':[0,0,0]},tile:[0,0,1],size:[1,1,2],at:[12,12,-20]}]},
    ],
};

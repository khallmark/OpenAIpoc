// Feet, risers and bends of the big pipes. The models come from pipe_feet_and_bends.py
// and steel_pipe.py in models/source. Each piece fills its tile from edge to edge.
const on=(tags,model,yaw=0)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},model,yaw}));

export default {
    runs:{
        20:'132:20F86-87',
        21:'213:21F142-143',
        22:'160:21F142-143 169:22F52 171:22F54',
        23:'276:22F54 277:21F142-143',
        25:'162:25F129 163:21F143',
        26:'195:21F143 205:22F54',
        27:'243:27F124-125 245:22F54 246:21F142-143',
        28:'307:28F82 311:28F86-87',
    },
    kinds:[
        {name:'Pipe foot',placed:454,copies:[...on('21F143','pipe-foot-steel'),...on('20F87','pipe-foot-teal'),...on('28F87','pipe-foot-scorched')]},
        {name:'Pipe riser',placed:403,copies:[...on('21F142 25F129','steel-stack-pipe'),...on('20F86','pipe-riser-teal'),...on('28F86','pipe-riser-scorched')]},
        {name:'Pipe bend',placed:414,copies:[
            ...on('22F52 27F124','pipe-bend-steel-rising'),...on('27F125','pipe-bend-steel-rising',180),
            ...on('22F54','pipe-bend-steel-hanging'),...on('28F82','pipe-bend-scorched-hanging')]},
    ],
};

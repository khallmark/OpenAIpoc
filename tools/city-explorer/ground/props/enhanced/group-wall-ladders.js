// Ladders and wall bars, from models/source/wall_ladders.py. Each sprite is one storey
// of one. A model is drawn where it stands at a left wall, and `mirrored` for a right one.
const on=looks=>Object.entries(looks).flatMap(([model,tags])=>tags.split(' ').map(tag=>
    ({model,cells:{[tag]:[0,0,0]},at:[12,12,0],mirrored:tag[2]==='R'})));

export default {
    runs:{3:'44:03L34-35 77:03R33-34',4:'80:04L34-35 83:04L37 143:04R36-37',5:'116:05R18-19',10:'111:10L35-36 183:10R34-35',12:'74:12L9',15:'51:15L2 111:15R1 144:15R43 145:10R35'},
    kinds:[
        {name:'Wall ladder',placed:147,wall:true,hangs:true,copies:on({
            'wall-ladder-brown':'10L35','wall-ladder-brown-foot':'10L36','wall-ladder-pale':'10R35','wall-ladder-pale-foot':'10R34 15R43',
            'wall-ladder-red':'03L34','wall-ladder-red-foot':'03L35','wall-ladder-gold':'03R34 05R19','wall-ladder-gold-foot':'03R33 05R18'
        })},
        {name:'Wall bars',placed:97,wall:true,hangs:true,copies:on({
            'wall-bars-brown':'04L35','wall-bars-brown-foot':'04L34','wall-bars-gold':'04R37','wall-bars-gold-foot':'04R36'
        })},
        {name:'Pool ladder',placed:2,wall:true,hangs:true,copies:on({'pool-ladder':'04L37'})},
        // No wall stands behind these.
        {name:'Steel ladder',placed:54,wall:true,replaces:true,hangs:true,copies:on({'tank-ladder':'15L2 15R1','backed-ladder':'12L9'})},
    ],
};

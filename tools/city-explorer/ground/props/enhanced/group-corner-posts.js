// Posts with a foot wider than the shaft, from models/source/corner_posts.py. A post is a
// left wall of the maps, and the model replaces it. Most stand where two walls meet, in
// the low corner of the tile, and the foot of some reaches one step round that corner.
const posts=models=>Object.entries(models).flatMap(([model,tags])=>tags.split(' ').map(tag=>({model,cells:{[tag]:[0,0,0]},at:[0,0,0]})));

export default {
    runs:{
        2:'131:02L59',
        5:'89:05L48-49',
        18:'86:18L32',
        19:'68:19L40',
        20:'70:20L39',
        21:'70:21L42-43 72:19L40',
        22:'74:19L40',
        23:'68:21L42-43',
        25:'68:19L40',
        26:'50:19L40',
        27:'89:27L50 90:19L40',
        30:'31:19L40',
        33:'46:19L40',
    },
    kinds:[
        {name:'Corner post',placed:1183,fence:true,hangs:true,over:2,copies:posts({
            'splayed-post':'19L40',
            'splayed-post-mossy':'20L39',
            'truss-post':'05L49 21L43 27L50 02L59',
            'truss-post-headed':'05L48 21L42',
            'garden-post':'18L32',
        })},
    ],
};

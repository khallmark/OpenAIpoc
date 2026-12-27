// The steel under and inside the buildings, from models/source/truss_cages.py. Each
// piece fills its tile from floor to floor and goes on in the next one. The frame of the
// Power Station, 32F227, has its own model in group-power-fans.js.
const all=models=>Object.entries(models).map(([tag,model])=>({cells:{[tag]:[0,0,0]},model,at:[12,12,0]}));

export default {
    runs:{
        2:'414:02F221-223 417:02F223 418:02F223 419:02F223',
        5:'188:05F54',
        10:'202:10F2',
        15:'158:02F221-222 382:10F2',
        18:'144:02F221-222',
        19:'257:02F221-222',
        20:'214:02F221-222',
        25:'94:25F5',
        28:'269:02F221-222',
        32:'100:02F221-222',
    },
    kinds:[
        {name:'Pipe lattice',placed:18401,hangs:true,copies:all({
            '05F54':'pipe-lattice-pale','02F223':'pipe-lattice-gray','25F5':'pipe-lattice-black'})},
        {name:'Girder tower',placed:1584,hangs:true,copies:all({'10F2':'girder-tower'})},
        {name:'Braced frame',placed:3262,hangs:true,copies:all({'02F221':'braced-frame-foot','02F222':'braced-frame'})},
    ],
};

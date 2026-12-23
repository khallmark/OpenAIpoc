// Hospital drip stands, from models/source/ward_ware.py. The third has its feet
// turned square to the room.
export default {
    name:'Drip stand',
    placed:80,
    copies:[
        {cells:{'03F227':[0,0,0]},model:'drip-stand',at:[13.6,15]},
        {cells:{'03F228':[0,0,0]},model:'drip-stand',at:[14,14.6],yaw:190},
        {cells:{'03F229':[0,0,0]},model:'drip-stand-square',at:[14,14.6],yaw:4},
    ],
};

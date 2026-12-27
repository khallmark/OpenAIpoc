// Square stone lanterns, from models/source/stone_lanterns.py. The bare shafts stand in a
// tile without a floor slab, on top of a lantern or another shaft.
const one=(tag,model)=>({cells:{[tag]:[0,0,0]},model});

export default {
    runs:{1:'178:01F16',3:'97:01F16',5:'148:05F12-13',6:'245:01F16 246:05F13',7:'259:01F16 260:05F13',10:'232:01F16 233:05F13',
        11:'121:01F16',12:'193:01F16 194:05F13',15:'172:01F16 173:05F13',22:'194:01F16 195:05F13',23:'205:01F16 206:05F13',
        26:'135:01F16 136:05F13',30:'60:01F16 61:05F13',32:'118:01F16',35:'160:35F35 161:35F37',36:'115:01F16'},
    kinds:[
        {name:'Stone lantern',placed:1563,copies:[one('01F16','stone-lantern'),one('05F12','stone-lantern'),one('35F35','stone-lantern-mossy')]},
        {name:'Stone lantern shaft',placed:421,hangs:true,copies:[one('05F13','stone-lantern-shaft'),one('35F37','stone-lantern-shaft-mossy')]},
    ],
};

// Chairs and stools, from models/source/chairs.py, stools.py and port_tub_cart.py.
const one=(tag,at,more)=>({cells:{[tag]:[0,0,0]},at,...more});

export default {
    runs:{
        3:'187:03F199',4:'212:04F56 214:04F58',6:'228:06F18-19',7:'261:07F56-57',
        8:'192:08F46-53 256:08F122-124 350:08F222 352:08F224 354:03F199',12:'191:08F222 296:12F121-122',
        15:'186:15F35 187:15F37-39 274:12F121-122 305:15F160-161',21:'215:21F144',23:'279:21F144',26:'192:21F144',
        30:'63:03F199 68:08F222 70:21F144 76:04F58',33:'186:08F222 187:33F193-195 196:33F202 202:33F208',
        35:'149:35F19-20',50:'332:03F199 334:21F144 351:50F234',
    },
    kinds:[{
        name:'Square pad stool',
        placed:93,
        model:'square-pad-stool',
        copies:[one('03F199',[13,14]),one('33F202',[13,14],{model:'square-pad-stool-dull'})],
    },{
        // Recycling plants hold two toppled ones, which lie on the rim of the seat and two
        // legs. The sprite of one is far larger. Both are drawn over the front of their tile.
        name:'Wooden round stool',
        placed:172,
        over:5,
        model:'wooden-round-stool',
        copies:[
            one('04F56',[14.5,15.5],{yaw:27}),one('21F144',[10.5,11.5],{yaw:27}),
            one('33F194',[18.5,14.5,3.68],{lean:[0,82.2],yaw:115}),
            one('33F195',[13,19,5.06],{lean:[0,77.2],yaw:-16,model:'wooden-round-stool-large'}),
        ],
    },{
        name:'Low padded stool',
        placed:34,
        model:'low-padded-stool',
        copies:[one('33F208',[13.5,13.5],{yaw:-8})],
    },{
        name:'Pedestal stool',
        placed:108,
        model:'pedestal-stool',
        copies:[one('04F58',[12,15]),one('08F224',[12.25,14.75],{model:'pedestal-stool-teal'})],
    },{
        name:'Sled stool',
        placed:151,
        model:'sled-stool',
        copies:[one('08F222',[12,14]),one('33F193',[14.75,14.25],{model:'sled-stool-broken'})],
    },{
        name:'Tall ladder-back chair',
        placed:8,
        model:'tall-ladder-chair',
        copies:[one('06F18',[14.75,16.25]),one('06F19',[16.25,15.75],{yaw:-90})],
    },{
        name:'Lattice armchair',
        placed:16,
        model:'lattice-armchair',
        copies:[one('15F160',[19,9]),one('15F161',[9,19],{yaw:-90})],
    },{
        name:'Blue bar armchair',
        placed:69,
        model:'blue-bar-armchair',
        copies:[one('12F121',[16.5,16.5]),one('12F122',[15.25,18.75],{yaw:-90})],
    },{
        name:'Wire bar chair',
        placed:15,
        model:'wire-bar-chair',
        copies:[
            one('15F35',[16.75,16.25]),one('15F37',[15.25,15.75],{yaw:180}),
            one('15F38',[15.75,15.25],{yaw:90}),one('15F39',[17,16],{yaw:-135}),
        ],
    },{
        name:'Cantilever Z-chair',
        placed:28,
        model:'cantilever-z-chair',
        copies:[
            one('08F122',[11.25,13.75],{yaw:180}),one('08F123',[12.25,12.75],{yaw:90}),one('08F124',[14,14]),
            one('35F19',[12,14],{yaw:-90,model:'cantilever-z-chair-small'}),one('35F20',[12.75,12.25],{model:'cantilever-z-chair-small'}),
        ],
    },{
        name:"Director's chair",
        placed:8,
        model:'directors-chair',
        copies:[one('50F234',[10.75,16.25])],
    },{
        name:'Arched footstool',
        placed:3,
        model:'arched-footstool',
        copies:[one('07F56',[16,17]),one('07F57',[15.75,15.25],{yaw:-90})],
    },{
        // An open tub left in crowds outside the spaceports. One section holds 91.
        name:'Port tub cart',
        placed:166,
        model:'port-tub-cart',
        copies:[
            one('08F46',[12,12],{yaw:45}),one('08F47',[8.75,10.25],{yaw:90}),one('08F48',[12,12],{yaw:315}),one('08F49',[8.75,10.25]),
            one('08F50',[11.75,12.25],{yaw:225}),one('08F51',[8.75,10.25],{yaw:270}),one('08F52',[12,12],{yaw:135}),one('08F53',[8.75,10.25],{yaw:180}),
        ],
    }],
};

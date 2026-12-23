// A burnt-out saloon with its front door hanging open. The maps scatter its tiles
// singly too. Those show their part of the car, except the tail, whose sprite is a
// boot cut off in front.
const layout={'28F25':[0,0,0],'28F24':[1,0,0],'28F23':[1,1,0],'28F22':[1,2,0],'28F19':[2,2,0],'28F21':[1,3,0],'28F20':[2,3,0]};
const {'28F25':tail,...parts}=layout;

export default {
    name:'Burnt-out car',
    placed:19,
    model:'burnt-out-car',
    // One corner reaches a hair into a tile the maps leave empty.
    trim:.001,
    copies:[
        {cells:layout},
        {cells:{'28F25':[0,0,0]},model:'burnt-out-car-boot'},
        ...Object.entries(parts).map(([tag,tile])=>({cells:{[tag]:[0,0,0]},tile,size:[3,4,1]})),
    ],
};

// Machines from the factories, from models/source/factory_machines.py. The terminal's
// screen faces +y at no turn. Two sprites show it askew, drawn a little smaller there
// so that its corners stay in the tile and out of the walls.
const poses={111:{yaw:0},112:{yaw:90},113:{yaw:-90},114:{yaw:-18,scale:.952,at:[11.9,11.9]},115:{yaw:110,scale:.952,at:[12.1,12.1]}};
const terminal=(set,model)=>Object.entries(poses).map(([n,pose])=>({cells:{[`${set}F${set==='21' ? n : n-20}`]:[0,0,0]},...pose,model}));
const one=(tag,at,yaw)=>[{cells:{[tag]:[0,0,0]},at,yaw}];

export default {
    runs:{
        21:'190:21F111-115',
        22:'143:21F111-112',
        23:'168:23F51 171:23F54 179:23F62 248:21F111 249:21F113-115',
        25:'133:25F91-95',
        26:'104:23F54 172:21F111-115',
        30:'113:23F51',
        32:'156:23F62',
    },
    kinds:[
        {name:'Factory terminal',placed:285,copies:[...terminal('21','factory-terminal'),...terminal('25','factory-terminal-drab')]},
        {name:'Factory gauge bench',placed:11,model:'factory-gauge-bench',copies:one('23F51',[5.8,12],-90)},
        {name:'Factory roller press',placed:18,model:'factory-roller-press',copies:one('23F54',[6.9,12],-90)},
        {name:'Factory control kiosk',placed:8,model:'factory-control-kiosk',copies:one('23F62',[12,12],0)},
    ],
};

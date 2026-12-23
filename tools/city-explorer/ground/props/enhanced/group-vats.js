// Grow vats and process tanks, and Round tanks and vats. The models come from
// frame_tanks.py, round_vats.py, tunnel_walls.py, grow_tray.py, power_dome.py,
// line_jet_engine.py and steel_pipe.py in models/source. The maps make longer
// tanks, pipes and engine lines by repeating single tiles, so most copies here
// are one tile of a whole model.

// The sprites of a plan with their places: one text for each floor, a line for
// each row, and a dot where there is no sprite.
const plan=(prefix,floors)=>floors.flatMap((floor,z)=>floor.trim().split('\n').flatMap((row,y)=>row.trim().split(/\s+/)
    .flatMap((n,x)=>n==='.' ? [] : [[prefix+n,[x,y,z]]])));
// A copy for each sprite of a plan.
const each=(model,size,prefix,...floors)=>plan(prefix,floors).map(([tag,tile])=>({model,size,tile,cells:{[tag]:[0,0,0]}}));
// One object for all the sprites of a plan, whose low corner is `tile`.
const joined=(model,size,tile,prefix,...floors)=>({model,size,tile,cells:Object.fromEntries(plan(prefix,floors))});

const steel=(...row)=>joined('frame-tank-steel',[3,5,2],[0,0,1],'19F',row.join(' '));
const tanks={
    name:'Frame tank',
    placed:3526,
    copies:[
        ...each('frame-tank-trough',[3,4,1],'',`
            05F254 05F255 05F121
            05F253 05F123 05F120
            .      .      .
            05F252 05F122 05F119`),
        ...each('frame-tank-trough',[3,4,1],'',`
            .      .      20F105
            .      19F114 23F187
            .      .      .
            .      23F191 .`),
        ...each('frame-tank-copper',[3,5,2],'22F',`
            .   .   150
            .   .   149
            .   .   148
            .   .   147
            153 151 146`,`
            145 140 135
            144 139 134
            143 138 133
            142 137 132
            141 136 131`),
        {model:'frame-tank-copper',size:[3,5,2],tile:[0,2,1],cells:{'25F148':[0,0,0]}},
        // The sprites for the middle of the left side also stand at the back,
        // beside the back of the middle column. The model has a real back there.
        steel(169,105),steel(168,105),
        ...each('frame-tank-steel',[3,5,2],'19F',`
            .   .   112
            .   .   171
            .   .   110
            .   .   .
            111 113 109`,`
            .   105 102
            169 48  46
            168 47  45
            107 104 101
            106 103 100`),
        ...each('frame-tank-gas',[3,4,2],'20F',`
            .   .   .
            .   .   .
            .   .   .
            112 98  106`,`
            111 108 102
            110 104 101
            .   .   .
            109 103 100`),
        ...each('frame-tank-silver',[3,5,2],'33F',`
            .   .   .
            .   .   27
            .   .   28
            .   .   .
            33  31  26`,`
            25  20  15
            23  19  14
            .   18  13
            22  17  12
            21  16  11`),
    ],
};

// No map places the front corner of a vat as a prop, so its first column, which
// lacks the back corner too, stands apart from the rest.
const vats={
    name:'Round vat',
    placed:108,
    // The middle of the water and one corner of the grating are not in the plans below.
    trim:.19,
    copies:[
        joined('round-vat-water',[5,5,1],[1,0,0],'18F',`
            190 185 180 175
            189 .   179 174
            .   .   .   173
            187 .   177 172
            186 181 176 171`),
        joined('round-vat-water',[5,5,1],[0,1,0],'18F','194\n193\n192\n191'),
        // The middle of the water repeats one sprite.
        {model:'round-vat-water',size:[5,5,1],tile:[2,2,0],cells:{'18F188':[0,0,0]}},
        joined('round-vat-grate',[5,5,1],[1,0,0],'19F',`
            133 128 123 118
            132 126 122 117
            131 127 121 116
            130 125 120 115
            129 124 119 .`),
        joined('round-vat-grate',[5,5,1],[0,1,0],'19F','137\n136\n135'),
        // A wall often covers this corner of the vat.
        {model:'round-vat-grate',size:[5,5,1],tile:[0,4,0],cells:{'19F134':[0,0,0]}},
    ],
};

// Each tunnel model holds five shapes in an S. Quarter turns give the other
// directions. A turn takes tile (x,y) of the S to (2-y,x).
const S=[[0,0],[1,0],[1,1],[1,2]];
const tunnel=(model,set,...levels)=>levels.flatMap(({z,rows})=>rows.flatMap((row,i)=>row.flatMap((n,k)=>{
    let [x,y]=S[k];
    for (let j=0;j<i;j++) [x,y]=[2-y,x];
    return n ? [{model,size:[3,3,levels.length],tile:[x,y,z],yaw:90*i,cells:{[`${set}F${n}`]:[0,0,0]}}] : [];
})));
// Straight, tight corner, straight on a foot and wide corner, by quarter turns.
const tall=[
    {z:0,rows:[[139,155,149,158],[146,151,143,162],[140,153,148,164],[145,157,142,160]]},
    {z:1,rows:[[138,154,0,159],[147,150,0,163],[141,152,0,165],[144,156,0,161]]},
];
const half={z:0,rows:[[58,78,0,83],[71,74,0,87],[63,76,0,89],[66,80,0,85]]};
const tunnels={
    name:'Tunnel wall',
    placed:4016,
    copies:[
        ...tunnel('water-tunnel',20,...tall),
        ...tunnel('sewage-tunnel',19,...tall),
        ...tunnel('recycling-channel',33,half),
        ...each('tunnel-propeller',[3,1,2],'20F','171 170 169','168 167 166'),
        ...each('tunnel-propeller-across',[1,3,2],'20F','.\n174\n.','175\n173\n172'),
    ],
};

// Trays run from two tiles long to nine. The lamps also stand on walls alone.
const trays={
    name:'Grow tray',
    placed:618,
    copies:[
        ...each('grow-tray',[2,3,2],'18F','84 81\n83 80\n82 79','78 77'),
        ...each('grow-tray-across',[3,2,2],'18F','88 90 92\n87 89 91','86\n85'),
    ],
};

// The arches and the shell of a dome are separate objects, because some maps show
// only one of them. Their middle is off the middle of the tiles. The maps mirror
// the domes that face sideways instead of turning them, so those set their place.
const domes={
    name:'Power dome',
    placed:85,
    copies:[
        joined('power-dome',[3,2,2],[0,1,0],'32F','160 158 156','154 152 150'),
        joined('power-dome',[3,2,2],[0,0,0],'32F','161 159 157','155 153 151'),
        {...joined('power-dome',[2,3,2],[0,0,0],'32F','173\n172\n171','167\n166\n165'),yaw:-90,at:[24,40]},
        {...joined('power-dome',[2,3,2],[1,0,0],'32F','170\n169\n168','164\n163\n162'),yaw:-90,at:[0,40]},
        // One map leaves out the top of the arches.
        {...joined('power-dome',[2,3,2],[1,0,0],'32F','170\n169\n168'),yaw:-90,at:[0,40]},
        joined('power-dome-shallow',[3,1,2],[0,0,0],'32F','185 183 181','179 177 175'),
        {...joined('power-dome-shallow',[1,3,2],[0,0,0],'32F','149\n148\n147','143\n142\n141'),yaw:-90,at:[12,31]},
    ],
};

// The assembly lines hold loose and repeated sections as well as whole engines.
const engines={
    name:'Jet engine',
    placed:4213,
    copies:each('line-jet-engine',[6,2,2],'26F',`
        166 164 162 160 158 156
        165 163 161 159 157 155`,`
        178 176 174 172 170 168
        177 175 173 171 169 167`),
};

const pipes={name:'Steel pipe',placed:75,model:'steel-stack-pipe',copies:[{cells:{'26F118':[0,0,0]}}]};

export default {
    runs:{
        5:'245:05F119-123 363:05F252-255',
        18:'126:18F77-92 180:18F171-177 187:18F179-181 190:18F185-194',
        19:'132:19F45-48 171:05F255 172:05F253-254 174:19F100-107 182:19F109-165 241:19F168-169 243:19F171',
        20:'139:20F98 140:19F114 141:20F100-106 148:05F120 149:20F108-112 154:05F253-254 156:20F138-175 212:05F255',
        22:'241:22F131-151 262:19F114 263:22F153 264:05F253-254 338:05F255',
        23:'296:05F119 297:23F187 298:23F187 299:23F187 300:20F105 301:23F191 302:19F114 303:05F252-254 342:05F255',
        25:'104:05F255 168:22F131-142 180:25F148 181:22F144-146 184:22F148 185:22F150-151 187:19F114 188:22F153 189:05F253-254',
        26:'194:26F118 206:22F131-151 227:19F114 228:22F153 229:05F253-254 231:26F155-178 265:05F255',
        27:'155:05F119 156:23F187 157:20F105 158:23F191 159:19F114 160:05F252-254 190:05F255',
        32:'195:32F141-143 198:32F147-173 225:32F175 226:32F177 227:32F179 228:32F181 229:32F183 230:32F185',
        33:'80:33F11-23 93:33F23 94:33F25-28 98:33F27 99:20F105 100:33F31 101:19F114 102:33F33 103:05F253-254 118:33F58 121:33F63 122:33F66 123:33F71 124:33F74 125:33F76 126:33F78 127:33F80 128:33F83 129:33F85 130:33F87 131:33F89 176:05F255',
    },
    kinds:[tanks,vats,tunnels,trays,domes,engines,pipes],
};

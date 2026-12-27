// Pebble walls and ribbed slopes, from models/source/flesh_vaults.py.
const colors={39:'red',40:'gold',41:'dark',42:'dark',43:'pink',44:'olive',45:'olive',46:'olive',47:'olive'};
const stone={red:'red',gold:'amber',dark:'rust',pink:'violet',olive:'olive'};
const most=[39,40,41,43,44,45];
const one=(tag,model,yaw=0,at=[12,12,0])=>({cells:{[tag]:[0,0,0]},model,yaw,at});
const kind=(name,placed,copies)=>({name,placed,hangs:true,dull:true,copies});

// The same stairs go up along either axis. F194 and F195 share a mesh.
// The x and y landings have different cuts, even when their shape mirrors.
const sets=[...most,46,47];
const stairs=(n,part,along,which=sets)=>which.map(s=>({
    ...one(`${s}F${n}`,`alien-vault-${part}${part==='ramp' ? '' : '-'+along}-${colors[s]}`),mirrored:along==='x',
}));
// 43F195–197 already belong to group-alien-flesh. Set 47 uses 46F194–196.
const through46=sets.filter(s=>s!==47);
const withoutPink=sets.filter(s=>s!==43);
const through46WithoutPink=through46.filter(s=>s!==43);

export default {
    runs:{
        39:'59:39L13 64:39R13 124:39F113-115 177:39F192-203',
        40:'66:40L13 76:40R13 127:40F113-115 145:40F192-200 155:40F202-203',
        41:'76:41L13 79:41R13 124:41F113-115 144:41F192-200 154:41F202-203',
        42:'89:41L13 102:41R13 170:41F113-115 212:41F192-200 221:42F201 222:41F202-203',
        43:'51:43L13 63:43R13 148:43F113-115 175:43F192-194 181:43F198-203',
        44:'80:44L13 91:44R13 164:44F113-115 200:44F192-200 210:44F202-203',
        45:'57:45L13 66:45R13 126:45F113-115 137:45F192-200 147:45F202-203',
        46:'78:45L13 91:45R13 153:45F113-115 191:46F192-200 201:46F202 202:45F203',
        47:'159:45F113-114 179:47F192-193 181:46F194-196 184:47F197-203',
    },
    kinds:[
        // The two walls differ in depth. Each model runs along x, centered on its core.
        {...kind('Alien pebble wall',916,most.flatMap(s=>[
            one(`${s}L13`,`alien-pebble-l-${colors[s]}`,90,[3.5,12,0]),
            one(`${s}R13`,`alien-pebble-r-${colors[s]}`,0,[12,1.7,0]),
        ])),fence:true},
        // Continue the four turns from group-alien-blocks and group-alien-block-40.
        kind('Alien pebble corner',712,most.flatMap(s=>[
            one(`${s}F113`,`alien-rock-rounded-${colors[s]}`,180),
            one(`${s}F114`,`alien-rock-rounded-${colors[s]}`,90),
        ])),
        kind('Alien pebble hollow',50,most.map(s=>one(`${s}F115`,`alien-hollow-corner-${stone[colors[s]]}`,180))),
        kind('Alien ribbed stair',290,[
            ...stairs(194,'ramp','x',through46),...stairs(195,'ramp','y',through46WithoutPink),
        ]),
        kind('Alien stair landing',290,[
            ...stairs(193,'landing','x'),...stairs(196,'landing','y',through46WithoutPink),
        ]),
        kind('Alien stair end',75,[
            ...stairs(192,'end','x'),...stairs(197,'end','y',withoutPink),
        ]),
        kind('Alien stair rise',287,[
            ...stairs(198,'rise','y'),...stairs(199,'shoulder','y'),
            ...stairs(202,'shoulder','x'),...stairs(203,'rise','x',sets.filter(s=>s!==46)),
        ]),
        kind('Alien stair foot',182,[
            ...stairs(200,'foot','y'),...stairs(201,'foot','x',[39,42,43,47]),
        ]),
    ],
};

// X-COM base equipment. Its models, from models/source/base_*.py, are drawn from
// the storey's own zero, so every copy stands there and not on the floor slab.
const copy=(cells,yaw=0,more)=>{
    const tiles=Object.fromEntries(Object.entries(cells).map(([n,at])=>['37F'+n,at])), [w,d]=[0,1].map(k=>1+Math.max(...Object.values(cells).map(c=>c[k])));
    return {cells:tiles,at:[12*w,12*d,0],yaw,...more};
};
// Single tiles, as {number: yaw}.
const singles=(turns,more)=>Object.entries(turns).map(([n,yaw])=>copy({[n]:[0,0,0]},yaw,more));
const tags=(...numbers)=>numbers.map(n=>'37F'+n);

// The tiles from (x,y) on, numbered row by row.
const block=(first,x,y,z,w,d)=>Object.fromEntries(Array.from({length:w*d},(_,i)=>[first+i,[x+i%w,y+Math.floor(i/w),z]]));
const machine={...block(168,1,0,0,2,2),...block(172,0,2,0,4,2),...block(180,1,4,0,2,2),...block(184,0,2,1,4,2)};
// Some tanks have only their upper storey.
const tank=([d,c,b,a])=>[copy({159:[0,0,1],157:[1,0,1],[c]:[0,1,1],[d]:[1,1,1],163:[0,0,0],161:[1,0,0],[a]:[0,1,0],[b]:[1,1,0]},
    0,{optional:tags(163,161,a,b)})];

export default {
    breaks:'frame',
    runs:{37:'276:37F1-2 278:37F4-5 280:37F7-10 292:37F19-20 294:37F23-30 318:37F47-48 321:37F53-60 333:37F65-68 337:37F73-74 354:37F100-113 368:37F115-116 370:37F118 371:37F120-127 379:37F132-144 392:37F146-147 394:37F150 399:37F156-191 437:37F194-202 459:37F229 460:37F232 461:37F234'},
    kinds:[
        // The maps also use the machine's front nozzle and one arm alone.
        {name:'Base great machine',placed:1,model:'base-great-machine',copies:[copy(machine)]},
        {name:'Base nozzle',placed:2,model:'base-machine-nozzle',copies:[copy({182:[0,0,0],183:[1,0,0]})]},
        {name:'Base jointed arm',placed:1,model:'base-machine-arm',copies:singles({191:0})},

        {name:'Base wall gun',placed:4,model:'base-wall-gun',copies:[copy({2:[0,0,0],1:[0,0,1]}),copy({7:[0,0,0],8:[0,0,1]},-90)]},
        {name:'Base rocket',placed:4,model:'base-rocket',copies:[copy({4:[0,0,0],5:[0,0,1]}),copy({48:[0,0,0],47:[0,0,1]},90)]},
        {name:'Base twin lamp',placed:96,model:'base-twin-lamp',copies:singles({9:0,10:-90})},
        // The frame around a wall fan. Under one floor the maps stand its right leg alone.
        {name:'Base strut gantry',placed:13,model:'base-strut-gantry',copies:[
            copy({30:[0,0,0],29:[3,0,0],28:[0,0,1],27:[3,0,1],26:[0,0,2],25:[1,0,2],24:[2,0,2],23:[3,0,2]}),
            copy({29:[0,0,0],27:[0,0,1]},0,{tile:[3,0,0],size:[4,1,3],at:[-24,12,0]})]},
        {name:'Base wall buttress',placed:214,model:'base-wall-buttress',copies:singles({19:0,20:-90})},
        {name:'Base turret stand',placed:8,model:'base-turret-stand',copies:singles({229:0})},
        // Larger than the turret that the units use, as its sprites are.
        {name:'Base turret',placed:8,model:'xcom-base-turret-fitted',scale:1.35,copies:singles({232:90,234:180})},
        {name:'Base firing target',placed:2,model:'base-firing-target',copies:singles({150:0})},
        {name:'Base launch fin',placed:7,model:'base-launch-fin',copies:[copy({127:[0,0,0],126:[0,1,0],125:[0,0,1],124:[0,1,1]},0,{optional:tags(126,125,124)})]},

        {name:'Base duct straight',placed:138,model:'base-duct-straight',copies:singles({74:0,73:90})},
        {name:'Base duct junction',placed:24,model:'base-duct-junction',copies:singles({53:0,56:180,54:90,55:-90})},
        {name:'Base duct bend',placed:48,model:'base-duct-bend',copies:singles({65:0,66:90,67:-90,68:180})},
        {name:'Base pillar quarter',placed:144,model:'base-pillar-quarter',copies:singles({57:0,58:90,59:-90,60:180})},

        {name:'Base coolant tank',placed:14,model:'base-coolant-tank',copies:tank([156,158,160,162])},
        {name:'Base coolant tank, brown',placed:7,model:'base-coolant-tank-brown',copies:tank([164,165,166,167])},
        {name:'Base floor pipe',placed:64,copies:Object.entries({196:'corner',197:'turn',198:'junction'}).flatMap(([n,shape])=>singles({[n]:0},{model:'base-floor-pipe-'+shape}))},
        {name:'Base floor fan',placed:6,model:'base-floor-fan',copies:[copy({202:[1,1,0],199:[0,0,0],200:[1,0,0],201:[0,1,0]},0,{optional:tags(199,200,201)})]},
        {name:'Base coolant pump',placed:6,model:'base-coolant-pump',copies:[copy({195:[1,0,0],194:[0,0,0]},0,{optional:tags(194)})]},

        {name:'Base hull block',placed:146,model:'base-hull-block',copies:[...singles({102:0,115:-90}),...singles({103:0},{model:'base-hull-louver'})]},
        {name:'Base crest block',placed:24,copies:[...singles({110:0,111:-90},{model:'base-crest-block-right'}),...singles({101:0,113:-90},{model:'base-crest-block-left'})]},
        {name:'Base pipe rack',placed:27,model:'base-pipe-rack',copies:singles({100:0,112:-90})},
        {name:'Base drum quarter',placed:256,model:'base-drum-quarter',copies:singles({104:0,123:90,116:-90,122:180})},
        {name:'Base lifting tripod',placed:6,copies:[...singles({105:0},{model:'base-hoist-end-left'}),...singles({107:0},{model:'base-hoist-end-right'})]},
        {name:'Base lifting rail',placed:28,model:'base-hoist-rail',copies:singles({106:0,118:-90})},
        {name:'Base arched cover',placed:22,model:'base-arched-cover',copies:singles({108:0,120:-90})},
        {name:'Base wall elbow',placed:20,model:'base-wall-elbow',copies:singles({109:0,121:-90})},

        {name:'Base roof vent',placed:163,model:'base-roof-vent',copies:[...singles({140:0,141:90}),...singles({146:0,147:90},{model:'base-roof-hatch'})]},
        {name:'Base tube frame',placed:9,model:'base-tube-frame',copies:singles({142:0,143:-90})},
        {name:'Base tube frame end',placed:3,model:'base-tube-frame-end',copies:singles({144:0})},
        {name:'Base instrument pylon',placed:4,model:'base-instrument-pylon',copies:[
            copy({139:[0,0,0],138:[0,1,0],137:[0,0,1],136:[0,1,1]}),
            copy({132:[1,0,1],135:[0,0,0],134:[1,0,0],133:[0,0,1]},-90,{optional:tags(135,134,133)})]},
    ],
};

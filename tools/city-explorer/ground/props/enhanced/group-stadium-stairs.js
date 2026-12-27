// The stairs of the Astrodome's stands, and the open metal flights that share their
// tileset, from models/source/stadium_stairs.py and open_flights.py. Every model climbs
// toward y=0 and lies on the storey's zero, so its steps are where the map puts them.
const turned=(yaw,tags)=>Object.entries(tags).map(([tag,model])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));
const flight=(yaw,lower,upper,head)=>[{...turned(yaw,{[lower]:'stadium-stairs-lower'})[0],rises:1},
    ...turned(yaw,{[upper]:'stadium-stairs-upper',[head]:'stadium-stairs-head'})];

export default {
    runs:{
        10:'277:10F85-96 335:10F154 340:10F159',
        18:'155:18F138',
        19:'247:19F179',
        20:'197:18F138',
        21:'161:18F138',
        22:'200:22F85',
        23:'211:10F154',
        25:'207:25F178',
        26:'267:10F154',
        27:'349:22F85',
        28:'402:19F179',
        32:'167:10F154',
        33:'161:10F154',
        50:'288:10F154',
    },
    kinds:[
        // A flight climbs a storey over two tiles. The third part lies on the storey above
        // and holds the last step and the end of the handrail. The handrail of the lower part
        // rises into that storey, which is open there.
        {name:'Stadium stairs',placed:1623,copies:[
            ...flight(0,'10F85','10F86','10F87'),
            ...flight(270,'10F90','10F89','10F88'),
            ...flight(180,'10F93','10F92','10F91'),
            ...flight(90,'10F94','10F95','10F96'),
        ]},
        // The lower half of a flight. The upper half has sprites of its own.
        {name:'Open metal flight',placed:365,copies:turned(0,{'10F154':'open-flight-blue','18F138':'open-flight-blue',
            '22F85':'open-flight-gray','19F179':'open-flight-khaki','25F178':'open-flight-green'})},
        {name:'Metal sill',placed:2,copies:turned(0,{'10F159':'flight-sill'})},
    ],
};

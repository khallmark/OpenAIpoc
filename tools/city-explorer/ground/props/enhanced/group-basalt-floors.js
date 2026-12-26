// Basalt floors under the Dimension Gates, from models/source/basalt_floors.py. The model
// takes the whole tile's place and starts at the storey's zero, as the old slab did. The
// plain floors 48G60 to 48G79 keep their slabs.
const floors=tags=>Object.entries(tags).map(([tag,model])=>({model,cells:{[tag]:[0,0,0]},at:[12,12,0]}));

export default {
    runs:{48:'38:48G98 44:48G105-106 46:48G107-116'},
    kinds:[
        {name:'Basalt pillar',placed:30,fence:true,copies:floors({'48G98':'basalt-floor-pillar'})},
        // By the corners of the tile that are rock. The rest is the black of the pit.
        {name:'Basalt rim',placed:226,fence:true,copies:floors({
            '48G105':'basalt-rim-back','48G106':'basalt-rim-front','48G107':'basalt-rim-right','48G108':'basalt-rim-left',
            '48G109':'basalt-rim-back-left','48G110':'basalt-rim-front-right','48G111':'basalt-rim-back-right','48G112':'basalt-rim-front-left',
            '48G113':'basalt-rim-not-front','48G114':'basalt-rim-not-back','48G115':'basalt-rim-not-right','48G116':'basalt-rim-not-left',
        })},
    ],
};

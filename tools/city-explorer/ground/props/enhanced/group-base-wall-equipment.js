// What hangs on X-COM base walls, from models/source/base_wall_fittings.py. The
// models are drawn in the tile's own units, so each stands in the middle of it.
const on=models=>Object.entries(models).map(([tag,model])=>({model,cells:{[tag]:[0,0,0]},at:[12,12,0]}));

export default {
    runs:{37:'175:37L86-89 199:37R1-3 205:37R7 207:37R9-13'},
    kinds:[
        {name:'Base wall fitting',placed:750,wall:true,hangs:true,copies:on({
            '37R1':'base-wall-drops','37R2':'base-wall-louvre','37R3':'base-wall-funnel','37R7':'base-wall-steps',
            '37R9':'base-wall-lamps-left','37R12':'base-wall-lamps-right','37R10':'base-wall-sconce',
            '37R11':'base-wall-shield','37R13':'base-wall-arch'
        })},
        // Open cages. The painted ones are stacks of planks, so the models take their place.
        {name:'Base cage',placed:238,wall:true,replaces:true,hangs:true,copies:on({
            '37L88':'base-cage','37L87':'base-cage-bent','37L89':'base-cage-torn','37L86':'base-cage-burnt'
        })},
    ],
};

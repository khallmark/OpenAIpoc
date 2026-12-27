// Columns that carry the storeys, from models/source/structural_columns.py. Foot and shaft
// fill their storey from its zero, through the floor slab, so a stack leaves no gap.
// What stands on another storey `hangs`, or each joint would get the shade of a floor.
const one=(tag,model)=>({cells:{[tag]:[0,0,0]},model,at:[12,12,0]});

export default {
    runs:{
        7:'238:07F31-32 288:07F89 289:07F91-92 321:07F125-126',
        10:'354:10F176',
        11:'129:11F48-49 139:11F59-60',
    },
    kinds:[
        {name:'Brass column foot',placed:115,copies:[one('07F31','brass-column-foot')]},
        {name:'Brass column',placed:239,hangs:true,copies:[one('07F32','brass-column')]},
        {name:'Marble column foot',placed:54,copies:[one('07F89','green-marble-column'),one('07F91','black-marble-column-foot')]},
        {name:'Marble column',placed:4,hangs:true,copies:[one('07F92','black-marble-column')]},
        {name:'Tiled pillar foot',placed:4,copies:[one('07F125','tiled-pillar')]},
        {name:'Tiled column',placed:6,hangs:true,copies:[one('07F126','tiled-pillar'),one('10F176','tiled-pillar-ivory')]},
        {name:'Steel cluster foot',placed:92,copies:[one('11F48','steel-cluster-foot')]},
        {name:'Steel cluster',placed:92,hangs:true,copies:[one('11F49','steel-cluster')]},
        {name:'Sandstone pier foot',placed:72,copies:[one('11F59','sandstone-pier-foot')]},
        {name:'Sandstone pier',placed:81,hangs:true,copies:[one('11F60','park-sandstone-pier')]},
    ],
};

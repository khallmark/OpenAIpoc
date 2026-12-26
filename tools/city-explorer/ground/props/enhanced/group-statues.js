// Statues and figures, from the scripts in models/source named beside them.
const one=(tag,model)=>({cells:{[tag]:[0,0,0]},...(model && {model})});

export default {
    breaks:'block',
    runs:{
        1:'249:01F94-96',6:'215:06F5 236:06F26 251:06F41',8:'305:08F172-179',11:'205:11F158-165',15:'371:01F96',
        28:'397:28F201 398:28F203',35:'196:35F87-88 243:35F148-149',36:'112:36F18 113:01F94-95 116:06F41 167:36F109-111',
        50:'325:50F194 339:50F208',
    },
    kinds:[
        // park_statue.py, two floors tall
        {name:'Park statue',placed:6,model:'park-statue',copies:[{cells:{'35F148':[0,0,0],'35F149':[0,0,1]}}]},
        // statue_pillars.py. The spire stands in a tile without a floor slab, on the globe pillar below.
        {name:'Globe pillar',placed:240,model:'globe-pillar',copies:[one('01F94')]},
        {name:'Spire pillar',placed:51,model:'spire-pillar',copies:[one('01F95')],hangs:true},
        {name:'Baluster vase',placed:146,model:'baluster-vase',copies:[{...one('01F96'),at:[17,16.5]},one('06F26'),one('36F18')]},
        // lidded_flasks.py
        {name:'Lidded flask',placed:131,copies:Object.entries({
            '11F158':'wide-olive','11F161':'wide-rose','11F159':'tall-grey','11F160':'tall-blue','11F162':'tall-copper',
            '11F163':'small-gold','11F164':'small-teal','11F165':'small-grey',
        }).map(([tag,look])=>one(tag,`lidded-flask-${look}`))},
        // gallery_sculptures.py
        {name:'Gallery sculpture',placed:38,copies:[one('35F87','gallery-crook'),one('35F88','gallery-lovers')]},
        // hall_ornaments.py
        {name:'Amber stand',placed:37,model:'amber-stand',copies:[one('06F41')]},
        {name:'Golf bag',placed:2,model:'golf-bag',copies:[one('06F5')]},
        // sirius_temple.py
        {name:'Temple brazier',placed:100,copies:[one('36F109','temple-brazier-bowl'),one('36F110','temple-brazier-pyramid')]},
        {name:'Thorn spire',placed:42,model:'thorn-spire',copies:[one('36F111')]},
        // port_numbers.py, the Space Port's gates 1 to 8
        {name:'Port number',placed:68,copies:[1,2,3,4,5,6,7,8].map(n=>one(`08F${171+n}`,`port-number-${n}`))},
        // winged_statues.py
        {name:'Winged statue',placed:11,copies:[one('28F201','winged-statue-landing'),one('28F203','winged-statue-seated')]},
        // film_monsters.py. The lizard is taller than a storey, and nothing stands above
        // any of the nine. Its back foot reaches past the tile. The dragon hangs in the air.
        {name:'Film lizard',placed:9,model:'film-lizard',scale:1.1,over:1,copies:[{...one('50F194'),at:[12.9,12],rises:1}]},
        {name:'Film dragon',placed:3,model:'film-dragon',copies:[one('50F208')],hangs:true},
    ],
};

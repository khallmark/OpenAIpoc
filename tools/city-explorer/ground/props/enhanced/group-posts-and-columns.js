// From models/source/posts_and_columns.py. The cast pieces continue the rows
// in group-cast-housings.js, with the same rounded edges and square inlays.
const on=(model,tags,yaw=0,at=[12,12,0])=>tags.split(' ').map(tag=>({model,cells:{[tag]:[0,0,0]},at,yaw}));
const kind=(name,placed,...copies)=>({name,placed,hangs:true,copies:copies.flat()});
const post=(name,placed,over,...copies)=>({...kind(name,placed,...copies),fence:true,dull:true,over});
const corner=(model,tags,centre=1)=>on(model,tags,0,[centre,centre,0]);

export default {
    runs:{
        19:'169:19F92-93',
        22:'68:22L35-36 284:22F174-175 293:22F183-184',
        23:'337:22F174-175 340:23F237 341:22F184',
        25:'157:22F174-175 197:25F168 200:25F171 202:25F173',
        26:'281:25F168 284:25F171 286:25F173 307:22F174-175 309:22F183-184',
        // Four distinct entries in the sector files use the same concrete sprite.
        27:'166:27F31-32 170:27F35-36 173:27F38-45 188:27F53 201:27F78 240:22F174-175 337:27F219 338:27F219 339:27F219 340:27F219',
        35:'241:35F146-147',
        37:'179:37L90-101 191:37L103',
        50:'173:50F1-2 200:50F34-35',
        51:'82:51L32-34',
        52:'63:52L32-33',
        53:'71:52L32',
        54:'93:52L32',
        55:'61:52L32-33 63:55L34',
        56:'72:52L33 73:55L34',
        57:'83:52L32',
        58:'113:52L32',
    },
    kinds:[
        kind('Site concrete',1905,on('site-concrete','27F219')),
        kind('Suspended trunk pipe',929,on('trunk-pipe-free','22F174',0,[12,12,2]),on('trunk-pipe-free','22F175',90,[12,12,2])),
        kind('Cast housing infill',648,on('cast-housing-block','25F168 25F171 25F173 27F36 27F40 27F41 27F43')),
        kind('Site housing corner',104,on('cast-housing-corner','27F31'),on('site-housing-front','27F35'),on('site-housing-back','27F39')),
        kind('Site housing edge',137,on('cast-housing-edge','27F32'),on('site-housing-side','27F38')),
        kind('Site housing post',88,on('cast-housing-post','27F42'),on('cast-housing-post','27F44',-90)),
        kind('Site prop',406,on('site-prop','27F45'),on('site-prop-foot','27F53')),
        post('UFO stem',324,3,corner('ufo-stem','51L32 52L32',1.6)),
        kind('Tube station spindle',226,on('station-spindle-foot','35F146'),on('station-spindle','35F147')),
        kind('Studio copper column',189,on('studio-copper-foot','50F34'),on('studio-copper','50F35')),
        kind('Pipe support',241,on('pipe-support','19F92'),on('pipe-support-foot','19F93'),
            corner('pipe-support','22F184',4),corner('pipe-support-foot','22F183 23F237',4)),
        post('Base black post',95,0,corner('base-black-post','37L90 37L91')),
        kind('Studio rose column',82,on('studio-rose-foot','50F1'),on('studio-rose','50F2')),
        post('Dark steel jamb',936,0,corner('base-jamb','22L35 22L36 37L93 37L94',1.6)),
        post('UFO coil',84,7,corner('ufo-coil','51L34 55L34',1.4),corner('ufo-coil-bud','51L33 52L33',1.4)),
        post('Base copper post',37,1,corner('base-copper-post','37L95'),corner('base-copper-foot','37L92'),corner('base-copper-stub','37L96')),
        post('Base steel post',22,1,corner('base-steel-post','37L99'),corner('base-steel-foot','37L98'),corner('base-steel-shoe','37L97')),
        kind('Aggregate slab',17,on('aggregate-slab','27F78')),
        post('Base brass post',4,1,corner('base-brass-post','37L101'),corner('base-brass-foot','37L100')),
        post('Base blue post',1,0,corner('base-blue-post','37L103')),
    ],
};

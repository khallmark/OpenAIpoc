// The cast metal housings of the flyer and construction halls and the arrow ramp, from
// models/source/cast_housings.py and arrow_ramp.py. The maps put housings of any size
// together from these tiles, with plain cubes in the middle, so every tile is an object
// of its own. An edge is rounded along +x at 0, a corner between +x and +y.
const RIGHT=0, FRONT=90, BACK=-90;
const on=(tags,yaw)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));
const kind=(name,placed,model,...copies)=>({name,placed,model,copies:copies.flat()});

export default {
    runs:{
        25:'191:25F161-165 196:25F167 198:25F169-170 201:25F172 203:25F174 246:25F221-224',
        26:'274:25F161-165 280:25F167 282:25F169-170 285:25F172 287:25F174',
        27:'168:27F33-34 172:27F37',
    },
    kinds:[
        kind('Cast housing corner',82,'cast-housing-corner',on('25F161',RIGHT),on('25F163 27F33',BACK)),
        // The left end of a row has a sharp left side, like the cubes that go on behind it.
        kind('Cast housing edge',231,'cast-housing-edge',on('25F162',RIGHT),on('25F164 25F165 27F34',FRONT),on('25F167 25F169 27F37',BACK)),
        kind('Cast housing post',46,'cast-housing-post',on('25F172',RIGHT),on('25F174',BACK)),
        kind('Cast housing block',84,'cast-housing-block',on('25F170',RIGHT)),
        // Four slabs of one ramp. Each draws its own part of the model.
        {name:'Arrow ramp',placed:36,copies:Object.entries({'25F222':[0,0,0],'25F224':[1,0,0],'25F221':[0,1,0],'25F223':[1,1,0]}).map(([tag,tile])=>
            ({model:'arrow-ramp-upper',size:[2,2,1],tile,yaw:0,at:[24-24*tile[0],24-24*tile[1],0],cells:{[tag]:[0,0,0]}}))},
    ],
};

// Wreckage, girders and ruins. The models come from ruined_girders.py,
// ruined_masonry.py, ruined_pier.py, ruined_bathtub.py and burnt_scrap.py in
// models/source. A third number of 0 in `at` starts a piece at the bottom of its
// storey, so that a run of girders or piers has no gaps between floors.
import {wallWreckage, wreckage} from '../../remains.js';

const one=(tag,model,place)=>({cells:{[tag]:[0,0,0]},model,...place});
const all=models=>Object.entries(models).flatMap(([model,tags])=>tags.split(' ').map(tag=>one(tag,model)));

const along={at:[12,7,0]}, across={at:[7,12,0],yaw:90};
const girder={
    name:'Ruined girder',
    placed:763,
    hangs:true,
    copies:[one('28F1','ruined-girder',across),one('28F2','ruined-girder',along),
        one('51F110','mossy-girder',along),one('55F110','mossy-girder',along),one('52F109','mossy-girder',across)],
};

const middle=[11.2,11.2,0];
const post={
    name:'Ruined girder post',
    placed:167,
    hangs:true,
    copies:[one('28F3','ruined-girder-post',{at:middle}),one('28F4','ruined-girder-post',{at:middle,yaw:90}),
        one('52F111','mossy-girder-post',{at:middle})],
};

// The sprites cut each pier at a corner of its tile.
const near={at:[19.7,19.7,0]}, far={at:[4.3,4.3,0],yaw:180};
const pier={
    name:'Ruined pier',
    placed:22,
    hangs:true,
    copies:[one('28F15','ruined-pier',near),one('28F16','ruined-pier',far),
        one('28F17','ruined-pier-bracket',near),one('28F18','ruined-pier-bracket',far)],
};

const masonry={
    name:'Ruined masonry',
    placed:423,
    copies:all({
        'slum-ruin-slab':'28F7','slum-ruin-stump':'28F8','slum-ruin-fan':'28F9','slum-ruin-corner':'28F10',
        'slum-ruin-shard':'28F11','slum-ruin-pile':'28F12','slum-ruin-heap':'28F14',
        'crash-ruin-fan':'51F115','crash-ruin-corner':'51F116 52F116','crash-ruin-pile':'51F118 55F116',
        'crash-ruin-shard':'52F117','crash-ruin-slab':'55F113',
    }),
};

const scrap={
    name:'Burnt scrap',
    placed:278,
    copies:all({
        'slum-scrap-mast':'28F223','slum-scrap-knot':'28F224','slum-scrap-dome':'28F225','slum-scrap-crag':'28F226',
        'slum-scrap-cone':'28F227','slum-scrap-horn':'28F228','scorched-scrap-glow':'28F229','scorched-scrap-nail':'28F230',
        'scorched-scrap-sail':'28F231','scorched-scrap-teeth':'28F232',
        'base-scrap-teeth':'37F213','base-scrap-pyre':'37F214','base-scrap-blade':'37F215','base-scrap-bank':'37F216',
        'base-scrap-stack':'37F217','base-scrap-arch':'37F218','base-scrap-mast':'37F219','base-scrap-knot':'37F220',
        'base-scrap-dome':'37F221','base-scrap-crag':'37F222','base-scrap-cone':'37F223','base-scrap-horn':'37F224',
        'base-scrap-shards':'37F225','office-scrap-pyre':'06F193','office-scrap-nail':'06F195',
        'port-scrap-arch':'08F5','port-scrap-glow':'08F9','port-scrap-nail':'08F10','ufo-scrap-stack':'58F93',
    }),
};

export default {
    breaks:'frame',
    runs:{
        6:'381:06F193 382:06F195',
        8:'169:08F5 170:08F9-10',
        28:'242:28F1-5 247:28F7-12 253:28F14-18 366:28F169-170 414:28F223-232',
        37:'446:37F213-225',
        51:'171:51F94-101 185:51F110 186:51F115-116 188:51F118',
        52:'130:51F94-101 145:52F109 146:52F111 147:51F115 148:52F116-117',
        53:'157:51F94-101',
        54:'176:51F94-101',
        55:'153:51F94-101 168:52F109 169:55F110 170:52F111 171:55F113 172:52F116-117 174:55F116',
        56:'147:51F94-101',
        57:'150:51F94-101 164:52F116',
        58:'200:51F94 201:58F93 202:51F96-101 214:52F109 215:55F110 216:52F111',
    },
    kinds:[
        girder,post,pier,masonry,scrap,
        // The pieces of a gate fill their storey. Their flat sides must stay inside its edges.
        {name:'Wreck of a fight',placed:1495,copies:wreckage.map(([tag,model,yaw])=>
            one(tag,model,{...(yaw && {yaw}),...(model.startsWith('gate-') && {scale:.998})}))},
        // A heap has a wall's slot in its tile, but the wall is gone. None lies on a map before a fight.
        {name:'Heap at a wall',wall:true,replaces:true,copies:wallWreckage.map(([tag,model])=>one(tag,model,{mirrored:tag[2]==='R'}))},
        {name:'Ruined bathtub',placed:21,model:'ruined-bathtub',copies:[{cells:{'28F169':[0,0,0],'28F170':[1,0,0]},at:[24,12,1]}]},
        {name:'Brown mound',placed:6,model:'brown-mound',copies:[{cells:{'28F5':[0,0,0]}}]},
    ],
};

// Kitchen, bath and cleaning.
import tiledBasin from './tiled-basin.js';
import highToilet from './high-toilet.js';
import lowToilet from './low-toilet.js';
import drumToilet from './drum-toilet.js';
import pedestalBasin from './pedestal-basin.js';
import {clawBath, redBath, giltBath} from './bath-tubs.js';
import suites from './suite-units.js';
import {floorSign, mopBucket, handDryer, mirrorCabinet} from './cleaning-gear.js';
import coffeeMachine from './coffee-machine.js';

export default {
    runs:{
        1:'298:01F150',
        2:'311:02F115',
        3:'112:02F115 114:01F150',
        4:'195:04F39',
        5:'172:02F115',
        7:'285:07F81 287:02F115',
        8:'299:08F166',
        10:'299:10F109',
        11:'137:11F57-58',
        12:'209:02F115 244:12F60',
        14:'99:14F28-29 121:14F53-57 128:14F60 138:14F72 152:14F90-94 163:14F102-105 169:14F108',
        15:'216:02F115 252:15F104-106 258:15F111 260:15F113 267:15F120-124 276:15F129-132',
        19:'136:19F49 143:19F58-59',
        21:'133:21F22 134:02F115',
        22:'175:22F58-59 177:02F115',
        23:'165:02F115',
        25:'103:25F28',
        27:'164:27F29',
        28:'313:28F89 316:28F92-93 392:28F195-196',
        30:'93:01F150 153:12F60',
        33:'139:33F107 141:33F110-111',
        35:'145:35F15-18',
        37:'435:37F192-193',
        50:'256:50F115 257:14F55-56',
    },
    kinds:[
        tiledBasin, highToilet, lowToilet, drumToilet, pedestalBasin, clawBath, redBath, giltBath,
        ...suites, floorSign, mopBucket, handDryer, mirrorCabinet, coffeeMachine,
    ],
};

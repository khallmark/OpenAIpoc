// Chairs and stools.
import squarePadStool from './square-pad-stool.js';
import woodenRoundStool from './wooden-round-stool.js';
import lowPaddedStool from './low-padded-stool.js';
import pedestalStool from './pedestal-stool.js';
import sledStool from './sled-stool.js';
import tallLadderChair from './tall-ladder-chair.js';
import latticeArmchair from './lattice-armchair.js';
import blueBarArmchair from './blue-bar-armchair.js';
import wireBarChair from './wire-bar-chair.js';
import cantileverZChair from './cantilever-z-chair.js';
import directorsChair from './directors-chair.js';
import archedFootstool from './arched-footstool.js';
import portTubCart from './port-tub-cart.js';

export default {
    runs:{
        3:'187:03F199',4:'212:04F56 214:04F58',6:'228:06F18-19',7:'261:07F56-57',
        8:'192:08F46-53 256:08F122-124 350:08F222 352:08F224 354:03F199',12:'191:08F222 296:12F121-122',
        15:'186:15F35 187:15F37-39 274:12F121-122 305:15F160-161',21:'215:21F144',23:'279:21F144',26:'192:21F144',
        30:'63:03F199 68:08F222 70:21F144 76:04F58',33:'186:08F222 187:33F193-195 196:33F202 202:33F208',
        35:'149:35F19-20',50:'332:03F199 334:21F144 351:50F234',
    },
    kinds:[
        squarePadStool, woodenRoundStool, lowPaddedStool, pedestalStool, sledStool, tallLadderChair, latticeArmchair,
        blueBarArmchair, wireBarChair, cantileverZChair, directorsChair, archedFootstool, portTubCart
    ],
};

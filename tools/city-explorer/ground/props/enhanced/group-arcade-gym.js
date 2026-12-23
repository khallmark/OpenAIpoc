// Arcade, casino and gym. 10F159 and 27F232 are listed with this family but are
// door sills lying in a gap in a wall, so they have no model here.
import vaultingBox from './vaulting-box.js';
import gymWeights from './gym-weights.js';
import parallelBars from './parallel-bars.js';
import exerciseBike from './exercise-bike.js';
import treadmill from './treadmill.js';
import {gymRings, gymRopes} from './gym-rings.js';
import {gunmanTarget, bullseyeTarget} from './range-targets.js';
import gamingIsland from './gaming-island.js';
import {poolTable, brownPoolTable} from './pool-table.js';
import slotMachine from './slot-machine.js';
import cueRack from './cue-rack.js';
import {hoodedCabinet, blueCabinet} from './hooded-cabinet.js';

export default {
    runs:{
        2:'267:02F68-74 303:02F106-108',
        3:'171:03F173-175 174:02F70 175:02F73 176:03F180 177:03F182-183 179:02F68-69',
        4:'196:04F40-49 206:03F180 207:04F51 208:03F182-183',
        5:'210:05F80-83 214:03F183 215:05F88-91 219:02F73 220:04F41 274:05F149-155 281:05F157',
        8:'313:08F182-183 315:05F154-155 321:08F190-191 366:08F238-241',
        10:'341:02F69 342:05F88-90 345:10F166-168 348:02F73 349:10F170 350:04F51 351:03F182-183 376:10F200-204 384:10F210',
        11:'253:08F238-241',
        12:'317:08F190-191',
        15:'225:15F76 226:02F72-74 229:03F180 230:04F51 231:03F182-183 233:02F68-69 380:15F247 381:15F249',
        28:'362:28F164-165',
        35:'266:35F182-189',
    },
    kinds:[vaultingBox,gymWeights,parallelBars,exerciseBike,treadmill,gymRings,gymRopes,gunmanTarget,bullseyeTarget,
        gamingIsland,poolTable,brownPoolTable,slotMachine,cueRack,hoodedCabinet,blueCabinet],
};

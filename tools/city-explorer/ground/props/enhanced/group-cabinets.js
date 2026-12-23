// Shelves, wardrobes and cabinets.
import wallShelving from './wall-shelving.js';
import paintedSideboard from './painted-sideboard.js';
import slidingDoorSideboard from './sliding-door-sideboard.js';
import redLacquerCabinet from './red-lacquer-cabinet.js';
import marbleVanity from './marble-vanity.js';
import glassFrontCabinet from './glass-front-cabinet.js';
import bedsideCabinet from './bedside-cabinet.js';
import leggedCabinet from './legged-cabinet.js';
import plankSideboard from './plank-sideboard.js';
import greenLockers from './green-lockers.js';
import partitionedBooths from './partitioned-booths.js';
import smashedFridge from './smashed-fridge.js';
import smashedCooker from './smashed-cooker.js';
import warehouseRack from './warehouse-rack.js';
import louveredCounter from './louvered-counter.js';
import uniformDisplayCase from './uniform-display-case.js';
import flowerTrellis from './flower-trellis.js';

export default {
    runs:{
        2:'294:02F96-99 298:02F101',
        5:'250:05F124-131',
        7:'234:07F27-30',
        8:'267:08F133-134',
        14:'101:14F30-33 105:05F128 106:14F35 136:14F68-69 139:14F75-76 143:14F81-82 149:14F87-89 168:14F107 177:14F116-123',
        15:'257:14F107 284:15F139-145 291:14F76 294:15F149-150 296:14F81-82 302:15F157-158 304:14F89 327:14F30 328:15F184 329:14F32-33',
        28:'295:28F70-73 372:28F175-178 384:28F187-188 388:28F191-194 396:28F199',
        30:'137:30F163-167',
        33:'182:33F182',
        50:'240:14F30 241:15F184 242:14F32-33 244:50F100-101 263:50F125',
    },
    kinds:[
        wallShelving, paintedSideboard, slidingDoorSideboard, redLacquerCabinet, marbleVanity, glassFrontCabinet,
        bedsideCabinet, leggedCabinet, plankSideboard, greenLockers, partitionedBooths, smashedFridge, smashedCooker,
        warehouseRack, louveredCounter, uniformDisplayCase, flowerTrellis,
    ],
};

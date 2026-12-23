// Sofas, armchairs and benches. 08F62 and 08F63 are the right end of the Space
// Port's seating.
import {ringBench, brokenRingBench} from './ring-bench.js';
import portSeating from './port-seating.js';
import shellSofa from './shell-sofa.js';
import hospitalSofa from './hospital-sofa.js';
import plankSettle from './plank-settle.js';
import tapestryLoveseat from './tapestry-loveseat.js';
import giltSettee from './gilt-settee.js';
import spaceportSofa from './spaceport-sofa.js';
import swoopChair from './swoop-chair.js';
import balloonSofa from './balloon-sofa.js';
import rodLounger from './rod-lounger.js';
import tubArmchair from './tub-armchair.js';
import scrappedRecliner from './scrapped-recliner.js';

export default {
    runs:{
        1:'227:01F71-82',
        3:'99:03F75-80 192:03F207-208',
        5:'258:05F132-133 268:05F142-143',
        6:'259:06F51-54',
        7:'270:07F66-68',
        8:'208:08F62-73',
        10:'235:10F43-50',
        12:'274:12F94-96 298:12F125',
        14:'107:14F38-39 117:14F48-51 141:14F77-78 157:14F95-96 161:14F100-101 171:14F110-111',
        15:'190:15F40-43 248:14F95-96 250:15F102-103 264:15F117-118 292:15F147-148 307:12F125 308:12F94-96 311:01F77-82 321:01F71-76',
        28:'289:28F64-69 386:28F189-190',
        33:'177:33F174 178:33F176-178 181:33F180 183:33F183-185',
        36:'122:36F33 123:06F53',
        50:'246:05F132 247:50F103-105 254:50F113',
    },
    kinds:[ringBench,brokenRingBench,portSeating,shellSofa,hospitalSofa,plankSettle,tapestryLoveseat,
        giltSettee,spaceportSofa,swoopChair,balloonSofa,rodLounger,tubArmchair,scrappedRecliner],
};

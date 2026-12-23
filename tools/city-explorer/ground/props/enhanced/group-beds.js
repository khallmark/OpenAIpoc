// Beds.
import fourPosterBed from './four-poster-bed.js';
import policeBunk from './police-bunk.js';
import patchworkBed from './patchwork-bed.js';
import pineBed from './pine-bed.js';
import purpleBed from './purple-bed.js';
import wickerBed from './wicker-bed.js';
import curtainedCot from './curtained-cot.js';
import quartersBed from './quarters-bed.js';

export default {
    runs:{
        2:'406:02F212-215',
        5:'260:05F134-137 270:05F144-147',
        14:'109:05F134 110:14F41 111:05F136-137 132:14F64-67 145:14F83-86 173:14F112-115',
        15:'280:15F135-138 298:14F83-86',
        28:'368:28F171-174 380:28F183-186',
        37:'395:37F152-155',
        50:'250:05F134 251:14F41 252:05F136-137',
    },
    kinds:[fourPosterBed,policeBunk,patchworkBed,pineBed,purpleBed,wickerBed,curtainedCot,quartersBed],
};

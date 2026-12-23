// Wreckage, girders and ruins.
import {girder, post} from './wreck-girder.js';
import {masonry, ruinedPier} from './wreck-masonry.js';
import {bathtub, mound} from './wreck-bathtub.js';
import burntScrap from './wreck-scrap.js';

export default {
    runs:{
        6:'381:06F193 382:06F195',
        8:'169:08F5 170:08F9-10',
        28:'242:28F1-5 247:28F7-12 253:28F14-18 366:28F169-170 414:28F223-232',
        37:'446:37F213-225',
        51:'185:51F110 186:51F115-116 188:51F118',
        52:'145:52F109 146:52F111 147:51F115 148:52F116-117',
        55:'168:52F109 169:55F110 170:52F111 171:55F113 172:52F116-117 174:55F116',
        57:'164:52F116',
        58:'201:58F93 214:52F109 215:55F110 216:52F111',
    },
    kinds:[girder,post,masonry,ruinedPier,bathtub,mound,burntScrap],
};

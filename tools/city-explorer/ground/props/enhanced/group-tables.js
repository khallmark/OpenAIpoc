// Tables.
import glassCoffeeTable from './glass-coffee-table.js';
import {councilTable, meetingTable} from './meeting-table.js';
import officeCounter from './office-counter.js';
import foldingTable from './folding-table.js';
import displayCase from './display-case.js';
import kitchenWorktable from './kitchen-worktable.js';
import turnedTable from './turned-table.js';
import scrollLegTable from './scroll-leg-table.js';
import fourLegTables from './four-leg-tables.js';
import cafeTables from './cafe-tables.js';
import banquetTable from './banquet-table.js';
import oddTables from './odd-tables.js';

export default {
    runs:{
        1:'223:01F67-70 308:01F162-169',
        2:'329:02F133 410:02F216-217',
        3:'121:03F115 122:03F117-122 146:02F133 188:03F200',
        4:'213:04F57 305:04F188-190 313:04F197-198',
        5:'151:05F15 191:05F60-63 264:05F138-141 282:05F158-159 295:05F173',
        6:'212:06F2 263:06F55-62 282:06F74 308:05F62-63 310:03F115 311:03F117-119 314:06F111 315:03F121-122 317:06F114 318:05F63 319:06F116-121 326:06F128-131',
        7:'231:06F2 298:05F60-63 302:03F115 303:07F106 304:03F117 305:03F119 306:06F111 307:03F121-122',
        8:'175:06F74 271:05F60-63 275:03F115 276:07F106 277:03F117-119 280:06F111 281:03F121-122 319:08F188-189 353:08F225 355:03F200',
        10:'310:03F115 311:07F106 312:03F117 313:03F119-122 374:10F198-199 383:10F209',
        11:'154:05F60-63 158:03F115 159:07F106 160:03F117-119 163:06F111 273:03F121-122',
        12:'256:05F60-63 260:03F115 261:03F117-119 264:06F111 265:03F121-122 295:12F119 316:12F144',
        14:'113:14F44 114:01F70 115:14F46 116:05F141 127:14F59 170:14F109 185:14F124-125',
        15:'203:15F54-56 218:06F74 244:15F96-99 259:14F109 273:15F126 317:15F173 318:01F68 319:15F175-176 331:15F187 340:15F196-199',
        21:'216:04F57',
        23:'280:04F57',
        26:'120:26F36 193:04F57',
        28:'265:28F26-29 376:28F179-182 394:28F197-198',
        30:'64:03F200 71:04F57 77:10F199 147:05F158 148:30F187',
        32:'129:03F115 130:03F117 131:03F119-122',
        33:'197:33F203 203:33F209',
        36:'100:06F2 124:36F37 125:36F39-40 142:05F60-61 144:03F115 145:07F106 146:03F119 147:03F122 148:36F75 149:06F117 150:36F77-79 155:06F128 156:36F87 157:06F131',
        37:'329:05F60-63',
        50:'202:03F115 203:03F117 204:03F119-120 209:03F121-122 259:50F118 264:50F126 333:03F200 335:04F57 354:50F237',
    },
    kinds:[glassCoffeeTable,meetingTable,councilTable,officeCounter,foldingTable,displayCase,kitchenWorktable,
        turnedTable,scrollLegTable,...fourLegTables,...cafeTables,banquetTable,...oddTables],
};

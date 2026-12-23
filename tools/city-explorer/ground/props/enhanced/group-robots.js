// Robots and androids.
import factoryRobot from './factory-robot.js';
import plinthRobot from './plinth-robot.js';
import ringBaseRobot from './ring-base-robot.js';
import {domed, human} from './console-robot.js';
import helmetCleaner from './helmet-cleaner.js';
import tankCleaner from './tank-cleaner.js';
import treatmentRobot from './treatment-robot.js';
import strutRobot from './strut-robot.js';

export default {
    runs:{
        '3':'110:03F101-102 151:03F151',
        '4':'246:04F93-96',
        '5':'202:04F93-94 204:05F74-75',
        '6':'331:06F133',
        '7':'286:03F102',
        '8':'329:08F198 338:03F101-102',
        '10':'328:03F151',
        '14':'130:14F62-63 159:14F97 160:14F99 167:14F106',
        '15':'214:03F101-102 255:15F108-109 262:15F115 263:14F63 266:15F119',
        '21':'143:06F133',
        '26':'113:26F27',
        '27':'227:27F108',
        '32':'158:32F85',
        '33':'204:33F214',
        '35':'141:35F9-10 143:35F12-13',
        '50':'214:50F55-57 255:50F114 260:50F119',
    },
    kinds:[factoryRobot,plinthRobot,ringBaseRobot,domed,human,helmetCleaner,tankCleaner,treatmentRobot,strutRobot],
};

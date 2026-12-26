// Ground vehicles and heavy plant.
import {airtaxi, factoryVan, phoenix, policeCar, policeHovercar} from './parked-vehicles.js';
import redCar from './red-car.js';
import autotrans from './autotrans.js';
import rescueTransport from './rescue-transport.js';
import constructionVehicle from './construction-vehicle.js';
import robotLoader from './robot-loader.js';
import cementMixer from './cement-mixer.js';
import burntOutCar from './burnt-out-car.js';

export default {
    breaks:'frame',
    runs:{
        2:'332:02F136-139 336:02F142-204',
        5:'153:05F19-20 296:05F174-205 328:05F207-223 345:05F226-231 351:05F234-237 355:05F239 356:05F242-245 360:05F249-251',
        8:'184:08F38-39 186:05F20 187:08F41-45',
        12:'207:05F19-20 327:12F156-215',
        14:'93:05F19-20',
        18:'114:05F19-20',
        22:'197:05F19-20 295:22F187-229',
        23:'118:23F1-43',
        25:'118:05F19-20 208:25F183-220',
        26:'121:05F20 122:05F19',
        27:'217:27F98-99 263:27F144-198 318:27F200-218 341:27F223',
        28:'258:28F19-25',
        30:'58:05F19-20',
    },
    kinds:[redCar,autotrans,factoryVan,airtaxi,phoenix,policeCar,policeHovercar,
           rescueTransport,constructionVehicle,robotLoader,cementMixer,burntOutCar],
};

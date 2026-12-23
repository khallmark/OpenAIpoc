// Ground vehicles and heavy plant. rescue-transport.js and construction-vehicle.js
// hold tile plans for the library's own files, for when the maps can draw GLBs.
// Their `runs` then join the ones below.
import redCar from './red-car.js';
import autotrans from './autotrans.js';
import robotLoader from './robot-loader.js';
import cementMixer from './cement-mixer.js';
import burntOutCar from './burnt-out-car.js';

export default {
    runs:{
        5:'153:05F19-20',
        8:'184:08F38-39 186:05F20 187:08F41-45',
        12:'207:05F19-20 327:12F156-183',
        14:'93:05F19-20',
        18:'114:05F19-20',
        22:'197:05F19-20 295:22F187-229',
        25:'118:05F19-20',
        26:'121:05F20 122:05F19',
        27:'217:27F98-99 263:27F144-153',
        28:'258:28F19-25',
        30:'58:05F19-20',
    },
    kinds:[redCar,autotrans,robotLoader,cementMixer,burntOutCar],
};

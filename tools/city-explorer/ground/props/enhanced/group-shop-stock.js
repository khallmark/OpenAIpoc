// Shop stock, luggage and signs.
import dinosaurMascot from './dinosaur-mascot.js';
import portLuggage from './port-luggage.js';
import rubbleCrate from './rubble-crate.js';
import shopClothing from './shop-clothing.js';
import shopElectrics from './shop-electrics.js';
import shopSigns from './shop-signs.js';
import shopTables from './shop-tables.js';
import tubeFittings from './tube-fittings.js';

export default {
    runs:{
        8:'340:08F212-221',
        12:'210:12F26-41 277:12F101-107 287:12F111-118 299:12F126-135 310:12F137-140 319:12F147-154',
        27:'186:27F51',
        28:'356:28F147 357:12F101 360:12F107 361:28F159',
        35:'234:35F138-140 264:35F179-180',
    },
    kinds:[portLuggage, ...shopSigns, ...shopElectrics, shopTables, ...shopClothing, dinosaurMascot, rubbleCrate, ...tubeFittings],
};

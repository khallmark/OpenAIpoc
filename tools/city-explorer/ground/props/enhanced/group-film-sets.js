// Film studio sets.
import table from './film-table.js';
import towers from './film-towers.js';
import landmark from './film-landmark.js';
import piano from './film-piano.js';
import truss from './film-truss.js';
import workshop from './film-workshop.js';
import lamps from './film-lamps.js';
import camera from './film-camera.js';
import trunk from './film-trunk.js';
import curios from './film-curios.js';
import windMachine from './film-wind-machine.js';

export default {
    // The atlas holds two drawings of 50F183.
    runs:{50:'276:50F140-148 291:50F159-183 316:50F183 317:50F185-190 323:50F192-193 326:50F195-200 337:50F206-207 '+
        '342:50F225-233 352:50F235-236 355:50F239-255'},
    kinds:[table,towers,...landmark,piano,truss,...workshop,lamps,camera,trunk,curios,...windMachine],
};

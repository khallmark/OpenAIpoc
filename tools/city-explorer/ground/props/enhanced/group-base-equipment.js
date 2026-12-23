// X-COM base equipment.
import armory from './base-armory.js';
import conduits from './base-conduits.js';
import coolant from './base-coolant.js';
import gateway from './base-gateway.js';
import hull from './base-hull.js';
import vents from './base-vents.js';

export default {
    runs:{37:'276:37F1-2 278:37F4-5 280:37F7-10 292:37F19-20 318:37F47-48 321:37F53-60 333:37F65-68 337:37F73-74 354:37F100-113 368:37F115-116 370:37F118 371:37F120-127 379:37F132-144 392:37F146-147 394:37F150 399:37F156-191 437:37F194-202 459:37F229 460:37F232 461:37F234'},
    kinds:[...armory,...conduits,...coolant,...gateway,...hull,...vents],
};

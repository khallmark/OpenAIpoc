// Statues and figures.
import parkStatue from './park-statue.js';
import globePillar from './globe-pillar.js';
import spirePillar from './spire-pillar.js';
import balusterVase from './baluster-vase.js';
import liddedFlask from './lidded-flask.js';
import gallerySculpture from './gallery-sculpture.js';
import amberStand from './amber-stand.js';
import golfBag from './golf-bag.js';
import templeBrazier from './temple-brazier.js';
import thornSpire from './thorn-spire.js';
import ribbonSculpture from './ribbon-sculpture.js';
import wingedStatue from './winged-statue.js';
import {filmDragon, filmLizard} from './film-monster.js';

export default {
    runs:{
        1:'249:01F94-96',6:'215:06F5 236:06F26 251:06F41',8:'305:08F172-179',11:'205:11F158-165',15:'371:01F96',
        28:'397:28F201 398:28F203',35:'196:35F87-88 243:35F148-149',36:'112:36F18 113:01F94-95 116:06F41 167:36F109-111',
        50:'325:50F194 339:50F208',
    },
    kinds:[parkStatue,globePillar,spirePillar,balusterVase,liddedFlask,gallerySculpture,
        amberStand,golfBag,templeBrazier,thornSpire,ribbonSculpture,wingedStatue,filmLizard,filmDragon],
};

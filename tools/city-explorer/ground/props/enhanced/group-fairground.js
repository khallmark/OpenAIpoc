// Fairground and stage pieces.
import {pylonBase, pylonShaft} from './port-pylon.js';
import {lampBank, loudspeaker, twinPosts} from './arena-rig.js';
import {goalLeg, ringGoal} from './ring-goal.js';
import parkGeneratorEnd from './park-generator-end.js';

export default {
    runs:{8:'228:08F94-100',10:'408:10F235-248',11:'115:11F10'},
    kinds:[pylonBase,pylonShaft,twinPosts,lampBank,loudspeaker,ringGoal,goalLeg,parkGeneratorEnd],
};

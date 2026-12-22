import {pick} from './surface.js';

export default {
    name:'Toilet',
    surface:pick({seat:'plastic',pipe:'chrome',metal:'chrome',chain:'chrome',water:'glass'},'glaze'),
};

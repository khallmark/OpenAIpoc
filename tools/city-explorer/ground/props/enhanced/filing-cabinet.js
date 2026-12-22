import {pick} from './surface.js';

export default {
    name:'Filing cabinet',
    surface:pick({41:'steel',230:'paper',240:'chrome',236:'chrome',241:'matte'},'paint'),
};

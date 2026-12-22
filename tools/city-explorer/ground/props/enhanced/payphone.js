import {pick} from './surface.js';

export default {
    name:'Payphone',
    surface:pick({shell:'paint',panel:'paint',face:'steel',chrome:'chrome',trim:'steel',screen:'glass',light:'glaze',dark:'glaze',
        recess:'matte',242:'matte'},'plastic'),
};

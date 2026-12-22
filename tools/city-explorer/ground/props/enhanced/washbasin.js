import {pick} from './surface.js';

export default {
    name:'Washbasin',
    surface:pick({grout:'matte',242:'matte',chrome:'chrome',water:'glass',shine:'glass'},'glaze'),
};

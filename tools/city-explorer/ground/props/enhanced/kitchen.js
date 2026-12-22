import {all, pick} from './surface.js';

export default {
    name:'Kitchen',
    surface:pick({134:'matte',41:'matte',240:'matte',231:'steel',...all('234 235 236','chrome'),...all('244 216 150 10','glass')},'paint'),
};

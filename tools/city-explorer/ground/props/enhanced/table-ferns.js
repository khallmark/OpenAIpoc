import {all, pick} from './surface.js';

export default {
    name:'Table ferns',
    surface:pick({66:'stone',...all('116 117 118 119 170 172','wood'),...all('123 124 125 126','glaze')},'leaf'),
};

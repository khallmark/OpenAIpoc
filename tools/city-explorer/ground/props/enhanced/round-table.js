import {all, pick} from './surface.js';

export default {
    name:'Round table',
    surface:pick({top:'plastic',rim:'chrome',...all('231 234 236 238 24 31 239 242','chrome')},'plastic'),
};

import {all, pick} from './surface.js';

export default {
    name:'Round stool',
    surface:pick({top:'leather',rim:'leather',...all('231 234 236 238 24 31 239 242','chrome')},'plastic'),
};

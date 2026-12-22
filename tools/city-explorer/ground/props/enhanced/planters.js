import {all, pick} from './surface.js';

export default {
    name:'Planters',
    surface:pick({...all('panel post rim soil','stone'),...all('stem cane','wood')},'leaf'),
};

import {all, pick} from './surface.js';

export default {
    name:'Arcade',
    surface:pick({...all('41 52 134 135','matte'),...all('232 234','chrome'),...all('27 39','steel'),
        ...all('8 9 110 98 99 100 101 235','paint')},'plastic'),
};

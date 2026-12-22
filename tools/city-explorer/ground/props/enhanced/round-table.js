import {foot, ribs} from './parts.js';
import {all, pick} from './surface.js';

// A diner table with a ribbed chrome band.
function roundTable(k) {
    foot(k,5.3,8.4,.95);
    k.lathe([[0,8.3],[7.6,8.3],[8.3,8.45],...ribs(8.8,8.45,9.2,3),[8.4,9.36]],'rim',{sides:32});
    k.lathe([[8.4,9.36],[7.3,9.4]],'top',{sides:32});
    k.lathe([[7.3,9.4],[6.95,9.4]],'rim',{sides:32});
    k.lathe([[6.95,9.4],[0,9.4]],'top',{sides:32});
}

export default {
    name:'Round table',
    surface:pick({top:'plastic',rim:'chrome',...all('231 234 236 238 24 31 239 242','chrome')},'plastic'),
    build:roundTable,
};

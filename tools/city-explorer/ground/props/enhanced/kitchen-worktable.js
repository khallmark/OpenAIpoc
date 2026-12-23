// The steel table's top with a kitchen's things on it. Three stand in a row, so the
// frame is the plain one, without the workshop table's gussets and leveling feet.
import {steelTop, edge} from '../tables.js';
import {all, pick} from './surface.js';
import {block, corners} from './table-parts.js';
import {coffeeMaker, kettle, pot} from './table-wares.js';

const T=9.8;
const things={
    coffee:k=>k.at([5,-4.9],0,()=>k.within(([x,y,z])=>[x*1.35,y*1.25,z],()=>coffeeMaker(k))),
    kettle:k=>k.at([3.6,3.6],-45,()=>k.within(([x,y,z])=>[x*1.3,y*1.3,z*1.14],()=>kettle(k))),
    pots:k=>{
        const bar=(at,z,r,long)=>k.at(at,-45,()=>k.tube([[r-.2,0,z],[r+long,0,z+.15]],[.36,.3],'steel',3));
        pot(k,4.7,4.7,[-.6,5.4]);
        bar([-.6,5.4],3.6,4.7,5.2);
        k.tube([[-3.4,1.6,4],[-4.2,.8,3.6],[-4.2,.8,2.4],[-3.4,1.6,2]],.35,'copper',3);
        for (const [r,h,z,long] of [[4.4,4,0,5.6],[3.6,3.3,3.6,4.6],[2.3,2.9,6.6,0]]) {
            k.within(([x,y,v])=>[x,y,v+z],()=>pot(k,r,h,[2.6,-4.4]));
            if (long) bar([2.6,-4.4],z+h-.6,r,long);
        }
        k.at([2.6,-4.4,6.6],-45,()=>k.tube([[2.2,0,2.4],[3.5,0,2.2],[3.5,0,.8],[2.2,0,.6]],.3,'copper',3));
    },
};
function worktable(k, item) {
    steelTop(k,T,edge);
    corners(10.4,10.4,([x,y])=>block(k,[x-1,y-1,0],[x+1,y+1,T-.4],236));
    for (const s of [-10.6,10.6]) {
        block(k,[-9.4,s-.4,T-2.4],[9.4,s+.4,T-.4],239);
        block(k,[s-.4,-9.4,T-2.4],[s+.4,9.4,T-.4],239);
    }
    k.at([0,0,T],0,()=>things[item](k));
}

export default {
    name:'Kitchen worktable',
    placed:33,
    copies:[['04F188','coffee'],['04F189','kettle'],['04F190','pots']].map(([tag,shape])=>({cells:{[tag]:[0,0,0]},at:[12,12,0],shape})),
    look:{machine:142,trim:141,dark:243,steel:235,enamel:101,copper:172},
    surface:pick({242:'matte',machine:'paint',trim:'paint',dark:'plastic',steel:'chrome',enamel:'glaze',copper:['gold',172],...all('25','steel')},'steel'),
    build:worktable,
};

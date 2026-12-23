// A floor vase thrown as a stack of rings and balls, open at the top. Three
// tilesets draw the same picture, one of them set lower on its tile.
import {circle} from './parts.js';

const outline=[[4.6,0],[5.2,.5],[5.25,1.7],[4.55,2.5],[3.95,3.2],[4.5,3.9],[5.15,4.8],[4.9,5.8],[3.7,6.9],[4,7.6],[5.1,8.6],
    [5.25,9.6],[4.6,10.8],[3.75,11.8],[4.6,12.5],[4.95,13.1],[4.5,13.8],[4.1,14.4],[4.9,15.4],[5.75,16.5],[5.45,16.8]];

function vase(k) {
    k.loft(outline.map(([r,z])=>circle(14,a=>[r*Math.cos(a),r*Math.sin(a),z])),'glaze',{caps:false});
    k.lathe([[5.45,16.8],[4.2,15.4],[3.2,13.6]],'glaze',{sides:7});
    k.lathe([[3.2,13.6],[0,13.4]],'dark',{sides:7});
}

export default {
    name:'Baluster vase',
    placed:146,
    copies:['01F96','06F26','36F18'].map(tag=>({cells:{[tag]:[0,0,0]},at:[12,12]})),
    look:{glaze:122,dark:78},
    surface:key=>key==='dark' ? 'matte' : 'glaze',
    soft:true,
    build:vase,
};

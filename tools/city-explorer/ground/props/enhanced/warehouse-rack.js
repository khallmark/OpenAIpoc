// Open racks, tall in wood and low in metal. The turned sprites show daylight
// between the shelves, so the back is open.
import {board} from './cabinet-parts.js';

const D=8, t=.6;

function rack(k,{wide,high,shelves}) {
    const x=wide/2;
    for (const s of [-1,1]) k.box([Math.min(s*x,s*(x-t)),-D/2,0],[Math.max(s*x,s*(x-t)),D/2,high],'side',.12);
    for (let i=0;i<shelves;i++) {
        const z=i*(high-.55)/(shelves-1);
        board(k,[-x+t,-D/2+.1,z],[x-t,D/2-.35,z+.5],'shelf','lrf');
        board(k,[-x+t,D/2-.35,z-(i ? .25 : 0)],[x-t,D/2-.12,z+.55],'edge','lr');
    }
}

const tall={wide:21.6,high:17.9,shelves:5}, low={wide:20.4,high:9.4,shelves:3};
const tan={side:172,shelf:173,edge:172}, oak={side:172,shelf:116,edge:181}, maroon={side:64,shelf:183,edge:64};
export default {
    name:'Warehouse rack',
    placed:140,
    copies:[
        {cells:{'30F163':[0,0,0]},shape:tall,at:[12.4,12],yaw:0,look:tan},
        {cells:{'30F165':[0,0,0]},shape:tall,at:[12,12.4],yaw:-90,look:oak},
        {cells:{'30F164':[0,0,0]},shape:{...tall,wide:20.3},at:[13.5,12.7],yaw:321,look:maroon},
        {cells:{'30F167':[0,0,0]},shape:low,at:[12.4,12],yaw:0,look:{side:240,shelf:31,edge:27}},
        {cells:{'30F166':[0,0,0]},shape:low,at:[12,12],yaw:304,look:{side:233,shelf:52,edge:22}},
    ],
    surface:(key,ink)=>[240,31,27,233,52,22].includes(ink) ? 'steel' : 'wood',
    build:rack,
};

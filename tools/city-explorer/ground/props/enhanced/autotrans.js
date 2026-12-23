// The cargo hauler from the city, parked in the weapons store. The maps repeat a
// few of its sprites, so the plan matters: each tile gets its own part of the model.
import {grid} from './parts.js';
import {library} from './library.js';
import data from './library/autotrans.js';

const model=library(data);

function truck(k) {
    model.draw(k,11.45);
    // The library file is solid. A bed inside the box shows when the floor above is
    // cut away, as it does in the sprites.
    const [x,back,front]=[32.4,-67,27.2], corners=[[-x,back],[x,back],[x,front],[-x,front]];
    k.face(corners.map(([a,b])=>[a,b,8]),[0,0,0],'paint/0');
    corners.forEach(([a,b],i)=>{
        const [c,d]=corners[(i+1)%4];
        k.face([[a,b,8],[c,d,8],[c,d,20],[a,b,20]],[(a+c)*.6,(b+d)*.6-8,14],'paint/1');
    });
}

export default {
    name:'Autotrans',
    placed:2,
    copies:[{cells:grid('22F',`
        229 228 228 227
        226 219 219 225
        224 219 219 223
        222 219 219 221
        220 219 219 218
        217 216 215 214
        213 212 211 210
        209 208 207 206`,`
        .   .   .   .
        205 204 203 202
        201 198 198 200
        199 198 198 197
        196 195 194 193
        192 191 190 189
        .   188 187 .`)}],
    look:{...model.look,'paint/0':150,'paint/1':151},
    surface:model.surface,
    build:truck,
};

// The cargo hauler from the city, parked in the weapons store. The maps repeat a
// few of its sprites, so the plan matters: each tile gets its own part of the model.
import {grid} from './parts.js';

// The library file is solid. A bed inside the box shows when the floor above is
// cut away, as it does in the sprites.
function bed(k) {
    const [x,back,front]=[32.4,-67,27.2], corners=[[-x,back],[x,back],[x,front],[-x,front]];
    k.face(corners.map(([a,b])=>[a,b,8]),[0,0,0],'floor');
    corners.forEach(([a,b],i)=>{
        const [c,d]=corners[(i+1)%4];
        k.face([[a,b,8],[c,d,8],[c,d,20],[a,b,20]],[(a+c)*.6,(b+d)*.6-8,14],'side');
    });
}

export default {
    name:'Autotrans',
    placed:2,
    model:'autotrans',
    scale:11.45,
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
    look:{floor:150,side:151},
    surface:()=>'paint',
    build:bed,
};

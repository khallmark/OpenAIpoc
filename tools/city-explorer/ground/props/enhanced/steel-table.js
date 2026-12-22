import {edge, steelTop} from '../tables.js';
import {pick} from './surface.js';

// Tubular legs on leveling feet, channel rails and corner gussets under a top at z.
export function frame(k,z) {
    for (const x of [-10,10]) for (const y of [-10,10]) {
        k.tube([[x,y,1.05],[x,y,z-1.3]],.95,236,10);
        // A screw foot: round pad, threaded stem, lock nut.
        k.lathe([[1.1,0],[1.1,.2],[.45,.45],[0,.45]],242,{at:[x,y],sides:10});
        k.tube([[x,y,.4],[x,y,1.1]],.22,236,6);
        k.lathe([[0,.72],[.55,.72],[.55,1],[0,1]],239,{at:[x,y],sides:6});
        // A gusset plate braces the corner and bolts through to the leg.
        k.at([x*.87,y*.87],Math.atan2(y,x)*180/Math.PI+90,()=>{
            k.box([-1.77,-.1,z-2.8],[1.77,.1,z-.45],239);
            k.tube([[0,.4,z-1.6],[0,-1.3,z-1.6]],.2,236,6);
            k.box([-.3,.1,z-1.8],[.3,.32,z-1.4],239);
        });
    }
    // Each skirt rail is folded from sheet: a web, a rolled hem and an inward return.
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        k.box([-9.3,9.95,z-3],[9.3,10.4,z-.4],239);
        k.tube([[-9.3,10.3,z-3],[9.3,10.3,z-3]],.2,239,6);
        k.box([-9.3,9.2,z-3],[9.3,9.95,z-2.75],239);
    });
}

export default {
    name:'Steel table',
    surface:pick({242:'matte'},'steel'),
    build:k=>{
        steelTop(k,10.8,edge);
        frame(k,10.8);
    },
};

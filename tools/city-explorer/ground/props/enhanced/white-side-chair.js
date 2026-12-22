import {hoop, ring} from '../seating.js';
import {pick} from './surface.js';

const sides=[-1,1];

// The molded shell holds a loose piped cushion with a button in its middle.
function sideChair(k,back='panel') {
    const rim=ring(32,5.6,5.2,.38), seat=(size,z)=>rim.map(([x,y])=>[x*size,y*size+.1,z-.018*y*size]);
    k.loft([[.9,4.5],[.97,4.6],[1,4.85],[1,5.35],[.97,5.58],[.92,5.6],[.88,5.52]].map(p=>seat(...p)),'frame');
    // Welts top and bottom box the side; the crown rises between them.
    k.loft([[.88,5.5],[.9,5.62],[.905,5.74],[.89,5.84],[.895,5.95],[.91,6.04],[.905,6.13],[.88,6.18],[.8,6.29],[.62,6.4],[.34,6.44]]
        .map(p=>seat(...p)),'seat');
    k.lathe([[.3,6.42],[.34,6.47],[.2,6.53],[0,6.54]],'seat',{at:[0,.1],sides:10});

    // The back leans, and its middle is dished away from the sitter.
    const lean=(x,y,z)=>[x,y-4.7-(z-5)*.2-.7*(1-x*x/32),z];
    const low=5.3, high=12.4;
    if (back==='panel') {
        // Upright sections drop toward the ends to round the top corners, and
        // the shell thickens upward into a rolled top edge.
        const columns=[[5.65,1.25,.3],[5.58,.85,.42],[5.4,.55,.5],[5.15,.3,.55],[4.8,.13,.58],[4.2,.04,.58],[3.4,0,.58],[2.2,0,.58],[.8,0,.58]];
        const all=[...columns.map(([x,...c])=>[-x,...c]),...columns.reverse()];
        k.loft(all.map(([x,drop,t])=>{
            const top=high-drop, foot=low+drop*.3;
            return [[-t,foot+.3],[-t*1.14,top-.75],[-t*1.18,top-.45],[-t*1.06,top-.16],[-t*.55,top-.02],[t*.55,top-.02],
                [t*1.06,top-.16],[t*1.18,top-.45],[t*1.14,top-.75],[t,foot+.3],[t*.5,foot],[-t*.5,foot]].map(([y,z])=>lean(x,y,z));
        }),'frame');
    } else {
        // Four rails with the same outer corners surround the opening.
        const middle=(low+high)/2, half=(high-low)/2;
        hoop(k,ring(32,1,1,.33).map(([x,z])=>
            [[1,0],[.97,.45],[.92,.6],[.8,.6],[.75,.45],[.72,0],[.75,-.45],[.8,-.6],[.92,-.6],[.97,-.45]]
                .map(([s,y])=>lean(x*5.65*s,y,middle+z*half*s))),'frame');
    }

    for (const s of sides) {
        const leg=(path,radius)=>k.tube(path.map(([x,y,z])=>[s*x,y,z]),radius,'frame',7);
        leg([[4.3,3.8,4.95],[4.6,4.1,4.1],[4.85,4.4,3.4],[5.2,4.9,1.6],[5.5,5.4,0]],[.95,.9,.85,.68,.52]);
        leg([[4.8,-5.35,7],[4.82,-5.05,6],[4.85,-4.75,5],[5.05,-5.1,3.4],[5.35,-5.75,1.6],[5.7,-6.5,0]],[.4,.7,.92,.85,.68,.52]);
        // Dark glides keep the feet off the floor.
        for (const [x,y] of [[5.5,5.4],[5.7,-6.5]]) k.lathe([[.5,0],[.56,.08],[.48,.2]],241,{at:[s*x,y],sides:10});
        // The short arms are cantilevered from the edges of the back.
        k.loft([[5.15,-5.7,8.12,.5,.7],[5.5,-4.9,8.14,.68,.55],[5.95,-3.8,8.12,.82,.42],[6.05,-2.2,7.92,.9,.38],[6.05,-.6,7.75,.95,.36],
            [6.05,.35,7.6,.8,.32],[6.05,.75,7.52,.4,.18]].map(([x,y,z,wide,thick])=>
            ring(12,wide,thick,.6).map(([u,v])=>[s*(x+u),y,z+v])),'frame');
    }
}

export default {
    name:'White side chair',
    surface:pick({seat:'fabric',241:'matte'},'plastic'),
    // Vanilla draws it at the same reduced size.
    build:(k,shape)=>k.within(p=>p.map(v=>v*.92),()=>sideChair(k,shape)),
};

import {hoop, ring} from '../seating.js';
import {pick} from './surface.js';

// A turned post with beaded hubs and an acorn finial. Each point's ink paints
// the band that ends there.
const post=[[0,2.05],[.9,2.15],[1.12,2.4],[1.15,2.6],[1.19,2.85,118],[1.14,3.3,118],[1.19,3.75,118],[1.15,4,118],[.98,4.18],
    [.78,4.42],[.7,4.8],[.62,8.3],[.72,8.45],[.8,8.62],[.95,8.8],[.99,9.02,118],[.99,9.28,118],[.95,9.5,118],[.78,9.66],
    [.62,9.82],[.55,12.8],[.7,13.1],[.95,13.4],[.99,13.62,118],[.99,13.98,118],[.95,14.2,118],[.62,14.42],[.48,14.68],
    [.6,14.9],[.66,15.15],[.52,15.42],[.28,15.64],[0,15.7]];

function coatStand(k) {
    k.lathe(post.map(([r,z])=>[r,z]),band=>post[band+1][2] ?? 116,{sides:9});
    const arms=(count,turn,path,radius,ink,sides)=>{
        for (let i=0;i<count;i++) {
            const a=(i+turn)*2*Math.PI/count, c=Math.cos(a), s=Math.sin(a);
            k.tube(path.map(([r,z])=>[r*c,r*s,z]),radius,ink,sides);
        }
    };
    // Splayed feet shod with brass caps.
    arms(4,0,[[.7,3.7],[1.5,3.55],[2.2,3.2],[3.3,2.3],[4.3,1.4],[5,.82],[5.6,.47],[6.1,.36],[6.4,.33]],
        [.62,.64,.66,.63,.6,.57,.55,.5,.46],116,4);
    arms(4,0,[[6.3,.34],[6.4,.33],[6.58,.31],[6.66,.31]],[.47,.5,.46,.3],169,4);
    // Each hook dips from the post, fans outward and curls over to a knob.
    arms(6,.25,[[.7,13.6],[1.5,13.62],[2.2,13.8],[3.3,14.6],[4.2,15.4],[4.9,16.3],[5.4,16.9],[5.9,17.1],[6.25,17.1],[6.45,17.06],[6.55,17]],
        [.52,.5,.5,.47,.45,.43,.42,.4,.48,.45,.25],116,4);
    arms(4,0,[[.6,9.15],[4.4,9.15]],.34,118,4);
    // Collars clamp the spokes to the umbrella ring.
    arms(4,0,[[4.05,9.15],[4.15,9.15],[4.35,9.15],[4.45,9.15]],[.3,.44,.44,.3],118,4);
    hoop(k,ring(20,1,1).map(([u,v])=>ring(8,.4,.54).map(([r,z])=>[u*(4.65+r),v*(4.65+r),9.15+z/k.tall])),116);
}

export default {
    name:'Coat stand',
    surface:pick({169:'gold'},'wood'),
    build:coatStand,
};

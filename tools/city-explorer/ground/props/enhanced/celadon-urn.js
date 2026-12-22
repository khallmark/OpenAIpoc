import {circle} from './parts.js';

function urn(k) {
    // Shallow flutes fade out toward the foot and the neck.
    const n=56, outline=[[3.6,0],[4.1,.12],[4.05,.5],[4.5,1],[5.5,1.8],[6.35,2.8],[6.95,4],[7.3,5.2],[7.3,6.3],[7,7.6],[6.5,8.6],[5.9,9.5],
        [5.15,10.3],[4.85,11],[4.85,11.7],[5.4,12.5],[6.2,13.1],[6.65,13.45],[6.6,13.75],[6.2,13.9]];
    k.loft(outline.map(([r,z])=>circle(n,a=>{
        const flute=.22*Math.max(0,Math.sin(Math.PI*(z-1)/8.6))*(z<9.6 ? 1 : 0);
        const q=r-flute*Math.abs(Math.sin(a*7));
        return [q*Math.cos(a),q*Math.sin(a),z];
    })),125,{caps:false});
    k.lathe([[6.2,13.9],[5.6,13.4],[4.5,11.8],[5.4,8.6],[0,5]],125,{sides:28});
    for (const z of [10.35,11.35]) k.lathe([[4.95,z-.18],[5.2,z],[4.95,z+.18]],125,{sides:56});
}

export default {
    name:'Celadon urn',
    surface:()=>['glaze',125],
    build:urn,
};

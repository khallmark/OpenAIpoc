import {circle} from './parts.js';

const turn=2*Math.PI;

// Cobalt painting on white: petals at the foot, a flower in a round frame on
// each side, scrolls between them and a key pattern under the neck.
function painting(a,z) {
    const blue=105, pale=99, white=230;
    if (z<.5 || z>12.7) return 169;
    if (z<.95 || Math.abs(z-3)<.13 || Math.abs(z-7.95)<.13 || Math.abs(z-9.5)<.13) return blue;
    if (z<3) {
        const u=(a*8/turn%1+1)%1*2-1, h=(z-.95)/2.05, w=.86*Math.sqrt(Math.max(0,1-h*h));
        return Math.abs(u)>w ? (h>.9 ? white : blue) : Math.abs(u)>w-.24 ? white : pale;
    }
    if (z<7.95) {
        const u=((a*4/turn%1+1)%1-.5)*2, x=u*3.6, y=(z-5.45)*1.633, r=Math.hypot(x,y), t=Math.atan2(y,x);
        if (r<2.9) {
            if (r>2.45) return blue;
            if (r<.5) return 169;
            const petal=.95+.95*Math.abs(Math.cos(t*2.5));
            return r<petal ? (r>petal-.4 ? blue : pale) : white;
        }
        const curl=Math.sin(x*3.1)+Math.cos(y*2.4+x);
        return curl>1.05 ? blue : curl>.75 ? pale : white;
    }
    if (z<9.6) {
        const u=(a*12/turn%1+1)%1*2-1, y=(z-8.72)*1.633, r=Math.hypot(u*1.2,y);
        return r<.4 || r>.72 && r<.95 ? blue : r<.72 ? pale : white;
    }
    const u=(a*10/turn%1+1)%1*2-1, h=(z-9.6)/3.1;
    return h<.5*(1-Math.abs(u)) ? pale : Math.hypot(u*1.4,(h-.72)*3.4)<.38 ? blue : white;
}
function porcelain(k) {
    const knots=[[3.5,0],[3.6,.5],[3.62,1.3],[3.75,2.4],[4.15,4],[4.55,5.6],[4.86,7],[4.8,7.8],[4.45,8.8],[3.85,9.65],[3.45,10.2],[3.42,11.2],[4,12.2],[4.75,12.9],[4.85,13.2]];
    const radius=z=>{ const i=Math.max(1,knots.findIndex(p=>p[1]>=z)), [r,a]=knots[i-1], [R,b]=knots[i]; return r+(R-r)*(z-a)/(b-a); };
    const n=96, rows=60, rings=Array.from({length:rows+1},(_,i)=>{ const z=13.2*i/rows; return circle(n,a=>[radius(z)*Math.cos(a),radius(z)*Math.sin(a),z]); });
    k.loft(rings,(band,j)=>painting((j+.5)*turn/n,13.2*(band+.5)/rows),{caps:false});
    k.lathe([[4.85,13.2],[4.75,13.38],[4.45,13.3]],169,{sides:36});
    k.lathe([[4.45,13.3],[3.9,12.4],[3.1,11],[3.2,10],[0,7]],230,{sides:36});
}

export default {
    name:'Porcelain vase',
    surface:(key,ink)=>ink===169 ? 'gold' : 'glaze',
    build:porcelain,
};

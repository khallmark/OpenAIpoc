import {upright, deck, hooded, slope, frame, up} from '../machines.js';
import {all, pick} from './surface.js';

// Where each cabinet keeps its side outline, the middle of its side panels,
// the coin door and the control panel, as the vanilla shapes draw them.
const cabinets={
    upright:{draw:upright,x:7.65,edge:234,coin:[[6.5,.6],[6.5,7.8],-3.1],panel:[[7.6,8.9],[4,10.2]],stick:[-4.9,-.1],
        line:[[-7.4,.3],[7,.3],[7,7.7],[8,8.2],[8,9],[4.3,10.4],[3.1,15],[4.9,15.5],[4.9,17.2],[4.2,17.6],[-6.6,17.6],[-7.4,17]],
        buttons:Array.from({length:8},(_,i)=>[-1.9+(i>>1)*2.2,i%2 ? .75 : -.75,.55,[158,230][(i>>1)%2]])},
    deck:{draw:deck,x:10.9,edge:9,panel:[[5.8,9.2],[2.1,10.6]],stick:[-8.6,-.1],
        line:[[-6.2,.3],[5.4,.3],[5.4,8.3],[6.2,8.7],[6.2,9.3],[2.4,10.7],[1.2,15],[6,15.7],[6.5,16.1],[6.5,17],[5.8,17.6],[-5.6,17.6],[-6.2,17.2]],
        buttons:Array.from({length:4},(_,i)=>[7+i%2*2,i>1 ? .85 : -.85,.7,[216,214][i%2]])},
    hooded:{draw:hooded,x:6.5,edge:98,coin:[[6.2,.4],[6.4,7.3],-3.2],panel:[[5.7,8.1],[1.7,9.5]],stick:[-3.5,0],
        line:[[-7.6,.2],[7,.2],[7.2,7.4],[6.4,8.4],[2.4,9.9],[1.2,10.8],[1.2,13.3],[3.4,14],[4,14.6],[4,16.3],[3.4,17],[-6.8,17],[-7.6,16.3]],
        buttons:Array.from({length:6},(_,i)=>[.1+(i>>1)*2,i%2 ? 1 : -1,.68,[6,216,158][i>>1]])},
};

// The vanilla cabinet with rubber T-molding on its side edges, domed
// buttons, a washer under the stick and a framed coin door with a lock.
function cabinet(k,shape) {
    const {draw,x,edge,coin,panel,stick,line,buttons}=cabinets[shape];
    draw(k);
    // The molding runs up the front and over the top; the back stands at the wall.
    for (const s of [-1,1]) k.tube(line.slice(1,-1).map(([y,z])=>[s*x,y,z]),.32,edge,4);
    slope(k,...panel,()=>{
        for (const [a,b,r,ink] of buttons)
            k.lathe([[1.12*r,0],[1.1*r,up(.3)],[.8*r,up(.52)],[0,up(.6)]],ink,{at:[a,b],sides:3});
        k.lathe([[1.2,0],[1.2,.06],[.4,.12]],134,{at:stick,sides:4,phase:.5});
    });
    if (!coin) return;
    const [from,to,y]=coin;
    slope(k,from,to,()=>{
        k.within(([a,b,c])=>[a,b+y,c],()=>frame(k,2.4,1.95,.35,.32,.45,234,2));
        k.lathe([[.28,0],[.28,up(.55)],[0,up(.58)]],234,{at:[0,y-1.1],sides:4,phase:.5});
    });
}

export default {
    name:'Arcade',
    surface:pick({...all('41 52 134 135','matte'),...all('232 234','chrome'),...all('27 39','steel'),
        ...all('8 9 110 98 99 100 101 235','paint')},'plastic'),
    build:(k,shape)=>shape==='hooded' ? k.within(p=>p.map(v=>v*.95),()=>cabinet(k,shape)) : cabinet(k,shape),
};

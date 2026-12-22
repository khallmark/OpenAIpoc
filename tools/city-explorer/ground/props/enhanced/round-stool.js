import {circle, foot, ribs} from './parts.js';
import {all, pick} from './surface.js';

// A buttoned leather stool with a foot rail.
function stool(k) {
    foot(k,3.3,4.3,.72);
    // A rail to rest your feet on.
    const at=(a,r,z)=>[r*Math.cos(a),r*Math.sin(a),z];
    k.tube([...circle(20,a=>at(a,2.7,2.55)),at(0,2.7,2.55)],.26,234,6);
    for (const a of circle(4,a=>a+.4)) k.tube([at(a,.6,2.55),at(a,2.7,2.55)],.2,234,6);
    k.lathe([[0,4],[4.4,4],...ribs(4.85,4.05,4.65,2)],234,{sides:32});
    // One button in the middle and six around it pull the leather down.
    const buttons=[[0,0],...circle(6,a=>[2.7*Math.cos(a),2.7*Math.sin(a)])];
    const top=(x,y)=>{
        const r=Math.hypot(x,y), dip=Math.max(...buttons.map(([u,v])=>Math.exp(-(((x-u)**2+(y-v)**2)/.55))));
        return 5.95-.55*(r/5)**4-.42*dip;
    };
    const rows=[5,4.6,4.1,3.6,3.15,2.7,2.25,1.8,1.35,.9,.45,.01], n=36;
    const rings=rows.map(r=>circle(n,a=>[r*Math.cos(a),r*Math.sin(a),top(r*Math.cos(a),r*Math.sin(a))]));
    for (let i=1;i<rings.length;i++) for (let j=0;j<n;j++) {
        const m=(j+1)%n;
        k.face([rings[i-1][j],rings[i-1][m],rings[i][m],rings[i][j]],[0,0,-50],'top');
    }
    k.lathe([[4.75,4.6],[5.15,4.75],[5.3,5],[5.2,5.25],[5,top(5,0)]],'rim',{sides:36});
    for (const [x,y] of buttons) k.ball([x,y,top(x,y)+.04],[.36,.36,.13],'rim');
}

export default {
    name:'Round stool',
    surface:pick({top:'leather',rim:'leather',...all('231 234 236 238 24 31 239 242','chrome')},'plastic'),
    build:stool,
};

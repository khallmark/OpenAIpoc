// A desk phone: an arched body on a flared foot, with a white handset hung
// under the arch at +y. Two copies carry a framed screen on an arm behind.
import {tip, soft, up} from '../machines.js';

function phone(k,screen) {
    const foot=(w,y,Y,z)=>[[-w,y+1],[-w*.6,y],[w*.6,y],[w,y+1],[w,Y-1],[w*.6,Y],[-w*.6,Y],[-w,Y-1]].map(([a,b])=>[a,b,z]);
    k.loft([foot(4.3,-3.9,4.6,0),foot(4.3,-3.9,4.6,.4),foot(3,-3.6,3.4,.9),foot(2,-3.4,1.4,1.5)],'body');
    // The arch, thinner toward its tip.
    const path=[[-2.4,1.2,1.4],[-2.8,3,1.2],[-2.3,4.7,1.1],[-.8,5.7,1],[1.2,5.9,.9],[2.9,5.5,.75],[3.7,4.9,.55]];
    k.loft(path.map(([y,z,t],i)=>{
        const [a,b]=[path[Math.max(0,i-1)],path[Math.min(path.length-1,i+1)]], dy=b[0]-a[0], dz=(b[1]-a[1])*k.tall, l=Math.hypot(dy,dz), n=[-dz/l*t,dy/l*t], w=2.1-.05*i;
        return [[-w,.6],[-w+.5,1],[w-.5,1],[w,.6],[w,-.6],[w-.5,-1],[-w+.5,-1],[-w,-.6]].map(([x,s])=>[x,y+n[0]*s,z+up(n[1]*s)]);
    }),'body');
    // Handset with belled ends.
    k.tube([[0,1.7,1.5],[0,1.7,1.9],[0,1.5,2.3],[0,1.4,3.2],[0,1.5,4.1],[0,1.7,4.5],[0,1.7,4.9]],[1,1.25,.9,.75,.9,1.25,1],'handset',5);
    k.box([-1.3,-1.6,1.4],[1.3,.1,2.1],'dark');
    if (!screen) return;
    k.tube([[1.8,-3,.8],[2.4,-4.8,1.2],[2.4,-5.8,2.6],[1.4,-5.8,4.2],[0,-5.6,5]],.42,'arm',3);
    tip(k,[-5,6.5],12,()=>{
        soft(k,[-4.1,-.5,-2.7],[4.1,.5,2.7],.3,'frame',{e:.2,n:1});
        k.box([-3.4,.4,-2.25],[3.4,.6,2.25],'screen');
    });
}

export default {
    name:'Arch phone',
    placed:38,
    copies:[
        {cells:{'21F216':[0,0,0]},at:[13.5,14.5],yaw:270,shape:false,look:{body:167}},
        {cells:{'21F217':[0,0,0]},at:[11.5,12.5],yaw:0,shape:false,look:{body:20}},
        {cells:{'21F218':[0,0,0]},at:[13,13],yaw:80,shape:true,look:{body:25,frame:222}},
        {cells:{'21F219':[0,0,0]},at:[11.5,12.5],yaw:0,shape:true,look:{body:170,frame:213}},
    ].map(copy=>({...copy,look:{handset:230,dark:134,arm:28,screen:132,...copy.look}})),
    surface:key=>({arm:'chrome',screen:'glass',dark:'matte'})[key] ?? 'plastic',
    build:phone,
};

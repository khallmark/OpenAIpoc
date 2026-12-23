// Furniture grown from bone: the stands that join into racks, their outer
// pads and horned corners, rails, a stool and a pillar.
import {circle} from './parts.js';
import {bone, skin} from './ufo-parts.js';

const look={bone:21,dark:27,sinew:132,claw:73,vein:218};
const surface=key=>key==='claw' ? 'leather' : key==='vein' ? 'plastic' : 'stone';

// Knobbed legs at the four corners carry a ring of bones. Racks repeat it tile by tile.
function stand(k,{heavy}) {
    const c=8.3, corners=[[c,c],[-c,c],[-c,-c],[c,-c]];
    const feet=heavy ? [2.6,3.2,2.9,3.3] : [2.3,3.6,3,3.1], waists=heavy ? [2.2,2.6,2.1,2.8] : [1.9,1.7,2,2.7];
    corners.forEach(([x,y],i)=>{
        const f=feet[i], w=waists[i];
        k.tube([[x,y,0],[x,y,1],[x,y,3.6],[x,y,7],[x,y,11.4],[x*1.02,y*1.02,14.2],[x*1.03,y*1.03,16],[x*1.02,y*1.02,17]],[f*.6,f,f*.95,w,w,3.2,2.7,1.2],'bone',3);
        const [X,Y]=corners[(i+1)%4], stout=i===(heavy ? 1 : 2) ? 3.7 : 2.6;
        k.tube([[x,y,14.4],[(x+X)/2,(y+Y)/2,i%2 ? 14 : 13.4],[X,Y,14.4]],[2.6,stout,2.6],'bone',3);
    });
}

function rail(k) {
    for (const x of [-9.2,9.2]) {
        k.tube([[x,0,0],[x,0,.8],[x,0,2]],[1.6,2.4,2],'bone',3);
        k.tube([[x,0,1.6],[x,0,5]],1.85,'sinew',3);
        k.tube([[x,0,4.4],[x,0,5.8],[x,0,7.2]],[2.1,2.6,1.4],'bone',3);
    }
    bone(k,[[-9.2,0,5.7,2],[0,0,5.3,1.6],[9.2,0,5.7,2]],'bone',{round:false});
}

// A padded plate that leans on the rack, facing +x. A groove parts its foot roll from the back.
const side=[[5,0],[9.6,0],[10.6,1.3],[9.9,2.8],[8.1,3.5],[8.3,4.5],[7.4,7],[5.6,8.9],[3.6,9.2],[2.6,8],[3.4,4]];
function pad(k) {
    const rows=[[-1,.72],[-.93,.95],[-.5,1.07],[0,.95],[.5,1.07],[.93,.95],[1,.72]];
    skin(k,rows.map(([t,swell])=>side.map(([x,z])=>[4.5+(x-4.5)*swell,t*(9.6-z*.16),4+(z-4)*(Math.abs(t)===1 ? .84 : 1)])),
        (band,j)=>j===4 ? 'dark' : 'bone');
}

// The skirt that closes a corner of the rack, with three horns. It fans out from (-12,-12).
const spread=a=>21.2+3*Math.sin(2*a);
const skirt=[[1,0],[1.01,1.1],[.9,3],[.74,6],[.62,8.6]];
const on=(a,z,lift=0)=>{
    const i=Math.max(1,skirt.findIndex(p=>p[1]>=z)), [[r,h],[R,H]]=[skirt[i-1],skirt[i]];
    const d=spread(a)*(r+(R-r)*(z-h)/(H-h))+lift;
    return [-12+d*Math.cos(a),-12+d*Math.sin(a),z];
};
function corner(k) {
    const horns=[.34,.785,1.23], stations=[.04,.18,.34,.46,.56,.67,.785,.9,1.01,1.11,1.23,1.39,1.53];
    skin(k,stations.map((a,i)=>{
        const rise=horns.includes(a) ? 1 : .8, thin=i%12 ? 1 : .94;
        const ring=skirt.map(([r,z])=>[r*thin,z*rise]);
        return [...ring,[.42,7.6*rise],[.5,0]].map(([r,z])=>[-12+spread(a)*r*Math.cos(a),-12+spread(a)*r*Math.sin(a),z]);
    }),()=>'bone');
    for (const [i,a] of horns.entries()) {
        const p=(r,z,turn=0)=>[-12+r*Math.cos(a+turn),-12+r*Math.sin(a+turn),z];
        // The middle horn stands nearest the rack.
        const bend=[-.1,0,.1][i], out=i===1 ? 0 : 3.4;
        bone(k,[[...p(14.6+out*.5,5.4),3],[...p(11.8+out,9),2.5],[...p(9.6+out,12.2),1.8]],'bone',{sides:4,round:false});
        k.tube([p(9.7+out,12),p(8.7+out,14,bend),p(9+out,16,bend*2),p(11+out,17.4,bend*3)],[1.85,1.3,.8,.2],'claw',3);
        // Blood vessels run down from each horn and fork over the skirt.
        const [z,fork]=[[7.2,.13],[7.6,-.12],[7.2,-.15]][i];
        k.tube([on(a,z,.15),on(a+fork*.3,5,.12),on(a+fork*.2,3,.12)],.3,'vein',2);
        for (const s of [1,-.8]) k.tube([on(a+fork*.2,3,.12),on(a+fork*s,1.8,.12),on(a+fork*s*1.5,.6,.12)],.27,'vein',2);
    }
}

function stool(k) {
    const spokes=(turn,r,make)=>circle(4,a=>make(r*Math.cos(a+turn),r*Math.sin(a+turn)));
    spokes(Math.PI/4,1,(x,y)=>bone(k,[[0,0,2.6,1.6],[x*6,y*6,1.7,1.6],[x*12.4,y*12.4,1.15,1.8]],'bone',{round:true}));
    spokes(0,1,(x,y)=>bone(k,[[0,0,9.6,2],[x*5,y*5,10,1.8],[x*9.6,y*9.6,10.6,1.9]],'bone'));
    k.tube([[0,0,2],[0,0,6],[0,0,9.8]],[2.4,1.8,2.2],'sinew',4);
}

// Two floors high. Each ring gives its height, center and half widths.
const pillarRings=[[0,.6,.6,6.4,6],[1.6,.8,.8,6.2,5.8],[4.5,.6,.6,4.9,4.6],[9,.2,.2,4.6,4.4],[13,.8,-.6,5,4.8],[16.5,1.4,-1,5.2,5],[19.5,1.2,-.8,6.4,6.2],
    [23,.3,0,9,8.6],[26.5,0,.2,9.6,9.2],[29.4,.6,0,8.4,8],[31.4,1.2,-.6,7.2,6.8],[33.6,1.4,-1,7,6.6],[36,1.2,-.8,4.8,4.6],[37.4,1.2,-.8,1.8,1.8]];
function pillar(k) {
    k.loft(pillarRings.map(([z,x,y,a,b])=>circle(14,u=>{
        const r=1+.07*Math.sin(3*u+z*.35);
        return [x+a*r*Math.cos(u),y+b*r*Math.sin(u),z];
    })),'bone');
    for (const [a,reach,r] of [[2.3,10.4,2.4],[.8,10,2.2],[-.9,10.2,2.4],[3.9,9.6,2.1]]) {
        const [x,y]=[Math.cos(a),Math.sin(a)];
        bone(k,[[x*3,y*3,8,1.6],[x*5.4,y*5.4,4,r],[x*reach*.8,y*reach*.8,1.5,r*.8],[x*reach,y*reach,.5,.7]],'bone',{sides:3,steps:2});
    }
}

const same=(tags,rest)=>tags.map(tag=>({cells:{[tag]:[0,0,0]},...rest}));
const turned=tags=>tags.map((tag,i)=>({cells:{[tag]:[0,0,0]},yaw:i*90}));

export default [
    {name:'Bone stand',placed:306,look,surface,soft:true,build:stand,copies:[
        ...same(['51F189','52F189'],{shape:{heavy:false}}),...same(['52F188','53F190','57F155'],{shape:{heavy:true}})]},
    {name:'Bone rail',placed:57,look,surface,soft:true,build:rail,copies:[
        {cells:{'51F179':[0,0,0]},at:[12,2.8]},{cells:{'51F178':[0,0,0]},at:[2.8,12],yaw:90}]},
    // Each list turns from +x to +y, -x and -y.
    {name:'Bone rack pad',placed:120,look,surface,soft:true,build:pad,copies:turned(['54F189','54F187','54F186','54F188'])},
    {name:'Horned rack corner',placed:29,look,surface,soft:true,build:corner,copies:turned(['54F183','54F182','54F185','54F184'])},
    {name:'Bone stool',placed:8,look,surface,soft:true,build:stool,copies:same(['56F167'])},
    {name:'Bone pillar',placed:4,look,surface,soft:true,build:pillar,copies:[{cells:{'58F174':[0,0,0],'58F173':[0,0,1]}}]},
];

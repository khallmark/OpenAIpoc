// Washbasins in tile colors that have no vanilla shape. They are the finished
// washbasin. Worn ones have lost their soap globe, and some have a towel.
import washbasin, {vanity, mixer, soapGlobe} from './washbasin.js';
import {lean} from './bath-kit.js';

// A towel over a chrome rail on the front tiles, with a paler stripe woven in.
function towel(k) {
    const Y=8.35, X=4.9, wave=x=>.13*Math.sin(x*1.9), n=6;
    const rows=[[1.1,.5],[2.4,.42],[3.9,.4],[5.6,.42],[5.95,.2]], at=(i,[z,out])=>{
        const x=-X+2*X*i/n;
        return [x,Y+out+wave(x)*(6-z)/5,z];
    };
    for (let r=1;r<rows.length;r++) for (let i=0;i<n;i++)
        k.face([at(i,rows[r-1]),at(i+1,rows[r-1]),at(i+1,rows[r]),at(i,rows[r])],[at(i,rows[r])[0],0,4],r===2 ? 'stripe' : 'towel');
    for (const s of [0,n]) k.face([...rows.map(r=>at(s,r)),[at(s,rows[0])[0],Y-.1,5.95],[at(s,rows[0])[0],Y-.1,1.1]],[0,Y,4],'towel');
    k.tube([[-X-.9,Y+.1,5.7],[X+.9,Y+.1,5.7]],.15,'chrome',5);
}

function basin(whole,shape) {
    const k=lean(whole,{round:8});
    vanity(k,{light:true});
    mixer(k);
    if (!shape?.worn) soapGlobe(k);
    if (shape?.towel) towel(k);
}

const ahead={at:[12,8]}, side={at:[8,12],yaw:270}, worn={worn:true}, towelled={towel:true};
const copy=(tag,pose,look,shape)=>({cells:{[tag]:[0,0,0]},...pose,look,shape});
const white={tile:230,grout:236,counter:230,basin:97,chrome:234,soap:246};
const sewer={tile:122,grout:58,counter:173,basin:236,chrome:234};
const flyer={tile:95,grout:94,counter:18,basin:230,chrome:234,soap:172,towel:216,stripe:218};
const slum={tile:94,grout:92,counter:145,basin:238,chrome:221}, scrap={tile:19,grout:173,counter:173,basin:235,chrome:234};

export default {
    name:'Tiled basin',
    placed:143,
    copies:[
        copy('12F60',ahead,white),
        copy('19F58',ahead,sewer,worn), copy('19F59',side,sewer,worn),
        copy('21F22',side,{tile:120,grout:20,counter:120,basin:16,chrome:234,soap:114,towel:163,stripe:85},towelled),
        copy('22F58',ahead,flyer,towelled), copy('22F59',side,flyer,towelled),
        copy('27F29',side,{tile:233,grout:24,counter:99,basin:230,chrome:234,soap:95}),
        copy('28F92',ahead,slum,worn), copy('28F93',side,slum,worn),
        copy('33F110',ahead,scrap,worn), copy('33F111',side,scrap,worn),
        copy('35F15',side,{tile:95,grout:20,counter:18,basin:230,chrome:234,soap:114,towel:163,stripe:78},towelled),
    ],
    surface:(key,ink)=>key==='towel' || key==='stripe' ? 'fabric' : washbasin.surface(key,ink),
    build:basin,
};

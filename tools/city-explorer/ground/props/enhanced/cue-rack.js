// Four billiard cues in a wall rack. The back stands against the wall.
import {block} from './gym-parts.js';

function rack(k) {
    block(k,[-5,-1.5,.8],[5,-1,17],'back');
    block(k,[-5.8,-1.5,0],[5.8,1.7,.7],'shelf');
    block(k,[-5.8,1.2,.7],[5.8,1.7,1.5],'shelf');
    block(k,[-5.4,-1.5,16.4],[5.4,1,17.3],'rail');
    block(k,[-5.2,-1,9.3],[5.2,.7,10.1],'band');
    for (let i=0;i<4;i++) {
        const x=-3.9+i*2.6;
        k.tube([[x,.1,.7],[x,.1,6.2]],[.95,.75],'butt',4);
        k.tube([[x,.1,6.2],[x,.1,17.4]],[.75,.45],'shaft',4);
        k.tube([[x,.1,17.4],[x,.1,17.75]],.42,'tip',3);
    }
}

export default {
    name:'Cue rack',
    placed:38,
    copies:[{cells:{'05F154':[0,0,0]},at:[12,2.6]},{cells:{'10F204':[0,0,0]},at:[12,2.6]},{cells:{'05F155':[0,0,0]},at:[2.6,13],yaw:270}],
    look:{back:183,shelf:179,rail:179,band:116,butt:173,shaft:170,tip:99},
    surface:key=>key==='tip' ? 'matte' : 'wood',
    build:rack,
};

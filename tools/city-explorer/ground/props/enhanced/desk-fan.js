// The head of the pedestal fan on a short stem and a square base, blowing
// toward +y.
import {soft, tip} from '../machines.js';
import pedestalFan, {fanHead} from './pedestal-fan.js';

function deskFan(k) {
    soft(k,[-3.4,-3.4,0],[3.4,3.4,1.3],.6,'metal',{e:.35,n:1});
    k.lathe([[1.1,1.3],[.9,1.55],[.45,1.8],[.45,5.8]],134,{sides:3});
    k.box([-.55,-.7,5.5],[.55,.55,6.6],134);
    tip(k,[0,7.4],9,()=>fanHead(k,{ribs:10,struts:4,arc:10}));
}

export default {
    name:'Desk fan',
    placed:30,
    copies:[
        {cells:{'21F201':[0,0,0]},at:[14.5,17.5],yaw:270},
        {cells:{'21F202':[0,0,0]},at:[16,14],yaw:0},
        {cells:{'21F203':[0,0,0]},at:[13,13],yaw:225},
        {cells:{'21F204':[0,0,0]},at:[14.5,13.5],yaw:85},
    ],
    look:{metal:120,blade:93,badge:216},
    surface:pedestalFan.surface,
    build:deskFan,
};

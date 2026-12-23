// The shops' display tables: a paneled plinth, black or blue, low or tall, with
// goods on top. The sprites paint each good a few pixels wide, so the goods come
// from one shared set in shop-goods.js, matched by outline and color.
import {goods, goodsSurface} from './shop-goods.js';
import {relief} from './parts.js';

const low=5.3, tall=10.5;

// The sides are recessed panels in a raised frame under a thin polished top.
function plinth(k,[x,y,X,Y],h) {
    k.prism([[x+.5,y+.5],[X-.5,y+.5],[X-.5,Y-.5],[x+.5,Y-.5]],'z',0,.6,'foot');
    k.face([[x+.1,y+.1,h-.5],[X-.1,y+.1,h-.5],[X-.1,Y-.1,h-.5],[x+.1,Y-.1,h-.5]],[0,0,h],'body');
    const w=X-x, d=Y-y, cx=(x+X)/2, cy=(y+Y)/2;
    for (const [yaw,W,D] of [[0,w,d],[90,d,w],[180,w,d],[270,d,w]]) k.at([cx,cy],yaw,()=>{
        const a=W/2-.25, b=D/2-.25, wall=(i,I,z,Z,o,ink)=>k.face([[i,b+o,z],[I,b+o,z],[I,b+o,Z],[i,b+o,Z]],[0,0,h/2],ink);
        // The frame of the wall round a sunk molding.
        const m=1.5, z=.6, Z=h-.5, n=m/k.tall;
        wall(-a,a,z,z+n,0,'body'); wall(-a,a,Z-n,Z,0,'body');
        wall(-a,m-a,z+n,Z-n,0,'body'); wall(a-m,a,z+n,Z-n,0,'body');
        relief(k,[m-a,z+n],[a-m,Z-n],[[0,b],[.5,b+.3],[.95,b-.25]],'frame');
        k.face([[m-a+.95,b-.2,z+n+.6],[a-m-.95,b-.2,z+n+.6],[a-m-.95,b-.2,Z-n-.6],[m-a+.95,b-.2,Z-n-.6]],[0,0,h/2],'panel');
    });
    const ring=(e,q)=>[[x+e,y+e,q],[X-e,y+e,q],[X-e,Y-e,q],[x+e,Y-e,q]];
    k.loft([ring(.1,h-.55),ring(0,h-.4),ring(0,h-.12),ring(.25,h)],band=>band ? 'edge' : 'body',{caps:false});
    k.face(ring(.25,h),[0,0,0],'top');
}

// Each good is [name, x, y, scale, turn, settings], in map units on the cell.
function table(k,{size,h,stock}) {
    plinth(k,size.map(v=>v-12),h);
    for (const [name,x,y,s=1,yaw=0,set={}] of stock)
        k.at([x-12,y-12,h],yaw,()=>k.within(p=>p.map(q=>q*s),()=>goods[name](k,set)));
}

const full=[.1,.1,23.9,23.9], half=[.1,9,23.9,23.9], corner=[.1,10.4,13.6,23.9], side=[9.6,.1,23.9,23.9];
const black={body:70,frame:37,panel:135,edge:122,top:123,foot:244}, blue={body:100,frame:30,panel:199,edge:110,top:199,foot:207};
const at=(tag,look,size,h,...stock)=>({cells:{[tag]:[0,0,0]},look,shape:{size,h,stock}});
const jade={dress:225,body:230}, rosy={dress:219,body:120}, plain={dress:231,body:230};

export default {
    name:'Shop display table',
    placed:255,
    copies:[
        at('12F111',black,corner,low,
            ['vase',2.6,17.1,1.25,0,{ink:140,band:173,flare:0.9}], ['giftBox',5.6,21.1,0.75,0,{body:234,lid:231}], ['vase',7.9,15.3,1,0,{ink:105,band:230}],
            ['casket',11.2,20.8,0.72,-90], ['canister',11.2,14.4]),
        at('12F112',black,half,low,
            ['urn',5,16.2,0.62,0,{ink:105,lip:98}], ['bird',8.6,22.2,0.95,-45], ['bush',12.4,15.8,0.95], ['figure',15.1,22.4,0.85,-45],
            ['figure',18.8,22.3,0.95,-45,{dress:219,body:120}], ['china',19.6,16.6,0.6,-45,{part:'cup'}], ['figure',22,17.6,0.85,-45],
            ['bottle',22.8,22.8,0.8,0,{ink:225,cap:230}]),
        at('12F113',black,corner,tall,
            ['player',8.5,18.8,0.68]),
        at('12F114',black,half,tall,
            ['casket',8,18,1.12], ['bottle',5.8,22.6,1.05], ['bottle',9.6,22.6,1.1,0,{cap:231}], ['bottle',16.1,22.6,1.05,0,{cap:234}],
            ['giftBox',18.4,18,1,0,{w:5,d:3.2,h:2.5,body:176,lid:203}], ['bottle',18.6,22.2,1.15,0,{ink:199}], ['bottle',22.5,22.5,1.25,0,{ink:187,cap:230}]),
        at('12F115',black,full,low,
            ['totem',4.1,13.1], ['candle',7.5,11,0.85,0,{h:6.5,wax:249,holder:169,r:0.7}], ['beast',10.8,21.4,1.05,20],
            ['canister',10.6,6.6,0.8,0,{h:6,body:230,metal:233}], ['china',4.6,21.8,0.95,-45,{part:'pot'}], ['casket',20.1,18.9,1.25,-90,{lining:165,gems:false}],
            ['giftBox',20.3,11.6], ['beast',15.8,5.4,0.75,0,{ink:169}], ['totem',20.7,3.7,0.95,0,{ink:159,dark:243}]),
        at('12F116',black,full,tall,
            ['vase',3.9,20.6,1.45,0,{ink:199,band:172,h:4.6}], ['vase',8,20.3,1.35,0,{ink:14,band:118,h:4.4}], ['giftBox',7,4.9,1,0,{h:4.6,body:94,lid:199}],
            ['giftBox',6.6,10.7,0.95,0,{h:3.8,body:213,lid:98}], ['giftBox',12.9,5.6,0.95,0,{h:5.6,body:171,lid:120}],
            ['giftBox',13.2,11.1,0.95,0,{h:3.2,body:94,lid:102}], ['figure',10.7,17.3,1.05,-45,{dress:225,body:230}], ['bird',18.2,21.8,1.15,-45],
            ['conifer',20.9,15.9,0.62,0,{leaf:152,pot:230}], ['giftBox',19.8,6.3,1.15]),
        at('12F117',black,side,low,
            ['bush',14.4,20,1.05], ['rods',20.8,21.2,0.6], ['beast',20.8,16.4,0.85,-30,{ink:152}], ['bird',14.8,10.4,0.95,-45],
            ['china',21.5,10.9,0.95,-45,{part:'pot'}], ['figure',16.8,6,0.85,-45,{dress:225,body:230}], ['figure',21.1,3.6,1.05,-45],
            ['figure',22.2,5.3,0.75,-45]),
        at('12F118',black,side,tall,
            ['figure',15.2,4.8,1.6,-45,{dress:199}], ['candle',22.2,8.7,0.91,0,{h:8,holder:239}], ['candle',22.3,3.7,0.8,0,{h:8,wax:231,holder:236,r:0.7}],
            ['vase',14.1,19.1,1.25,0,{ink:225,h:5}], ['figure',13.6,13.2,1.2,-45], ['figure',20.6,14.6,1.25,-45,{dress:98}], ['rods',21.9,21.3,1.05],
            ['china',22,18,0.8,-45,{part:'jug'}], ['figure',18,21.6,0.8,-45,{dress:231,body:230}]),
        at('12F147',blue,full,low,
            ['china',5,20.6,0.95,-45,{part:'pot'}], ['casket',10.4,20.7,1.05], ['casket',9.4,11,1.25,0,{wood:84,lining:107,gems:false}],
            ['giftBox',20.1,20.1,1.05,0,{h:4.6}], ['canister',21.7,11.2,0.92], ['bottle',22.3,6.9,1,0,{ink:243,cap:14}]),
        at('12F148',blue,[.1,11,13.4,23.9],low,
            ['bust',7.9,18.4,0.53,-45]),
        at('12F149',blue,half,low+.2,
            ['china',4.8,22.1,0.8,-45,{part:'cup'}], ['china',1.6,19.2,1,-45,{part:'tulip'}], ['china',5.6,18.4,0.95,-45], ['china',10.8,21.7,1,-45,{part:'pot'}],
            ['china',10.7,15.3,0.8,-45,{part:'jug'}], ['china',17.3,21.5,0.95,-45,{part:'pot'}], ['china',17.9,12.1,1.05,-45,{part:'tulip'}],
            ['china',21.5,20.6,1.1,-45,{part:'cup'}]),
        at('12F150',blue,[.1,11,13.4,23.9],tall,
            ['chest',8.9,20.2,0.96], ['figure',3.6,22.2,1.05,-45,{dress:225,body:230}]),
        at('12F151',blue,half,tall,
            ['drum',7.7,21,0.92], ['column',15.7,21.7], ['skull',21.3,21.3,1.05,-45], ['trumpeter',19,13.6,0.88,-75]),
        at('12F152',blue,full,low,
            ['urn',8.8,16.7,1.25,0,{h:8.4}], ['urn',5.7,21.2,0.62], ['urn',12.2,21.8,0.62], ['urn',6.4,4,1,0,{h:7.6}],
            ['urn',20.7,7.2,1.02,0,{ink:99,lip:120,h:9.4}], ['totem',17,21,1.05,0,{ink:249}], ['vase',16,16.2,1.5,0,{ink:230,band:200}],
            ['vase',17.6,11.8,1.45,0,{ink:231,band:169}], ['vase',21.7,21.2,1.05,0,{ink:199,band:169}], ['vase',21.6,16.1,1.15,0,{ink:230,band:105}],
            ['vase',21.9,13,0.95,0,{ink:243,band:230}]),
        at('12F153',blue,full,tall,
            ['candle',6.8,22.3,0.81,0,{h:9}], ['candle',12,19.4,0.69,0,{h:10.6,r:1.45,wax:161,holder:239,ribs:true}], ['figure',9.9,8.9,1.72,-45,{dress:232}],
            ['skull',10.5,21.9,0.75,-45], ['candle',15.4,17.9,0.85,0,{h:7}], ['bottle',16.3,21.7,1,0,{ink:224,cap:230}], ['rods',10.9,2.3,0.82],
            ['figure',21.4,5.2,1.25,-45,{dress:98}], ['casket',20.5,13.1,1.12,-90,{lining:89}], ['bird',21.8,21.8,1.25,-45,{back:14,front:249}]),
        at('12F154',blue,side,low,
            ['conifer',16.6,21.5,0.95], ['conifer',13.6,11.6,1.05,0,{leaf:128}], ['conifer',15,5,1.02,0,{h:9.4}], ['conifer',21.4,8.4,0.92,0,{leaf:155,p:2}],
            ['bush',20.7,20.2,1.05], ['bush',20.5,13.5,1.1,0,{shade:151}]),
    ],
    surface:key=>({body:'plastic',frame:'steel',panel:'plastic',edge:'glaze',top:'glaze',foot:'matte'})[key] ?? goodsSurface(key),
    build:table,
};

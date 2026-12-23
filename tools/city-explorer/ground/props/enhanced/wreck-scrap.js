// Burnt scrap from fires and crashes: torn plates, ash and scorched metal. Every
// lump is [left, top, right, bottom, color, shape] in the pixels of its sprite. Nothing
// is added behind what the sprite shows.
import {traced} from './wreck-chunks.js';

const spike=.16;
const heaps={
    mast:[[11,29,15,46,'soot',spike],[8,42,16,52,'ash'],[17,43,32,57,'dust',.55],[14,49,23,58,'ember'],[29,38,41,55,'soot'],[30,37,37,50,'ash',.5]],
    knot:[[28,30,36,46,'ember',.5],[21,36,30,50,'ash'],[27,39,36,49,'soot','x'],[37,39,45,49,'ash'],[24,44,37,55,'dust'],[18,50,21,53,'soot']],
    dome:[[7,31,22,52,'ash',.55],[3,42,12,51,'dust'],[20,31,26,50,'soot','y'],[23,42,33,51,'ash'],[34,43,40,49,'ember'],[17,48,25,56,'dust']],
    crag:[[14,27,28,47,'ash','x'],[22,25,29,36,'ember','y'],[26,28,32,45,'soot','x'],[8,39,18,51,'dust'],[3,44,10,51,'ash'],[30,40,34,43,'dust'],[16,49,20,53,'soot']],
    cone:[[9,24,21,48,'ash',.5],[15,32,28,51,'dust',.65],[2,39,12,50,'ember'],[7,40,19,51,'soot'],[20,39,30,51,'soot'],[10,49,14,53,'soot'],[27,45,32,49,'dust']],
    horn:[[5,24,14,46,'ash',.4],[3,34,13,47,'ember','y'],[5,40,18,53,'dust'],[13,41,27,57,'ash'],[21,44,28,58,'soot','x'],[30,51,33,54,'dust']],
    ember:[[18,41,30,57,'ember',.6],[14,49,33,59,'ember',.55],[35,41,46,53,'soot'],[27,47,38,55,'soot'],[10,50,14,54,'ember']],
    nail:[[24,29,28,47,'soot',spike],[20,41,28,52,'ash',.5],[17,45,26,54,'ember'],[26,41,38,55,'ember'],[36,41,44,50,'ash'],[16,46,19,49,'dust']],
    sail:[[27,23,40,46,'ash',.75],[21,32,36,48,'dust',.8],[34,24,40,42,'soot','y'],[33,39,47,52,'ember',.8],[24,45,32,53,'ash'],[16,46,19,49,'dust']],
    teeth:[[11,30,19,47,'ash','y'],[19,30,29,43,'soot',.8],[29,25,41,46,'ash',.7],[24,39,39,55,'dust',.75],[31,37,40,49,'soot','x'],[38,38,47,48,'ember'],[17,43,22,48,'soot']],
    pyre:[[31,28,44,52,'ash',.7],[11,33,18,47,'soot','x'],[17,33,25,48,'ember',.6],[22,34,32,47,'soot'],[15,44,28,56,'ember'],[25,41,35,55,'dust'],[3,43,11,49,'ash'],[8,46,15,51,'ember'],[22,54,27,58,'dust']],
    blade:[[21,23,31,47,'char',.45],[6,36,18,50,'ash','y'],[16,42,32,57,'ember'],[29,37,39,55,'soot',.5],[37,43,43,52,'char'],[2,45,8,50,'dust']],
    bank:[[20,23,33,43,'ash',.65],[8,38,24,55,'dust'],[16,38,31,49,'soot'],[26,39,37,50,'ember','x'],[31,43,41,54,'ember'],[2,45,6,49,'dust'],[24,53,29,58,'ash']],
    stack:[[19,22,28,46,'ash',.7],[31,32,43,50,'ash',.6],[36,37,43,49,'ember','y'],[11,34,17,50,'soot','x'],[3,44,12,51,'dust'],[20,40,36,58,'dust',.55]],
    arch:[[17,25,29,44,'ash',.75],[28,33,38,50,'dust','y'],[8,38,17,46,'ember'],[18,37,28,46,'soot',.8],[21,41,30,54,'soot'],[12,46,16,51,'dust']],
    shards:[[5,30,17,48,'ash',.7],[2,39,18,54,'ember',.75],[15,40,23,48,'soot'],[23,32,32,50,'dust','x'],[31,42,37,52,'soot','y'],[18,46,29,58,'ash',.8]],
};

// Each color is broken up by a second one.
const mixed={ash:['ash','dust'],dust:['dust','soot'],soot:['soot','ash'],char:['char','ash'],ember:['ember','soot']};
const slums={ash:50,dust:58,soot:77,char:119,ember:117}, scorched={...slums,char:182,ember:89}, base={ash:46,dust:73,soot:243,char:64,ember:177};
const copy=(tag,shape,look)=>({cells:{[tag]:[0,0,0]},shape,look});

export default {
    name:'Burnt scrap',
    placed:278,
    copies:[
        copy('28F223','mast',slums),copy('28F224','knot',slums),copy('28F225','dome',slums),copy('28F226','crag',slums),copy('28F227','cone',slums),
        copy('28F228','horn',slums),copy('28F229','ember',scorched),copy('28F230','nail',scorched),copy('28F231','sail',scorched),copy('28F232','teeth',scorched),
        copy('37F213','teeth',base),copy('37F214','pyre',base),copy('37F215','blade',base),copy('37F216','bank',base),copy('37F217','stack',base),
        copy('37F218','arch',base),copy('37F219','mast',base),copy('37F220','knot',base),copy('37F221','dome',base),copy('37F222','crag',base),
        copy('37F223','cone',base),copy('37F224','horn',base),copy('37F225','shards',base),
        copy('06F193','pyre',{ash:241,dust:129,soot:78,char:182,ember:91}),copy('06F195','nail',{ash:118,dust:73,soot:78,char:182,ember:182}),
        copy('08F5','arch',{ash:240,dust:58,soot:243,char:181,ember:177}),copy('08F9','ember',{ash:240,dust:180,soot:243,char:181,ember:177}),
        copy('08F10','nail',{ash:58,dust:73,soot:243,char:182,ember:181}),copy('58F93','stack',{ash:73,dust:65,soot:135,char:182,ember:181}),
    ],
    surface:()=>'matte',
    build:(k,name)=>heaps[name].forEach(([a,b,c,d,ink,shape],i)=>
        traced(k,[a,b,c,d],mixed[ink],{seed:i+name.length*3.7,shape,sides:c-a<5 ? 4 : 6,loose:c-a>8 ? 3 : 0,slabs:shape===spike || c-a<8 ? 0 : c-a>11 ? 4 : 2})),
};

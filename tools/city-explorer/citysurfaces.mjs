// What the City's pictures and shapes are made of. bake.mjs turns this into the
// numbers that Enhanced reads, and audit/surfaces.mjs reports what is missing.
import {names} from './ground/surfaces.js';

// Shapes are painted in plain inks, and every ramp of the palette stands for one
// material there. The same ramps also mark glass and trim inside a picture.
const inks={
    glass:'6-11 124-135 224-229', steel:'20-27', gold:'65-75', paint:'1-5 12-15 16-19 28-40 64 88-99 148-159 172-183 196-223 230-239 245-255',
    stone:'76-87 112-123 136-147 184-195', foliage:'41-51 160-171', matte:'52-63 100-111 240-244'
};
// Pictures of the first street, by CITY number. The first name covers what is
// left over after the inks listed behind it. Anything else is still a guess.
const trim='6-11:glass 124-135:glass 224-229:glass';
const pictures={
    // Old blocks, burnt-out and lived in, and the arched halls.
    [`stone ${trim}`]:'1 197-210 356 waste',
    // The people tubes' towers, white on top, and the vents of the ring wall.
    [`paint 65-75:gold 76-87:stone 136-147:stone ${trim}`]:'90',
    'steel 28-39:paint 178-183:paint 76-87:stone 136-147:stone':'132-133',
    // Roads and pavements, with painted lines.
    'stone 139:paint 73:paint':'14-15 20-21 28-29 street',
    'stone 16-27:steel 139-140:paint':'354-355',
    // The orange block with its green trim and tall windows.
    [`paint 76-87:stone 145-147:stone ${trim}`]:'140-141 143 145 148-149 153-154 158 160 162',
    // Lawns and slopes over bare soil.
    'foliage 75-87:stone 98-123:stone 143-147:stone':'2-12 60-61 171 plants',
    // Shafts sunk into the pavement.
    'stone 16-27:steel':'13',
    'stone 168-171:foliage':'177'
};

const span=text=>text.split(' ').flatMap(run=>{
    const [from,to=from]=run.split('-');
    return isNaN(from) ? [run] : Array.from({length:to-from+1},(_,i)=>Number(from)+i);
});
const number=name=>{
    const n=names.indexOf(name);
    if (n<1) throw Error(`Unknown material ${name}`);
    return n;
};
const byInk=new Map(Object.entries(inks).flatMap(([name,list])=>span(list).map(ink=>[ink,number(name)])));
export const cityPictures=new Map(Object.entries(pictures).flatMap(([text,list])=>{
    const [first,...rest]=text.split(' ');
    const picture={main:number(first),inks:new Map(rest.map(rule=>rule.split(':')).flatMap(([run,name])=>span(run).map(ink=>[ink,number(name)])))};
    return span(list).map(name=>[name,picture]);
}));
// Metal and glass make their own highlights, so Enhanced lays their plain ink
// without the pattern that stands for one.
const even=new Set(['glass','steel','gold','chrome'].map(number));

// The material number of a texel, and whether it should be the plain ink.
export function cityMaterial({picture,plain},ink) {
    if (picture!=null) {
        const found=cityPictures.get(picture);
        return {number:found ? found.inks.get(ink) ?? found.main : 0,even:false};
    }
    const n=byInk.get(plain ?? ink) ?? 0;
    return {number:n,even:plain!=null && even.has(n)};
}

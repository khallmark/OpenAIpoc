// Reads the City rules of materials/. bake.mjs turns them into the numbers that
// Enhanced reads, and audit/surfaces.mjs reports what is missing.
import {gather, number, once} from './materials/index.js';

const span=text=>text.split(' ').flatMap(run=>{
    const [from,to=from]=run.split('-');
    return isNaN(from) ? [run] : Array.from({length:to-from+1},(_,i)=>Number(from)+i);
});
const byInk=once(gather('inks').flatMap(([name,list])=>span(list).map(ink=>[ink,number(name)])));
export const cityPictures=once(gather('city').flatMap(([text,list])=>{
    const [first,...rest]=text.split(' ');
    const picture={main:number(first),inks:new Map(rest.map(rule=>rule.split(':')).flatMap(([run,name])=>span(run).map(ink=>[ink,number(name)])))};
    return span(list).map(name=>[name,picture]);
}));
// Gold, chrome and glass make their own highlights, so Enhanced lays their plain ink
// without the pattern that stands for one. Steel keeps its mottling.
const even=new Set(['glass','gold','chrome'].map(number));

// The material number of a texel, and whether it should be the plain ink.
export function cityMaterial({picture,plain},ink) {
    if (picture!=null) {
        const found=cityPictures.get(picture);
        return {number:found ? found.inks.get(ink) ?? found.main : 0,even:false};
    }
    const n=byInk.get(plain ?? ink) ?? 0;
    return {number:n,even:plain!=null && even.has(n)};
}

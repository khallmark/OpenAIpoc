// Re-open one captured spot for a closer look.
//   node audit/view.mjs 02POLICE 13 out.jpg floor=1 yaw=135 at=8,8 span=6 mode=mesh pick=600,400
//   node audit/view.mjs 02POLICE tile:02F73 out.jpg
//   node audit/view.mjs 02POLICE model:02F73 out.jpg     the whole object, model:TAG@2 for the second
//   node audit/view.mjs city 3 out.jpg at=52,41 z=40 yaw=225 span=10 mode=mesh
// "at" is a tile, "span" the width in tiles, "pick" a pixel to identify.
// look=plain leaves out the library models, which the ground shows otherwise.
// Ground modes: model, mesh, classic. City modes: upscale, mesh, sprites.
import {resolve, dirname, basename} from 'node:path';
import {serve, launch, lookOf} from './browser.mjs';
import {modelled} from './plan.mjs';

const [id, key, file, ...rest] = process.argv.slice(2);
if (!file) throw Error('Usage: node audit/view.mjs TILESET MAP | TILESET tile:TAG | TILESET model:TAG | city NUMBER, then OUTPUT.jpg [floor= z= yaw= pitch= at=x,y span= mode= solo=1 pick=x,y look=plain]');
const options = Object.fromEntries(rest.map(s => {
    const [name, value] = s.split('=');
    return [name, value.includes(',') ? value.split(',').map(Number) : name === 'mode' || name === 'look' ? value : Number(value)];
}));
const {look, ...spot} = options;
if (look && id === 'city') throw Error('A city has one look.');
// Checked before a browser starts.
const address = `/audit/?look=${lookOf(look)}`;
const target = resolve(file), name = JSON.stringify(basename(target)), server = await serve(dirname(target));
let page;
// The most placed object that a tag is part of comes first.
function whole(wanted) {
    const [tag, n=1] = wanted.split('@'), found = modelled(id).filter(m => m.tags.includes(tag)).sort((a, b) => b.count-a.count);
    if (!found[n-1]) throw Error(`${id} has ${found.length || 'no'} library model${found.length === 1 ? '' : 's'} for ${tag}`);
    return found[n-1];
}
try {
    page = await launch(id === 'city' ? {width: 1200, height: 850} : {});
    let result;
    if (id === 'city') {
        await page.city(server.url, Number(key));
        result = await page.run(`auditSpot(${name},${JSON.stringify(spot)})`);
    } else {
        await page.go(server.url+address);
        result = key.startsWith('model:') ? await page.run(`audit.model(${JSON.stringify(id)},${JSON.stringify(whole(key.slice(6)))},${name})`)
            : key.startsWith('tile:') ? await page.run(`audit.tile(${JSON.stringify(id)},${JSON.stringify(key.slice(5))},${name})`)
            : await page.run(`audit.closeUp(${JSON.stringify(id)},${JSON.stringify(key)},{...${JSON.stringify(spot)},name:${name}})`);
    }
    console.log(JSON.stringify({...result, file: target}));
    if (page.errors.length) console.error(page.errors.join('\n'));
} finally {
    await page?.close();
    server.close();
}

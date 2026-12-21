// Re-open one captured spot for a closer look.
//   node audit/view.mjs 02POLICE 13 out.jpg floor=1 yaw=135 at=8,8 span=6 mode=mesh pick=600,400
//   node audit/view.mjs 02POLICE tile:02F73 out.jpg
//   node audit/view.mjs city 3 out.jpg at=52,41 z=40 yaw=225 span=10 mode=mesh
// "at" is a tile, "span" the width in tiles, "pick" a pixel to identify.
// Ground modes: model, mesh, classic. City modes: upscale, mesh, sprites.
import {resolve, dirname, basename} from 'node:path';
import {serve, launch} from './browser.mjs';

const [id, key, file, ...rest] = process.argv.slice(2);
if (!file) throw Error('Usage: node audit/view.mjs TILESET MAP | TILESET tile:TAG | city NUMBER, then OUTPUT.jpg [floor= z= yaw= pitch= at=x,y span= mode= solo=1 pick=x,y]');
const options = Object.fromEntries(rest.map(s => {
    const [name, value] = s.split('=');
    return [name, value.includes(',') ? value.split(',').map(Number) : name === 'mode' ? value : Number(value)];
}));
const target = resolve(file), name = JSON.stringify(basename(target)), server = await serve(dirname(target));
const page = await launch(id === 'city' ? {width: 1200, height: 850} : {});
try {
    let result;
    if (id === 'city') {
        await page.go(`${server.url}/_site/?bench&map=${Number(key)}&view=1600,1600,40,0.78,0.52,1`);
        for (let i = 0; i < 200 && !await page.run('Boolean(window.renderStudy)'); i++) await new Promise(r => setTimeout(r, 100));
        result = await page.run(`auditSpot(${name},${JSON.stringify(options)})`);
    } else {
        await page.go(`${server.url}/audit/`);
        result = key.startsWith('tile:') ? await page.run(`audit.tile(${JSON.stringify(id)},${JSON.stringify(key.slice(5))},${name})`)
            : await page.run(`audit.closeUp(${JSON.stringify(id)},${JSON.stringify(key)},{...${JSON.stringify(options)},name:${name}})`);
    }
    console.log(JSON.stringify({...result, file: target}));
    if (page.errors.length) console.error(page.errors.join('\n'));
} finally {
    await page.close();
    server.close();
}

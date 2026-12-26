// node --test audit/models.test.mjs
// The first tests need no game data. The last ones draw private tiles in headless
// Chromium, and are skipped without them.
import assert from 'node:assert/strict';
import {existsSync, mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import {bindings, fittedModel, fixtures, objects} from '../ground/props.js';
import {chromium, launch, lookIn, lookOf, root, serve} from './browser.mjs';
import {collect, placements} from './models.js';

const id = '01SENATE', tags = new Map(bindings('01', 'enhanced')), spriteOf = new Map([...tags].map(([sprite, tag]) => [tag, sprite]));
const map = (size, cells) => ({size, instances: new Uint16Array(cells.flatMap(([x, y, z, tag]) => [x, y, z, spriteOf.get(tag)*8+3]))});
const single = [...spriteOf.keys()].find(tag => fittedModel(tag) && !fixtures.has(tag) && !objects.some(o => o.tiles.some(t => t.tags.includes(tag))));
const large = objects.find(o => o.tiles.length > 1 && o.tiles.every(t => !t.optional && t.tags.some(tag => spriteOf.has(tag))));
const tiles = large.tiles.map(({origin: [x, y, z], tags}) => [x+2, y+3, z, tags.find(tag => spriteOf.has(tag))]);

test('a prop is listed with its model, a tile without one is not', () => {
    const {instances} = map([4, 4, 1], [[1, 2, 0, single]]);
    assert.deepEqual(placements(id, {size: [4, 4, 1], instances}).map(p => [p.model, p.at, p.tiles.map(t => t.tag)]),
        [[fittedModel(single), [1, 2, 0], [single]]]);
    const bare = Array.from({length: 1000}, (_, i) => i).find(sprite => !tags.has(sprite));
    assert.deepEqual(placements(id, {size: [4, 4, 1], instances: new Uint16Array([1, 2, 0, bare*8+3])}), []);
});
test('the tiles of one object are one entry, and only together', () => {
    const full = placements(id, map([12, 12, 4], tiles)).filter(p => p.model === large.model);
    assert.deepEqual(full.map(p => [p.at, p.tiles.length]), [[[2, 3, 0], large.tiles.length]]);
    assert.equal(placements(id, map([12, 12, 4], tiles.slice(1))).some(p => p.model === large.model && p.tiles.length > 1), false);
});
test('a model is drawn once however often it is placed', () => {
    const pack = {set: {id}, parts: {[3*256+7]: [spriteOf.get(single), 0, 0, single]}}, seen = new Map();
    const [entry, ...more] = collect(seen, pack, [['01', map([4, 4, 1], [[0, 0, 0, single], [3, 1, 0, single]])], ['02', map([4, 4, 1], [[1, 1, 0, single]])]]);
    assert.equal(more.length, 0);
    assert.deepEqual([entry.count, entry.cells, entry.place], [3, [[0, 0, 0, 3*256+7]], {map: '01', at: [0, 0], floor: 1}]);
});
test('the look is enhanced unless plain is asked for', () => {
    assert.deepEqual([lookOf(), lookOf('plain')], ['enhanced', 'plain']);
    assert.throws(() => lookOf('vanilla'), /Unknown look/);
    assert.equal(lookIn(join(root, 'materials')), 'plain', 'a capture from before the choice');
});

let missing = existsSync(join(root, 'build/ground-explorer/01SENATE.gz')) ? false : 'needs the private ground data';
try { chromium(); } catch (e) { missing ||= e.message; }
test('the sheets draw the library models, and the plain look the old shapes', {skip: missing}, async () => {
    const {modelled} = await import('./plan.mjs'), folder = mkdtempSync(join(tmpdir(), 'audit-models-'));
    const server = await serve(folder), page = await launch(), entries = modelled(id), big = entries.find(e => e.cells.length > 1);
    const picture = name => readFileSync(join(folder, name)).toString('base64');
    try {
        const shown = {};
        for (const [look, query] of [['default', ''], ['enhanced', '?look=enhanced'], ['plain', '?look=plain']]) {
            await page.go(`${server.url}/audit/${query}`);
            const one = await page.run(`audit.tile('${id}','${single}','one-${look}.jpg')`);
            const part = await page.run(`audit.tile('${id}','${big.tags[0]}','part-${look}.jpg')`);
            const {checks} = await page.run(`audit.captureTiles('${id}',${JSON.stringify([{record: one.record, tag: single, count: 1, sets: [id]}])},1)`);
            shown[look] = {look: one.look, one: one.model, part: Boolean(part.model), sheet: checks[0].model};
        }
        const enhanced = {look: 'enhanced', one: fittedModel(single), part: true, sheet: fittedModel(single)};
        assert.deepEqual(shown, {default: enhanced, enhanced, plain: {look: 'plain', one: undefined, part: false, sheet: undefined}});
        for (const name of ['one', 'part']) {
            assert.equal(picture(`${name}-default.jpg`), picture(`${name}-enhanced.jpg`));
            assert.notEqual(picture(`${name}-plain.jpg`), picture(`${name}-enhanced.jpg`), `${name}: the model is drawn`);
        }
        // This floor of the mall has glass walls, which only the 3D view may repaint.
        for (const look of ['enhanced', 'plain']) {
            await page.go(`${server.url}/audit/?look=${look}`);
            await page.run(`audit.closeUp('12SHOPS','11',{floor:7,at:[7.5,27.5],span:6,mode:'classic',name:'sprites-${look}.jpg'})`);
        }
        assert.equal(picture('sprites-enhanced.jpg'), picture('sprites-plain.jpg'), 'the sprites are the game\'s in either look');
        await page.go(`${server.url}/audit/`);
        const {checks} = await page.run(`audit.captureModels('${id}',${JSON.stringify(entries.slice(0, 5))},1)`);
        assert.deepEqual(checks.map(c => c.model), entries.slice(0, 5).map(e => e.model));
        assert.ok(checks.every(c => c.wide > 0 && c.tall > 0), 'every model has a surface');
        assert.deepEqual(page.errors, []);
    } finally {
        await page.close();
        server.close();
        rmSync(folder, {recursive: true, force: true});
    }
});

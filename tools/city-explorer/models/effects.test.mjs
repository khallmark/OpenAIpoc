// CHROMIUM=/path/to/chrome node --test models/effects.test.mjs
// The light of a craft is a file of its own. Losing it must not cost the craft
// their models. Build _site first.
import assert from "node:assert/strict";
import test from "node:test";
import { launch, out, serve } from "../audit/browser.mjs";

test("turret and twin-barrel flashes follow the firing GLB socket", async () => {
  const server = await serve(out);
  let page;
  try {
    page = await launch({ width: 200, height: 200, ratio: 1 });
    await page.go(server.url + "/audit/");
    const result = await page.run(`(async () => {
      document.head.append(Object.assign(document.createElement('script'), {type:'importmap', textContent:'{"imports":{"three":"/characters/three.module.min.js"}}'}));
      const { T, load, attach } = await import('/models/stage.js');
      const create = await (await import('/models/effects.js')).openEffects();
      async function fit(hull, pod) {
        const [craft, item] = await Promise.all([hull, pod].map(id => load(id, '/models/glb/')));
        attach(craft, 'slot_00', item, 'mount');
        const fx = create(craft, [item]), id = item.info.covers[0];
        const fire = (i, age) => {
          const point = fx.muzzle(id, i, age), flashes = [];
          fx.pose(age, {shot: age, barrel: () => i});
          item.root.traverse(o => {
            if (o.visible && o.material?.name === 'effect') flashes.push(o.getWorldPosition(new T.Vector3()).toArray());
          });
          return {point, flashes, turn:item.root.getObjectByName('rotor')?.rotation.z};
        };
        return {fx, fire, tip: () => item.root.getObjectByName('muzzle').getWorldPosition(new T.Vector3()).toArray()};
      }
      const tank = await fit('griffon-afv', 'rumble-cannon');
      tank.fx.aim([80,40,0]);
      const start = tank.fire(0,0), kick = tank.fire(0,.04), actual = tank.tip(), again = tank.fire(0,0);
      const twin = await fit('hawk-air-warrior', 'laser-defense-array');
      const cannon = await fit('hawk-air-warrior', '40mm-auto-cannon');
      const cycle = [0,.21,.31,0].map(t=>cannon.fire(0,t));
      return {start, kick, actual, again, left:twin.fire(0,0), right:twin.fire(1,0), cycle};
    })()`);
    const { start, kick, actual, again, left, right } = result;
    assert.ok(start.point[0] > kick.point[0] && kick.point[0] > 5);
    assert.deepEqual(kick.point, actual);
    assert.deepEqual(again, start);
    assert.notEqual(left.point[0], right.point[0]);
    const [fired, indexing, ready, replay] = result.cycle;
    assert.deepEqual(fired, replay);
    assert.equal(fired.turn, 0);
    assert.ok(indexing.turn > 0 && indexing.turn < ready.turn);
    assert.equal(ready.turn, Math.PI/3);
    // The cradle can recoil along Z, but firing never moves around the spindle.
    assert.deepEqual(indexing.point.slice(0,2), fired.point.slice(0,2));
    assert.deepEqual(ready.point.slice(0,2), fired.point.slice(0,2));
    for (const { point, flashes } of [start, kick, left, right]) {
      assert.equal(flashes.filter(p => p.every((v,i) => v === point[i])).length, 2);
    }
    assert.deepEqual(page.errors, []);
  } finally {
    await page?.close();
    server.close();
  }
});

const lose = `{
  const real = window.fetch;
  window.fetch = (...a) => String(a[0]).endsWith("/effects.glb") ? Promise.resolve(new Response(null, { status: 503 })) : real(...a);
  window.said = [];
  console.warn = (...a) => said.push(a.join(" "));
}`;
const until = async (page, what) => {
  for (let i = 0; i < 900; i++) {
    if (await page.run(what)) return;
    await new Promise((done) => setTimeout(done, 100));
  }
  throw Error(`Timed out on: ${what}`);
};

test("craft keep their models when the effect shapes cannot be loaded", async () => {
  const server = await serve(out), page = await launch({ width: 480, height: 320, ratio: 1 }).catch((e) => { server.close(); throw e; });
  try {
    await page.send("Page.addScriptToEvaluateOnNewDocument", { source: lose });
    await page.city(server.url, 1);
    await page.run(`document.getElementById("fly").click(), document.getElementById("inspect").click()`);
    await until(page, `!/Loading/.test(document.getElementById("equipment").textContent)`);
    // Library models are drawn by index, one call for each part. The hangar
    // draws a chosen craft on the next frame.
    const drawn = await page.run(`(async () => {
      const gl = document.getElementById("city").getContext("webgl2"), drawn = [];
      let parts;
      gl.drawElements = function (...a) { parts++; return WebGL2RenderingContext.prototype.drawElements.apply(this, a); };
      for (const button of document.querySelectorAll("#fleet button")) {
        parts = 0;
        button.click();
        await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
        drawn.push(parts);
      }
      return drawn;
    })()`);
    assert.equal(drawn.length, 4);
    assert.ok(drawn.every((parts) => parts > 1), `parts drawn: ${drawn}`);
    assert.match(await page.run("said.join()"), /without flames/);
    await page.go(`${server.url}/_site/models/?show=vehicles#hoverbike`);
    await until(page, `document.querySelectorAll("#panes figure:not(.none)").length`);
    assert.doesNotMatch(await page.run(`document.getElementById("panes").innerText`), /could not be loaded/);
    assert.deepEqual(page.errors, []);
  } finally {
    await page.close();
    server.close();
  }
});

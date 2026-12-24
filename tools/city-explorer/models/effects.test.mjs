// CHROMIUM=/path/to/chrome node --test models/effects.test.mjs
// The light of a craft is a file of its own. Losing it must not cost the craft
// their models. Build _site first.
import assert from "node:assert/strict";
import test from "node:test";
import { launch, out, serve } from "../audit/browser.mjs";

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
    await page.run(`document.getElementById("fly").click()`);
    await until(page, `document.body.classList.contains("airborne")`);
    await page.run(`document.getElementById("inspect").click()`);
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

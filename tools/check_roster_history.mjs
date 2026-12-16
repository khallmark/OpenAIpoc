import {strict as assert} from 'node:assert';
import {launchBrowser} from './pixel_driver.mjs';

const [, , site, chrome] = process.argv;
if (!chrome) throw Error('usage: node tools/check_roster_history.mjs full-site-url/ chrome-headless-shell');
const browser = await launchBrowser(chrome, 1);
try {
    const page = await browser.newPage();
    await page.setViewport({width: 1024, height: 768});
    const city = new URL('?map=5#transfer', site).href;
    await page.goto(city);
    await page.waitForSelector('#loading[hidden]');
    await page.click('#ground');
    await page.waitForSelector('#levels button[value="3"]');
    await page.click('#levels button[value="3"]');
    await page.click('#solo');
    await page.click('[data-mode="compare"]');
    const ground = page.url();
    const length = await page.evaluate(() => history.length);
    const checkPanel = open => page.waitForFunction(expected =>
        document.querySelector('#character-panel').shadowRoot.querySelector('dialog').open === expected,
        {}, open);

    await page.click('#roster');
    await checkPanel(true);
    await page.goBack();
    assert.equal(page.url(), ground);
    await checkPanel(false);
    await page.waitForSelector('#solo[aria-pressed="true"]');
    await page.waitForSelector('[data-mode="compare"][aria-pressed="true"]');
    await page.goForward();
    await checkPanel(true);
    await page.reload();
    await page.waitForSelector('#levels button[value="3"][aria-pressed="true"]');
    await checkPanel(true);
    await Promise.all([page.waitForNavigation(), page.click('pierce/#return')]);
    await checkPanel(false);
    await page.click('#roster');
    await checkPanel(true);
    await Promise.all([page.waitForNavigation(), page.keyboard.press('Escape')]);
    await checkPanel(false);
    assert.equal(page.url(), ground);
    assert.equal(await page.evaluate(() => history.length), length + 1);
    await page.goBack();
    assert.equal(page.url(), city);
} finally {
    await browser.close();
}

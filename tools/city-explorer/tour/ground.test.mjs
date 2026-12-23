import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {begin} from '../audit/tour.mjs';
import {launch,serve} from '../audit/browser.mjs';

const tour=JSON.parse(readFileSync(new URL('./showcase.json',import.meta.url)));

test('the tour visits all ten alien buildings once',()=>{
    const quiet=tour.scenes.filter(shot=>shot.view==='battle').map(shot=>shot.map.slice(0,2));
    assert.deepEqual(quiet.filter(id=>id>='39'&&id<='48').sort(),['39','40','41','42','43','44','45','46','47','48']);
    assert.equal(new Set(tour.scenes.map(shot=>shot.id)).size,tour.scenes.length);
});

// The rest runs in Chromium on the built site.
const until=async(page,ready,what)=>{
    for(let i=0;i<1800;i++){
        if(await page.run(ready).catch(()=>false))return;
        await new Promise(done=>setTimeout(done,100));
    }
    throw Error(`Timed out: ${what}. ${page.errors.join(' | ')}`);
};
const press=(page,k)=>page.run(`document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'${k}',bubbles:true,cancelable:true}))`).catch(()=>{});
const open=()=>launch({width:800,height:450,ratio:1});

test('a skipped map never appears, and Leave returns to the starting map',{timeout:600000},async()=>{
    const server=await serve('build/audit'),page=await open();
    try{
        // A reader from the Alien Dimension carries its camera and the city's.
        await page.go(`${server.url}/_site/ground/?mode=mesh&map=alien&city=3&view=700,800,40,.5,.6,2&cityView=900,1000,30,.4,.5,3#43/plan0/2`);
        await until(page,`!!window.groundFx && document.querySelector('#tileset')?.value==='43SLEEP' && !document.querySelector('#demo').hidden && document.querySelector('#message').hidden`,'the first map');
        await page.run('groundFx.focus([600,500,30],2)');
        const place=`(({yaw,pitch,x,y,zoom,level,mode})=>({yaw,pitch,x,y,zoom,level,mode,map:document.querySelector('#tileset').value}))(groundFx.camera)`;
        const start=await page.run(place);
        const links=`['alien','city'].map(name=>{const {hash,searchParams:p}=new URL(destinations[name].href);return [p.get('map'),p.get('view'),hash].join(' ')})`;
        const ways=await page.run(links);
        assert.deepEqual(ways,['alien 700,800,40,.5,.6,2 #s4','3 900,1000,30,.4,.5,3 ']);

        // The tour opens in the City, and Leave comes all the way back.
        await page.run("document.querySelector('#demo').click()").catch(()=>{});
        await until(page,`window.tour?.player.scene.id==='novice-city' && tour.player.ready`,'the City');
        await press(page,'Escape');
        await until(page,`location.pathname.endsWith('/ground/') && !!window.groundFx && !new URLSearchParams(location.search).has('tour') && sessionStorage.length===0 && document.querySelector('#message').hidden`,'the way back');
        assert.deepEqual(await page.run(links),ways,'both maps keep their cameras');
        const end=await page.run(place);
        for(const key of ['map','level','mode'])assert.equal(end[key],start[key],key);
        for(const key of ['yaw','pitch','x','y','zoom'])assert.ok(Math.abs(end[key]-start[key])<.01,`${key}: ${end[key]} and ${start[key]}`);

        // Skip away from a map while it is still on its way.
        await begin(page,server.url,{shot:'sleep',query:'mode=mesh'});
        await page.run(`(()=>{
            const real=window.fetch;window.shown=new Set();window.held=0;
            window.fetch=async(...args)=>{
                const answer=await real(...args);
                if(/41(FOOD\\.gz|\\.bin)$/.test(args[0])){held++;await new Promise(done=>window.release=done)}
                return answer;
            };
            const watch=()=>{shown.add(document.querySelector('#name').textContent);requestAnimationFrame(watch)};watch();
        })()`);
        await press(page,'ArrowRight');
        await until(page,'held>0','the slow map');
        assert.equal(await page.run('tour.player.ready'),false,'the clock waits for the map');
        assert.equal(await page.run('tour.player.tick'),0);
        await press(page,'ArrowRight');
        await until(page,`tour.player.scene.id==='farm' && tour.player.ready`,'the next map');
        await page.run('release()');
        await new Promise(done=>setTimeout(done,1500));
        const now=await page.run(`({map:document.querySelector('#tileset').value,shown:[...shown],shot:tour.player.scene.id,mode:groundFx.camera.mode})`);
        assert.deepEqual([now.map,now.shot,now.mode],['45FARM','farm',start.mode]);
        assert.equal(now.shown.length,2,`only the first and last maps were shown: ${now.shown}`);
        assert.deepEqual(page.errors,[]);
    }finally{await page.close();server.close()}
});

test('a paused shot stays framed when the window changes size',{timeout:600000},async()=>{
    const server=await serve('build/audit'),page=await open();
    try{
        await begin(page,server.url,{shot:'police',query:'mode=mesh'});
        await page.run('tour.pause()');
        await page.send('Emulation.setDeviceMetricsOverride',{width:800,height:620,deviceScaleFactor:1,mobile:false});
        await until(page,'innerHeight===620','the new size');
        const [now,want]=await page.run(`new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>{
            const {yaw,pitch,x,y,zoom}=groundFx.camera;
            done([[yaw,pitch,x,y,zoom],tour.camera(tour.player.scene,tour.player.tick)]);
        })))`);
        now.forEach((value,i)=>assert.ok(Math.abs(value-want[i])<1e-6,`${now} and ${want}`));
        assert.deepEqual(page.errors,[]);
    }finally{await page.close();server.close()}
});

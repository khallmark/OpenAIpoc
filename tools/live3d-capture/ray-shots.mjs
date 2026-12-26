// node shots.mjs <out dir> <site,site> [name filter]. Software rendering; compare colour, never speed.
import {createRequire} from 'node:module';
import {mkdirSync,writeFileSync} from 'node:fs';
const puppeteer=createRequire('/tmp/pp/')('puppeteer-core');
const [,,out,sites='off,before,after',filter='']=process.argv, base=process.env.BASE ?? 'http://127.0.0.1:8123';
mkdirSync(out,{recursive:true});
const near='925,1095,50.749,0.8529,0.4876,3.409';
const city=(name,hour,weather,view=near,more='')=>({name,w:800,h:520,url:`/?lab&map=1&hour=${hour}&weather=${weather}&view=${view}${more}`,show:'city',city:true});
const ground=(name,hash,zoom,more='',show='day',pan,fight)=>({pan,fight,name,w:720,h:500,url:`/ground/?lab${more}#${hash}`,show,zoom});
export const views=[
    city('city-day',12,0), city('city-dusk',18.25,0), city('city-night',21,0), city('city-rain',21,1), city('city-storm',21,1,near,'&storm=1'),
    city('city-dayrain',14,1),
    city('center-day',12,0,''), city('center-night',21,1,''),
    ground('base','37/plan0/1',2,'&weather=0&arcs=0'), ground('m23','23/plan0/2',2,'&weather=0&arcs=0'),
    ground('office','06/plan0/1/enhanced',2.2,'&weather=0&arcs=0'), ground('alien','39/plan0/2',2,'&weather=0&arcs=0'),
    ground('police','02/13/1',1,'&weather=0&arcs=0'), ground('policeday','02/13/1',1,'&weather=0&arcs=0&day=1'), ground('policerain','02/13/1',1,'&weather=1&arcs=0'),
    ground('x-base','37/plan0/1',8,'&weather=0&arcs=0','day',[118,-10]), ground('x-alien','39/plan0/2',8,'&weather=0&arcs=0','day',[80,132]),
    ground('x-factory','23/plan0/2',8,'&weather=0&arcs=0','day',[-128,-96]), ground('x-office','06/plan0/1/enhanced',8,'&weather=0&arcs=0','day',[-180,-77]),
    ground('f-hall','13/plan0/1',6,'&weather=0&arcs=0','day',undefined,[7,1,1.1]), ground('f-club','50/plan0/1',5,'&weather=0&arcs=0','day',undefined,[7,1,1.1]),
    ground('d-orbs','50/plan0/1',6,'&weather=0&arcs=0','orbs',[-63,51]), ground('d-mirrors','50/plan0/1',6,'&weather=0&arcs=0','mirrors',[-63,51]),
    ground('d-shots','50/plan0/1',6,'&weather=0&arcs=0','shots',[-63,51]), {...city('d-cityorbs',21,1),show:'orbs'}, {...city('d-citymirrors',21,1),show:'mirrors'},
    ground('g-blast','50/plan0/1',5,'&weather=0&arcs=0','day',undefined,[7,1,'blast']), ground('b-blast','50/plan0/1',7,'&weather=0&arcs=0','day',undefined,[7,1,'blast']), {...city('g-alien',21,0),url:'/?lab&map=alien&hour=21',show:'city'}, {...city('g-aliennoon',12,0),url:'/?lab&map=alien&hour=12',show:'city'},
    {...city('h-lava',21,0),url:'/?lab&map=alien&hour=21&view=2700,1300,40,0.8529,0.4876,1.6'}, {...city('h-crystal',21,0),url:'/?lab&map=alien&hour=21&go=violet'}, {...city('h-lavanoon',12,0),url:'/?lab&map=alien&hour=12&view=2700,1300,40,0.8529,0.4876,1.6'},
    ground('s-truss','50/02/2',1,'&weather=0&arcs=0'), ground('s-round','50/10/1',1,'&weather=0&arcs=0'), ground('s-truss2','50/02/2',2,'&weather=0&arcs=0'), ground('s-round2','50/10/1',2,'&weather=0&arcs=0'),
    ground('t-round','50/10/1',4,'&weather=0&arcs=0'), ground('t-truss','50/02/2',4,'&weather=0&arcs=0','day',[-10,70]), {...ground('t-roundlight','50/10/1',4,'&weather=0&arcs=0'),set:{only:1}},
    ground('y-club','50/plan0/1',6,'&weather=0&arcs=0','day',[-63,51]), ground('y-garden','18/plan0/1',6,'&weather=1&arcs=0','day',[-126,-30]),
    ground('y-crash','57/plan0/1',6,'&weather=1&arcs=0','day',[48,36]), ground('y-hall','13/plan0/1',6,'&weather=0&arcs=0','day',[75,-22]),
    ground('y-day','57/plan0/1',6,'&weather=0&arcs=0&day=1','day',[48,36]),
    ground('x-police','02/13/1',4,'&weather=0&arcs=0'), ground('x-policerain','02/13/1',4,'&weather=1&arcs=0'),
    ...['01','03','13','16','20','30','50','55','57','18','26','31'].map(n=>ground('pick-'+n,n+'/plan0/1',2,'&weather=1&arcs=0')),
    ground('base-orbs','37/plan0/1',2,'&weather=0&arcs=0','orbs'), ground('base-mirrors','37/plan0/1',2,'&weather=0&arcs=0','mirrors'), ground('base-shots','37/plan0/1',2,'&weather=0&arcs=0','shots'),
].filter(v=>!filter || filter.split(',').some(f=>v.name===f || (f.endsWith('*') && v.name.startsWith(f.slice(0,-1)))));
if (process.env.SET) for (const v of views) v.set=JSON.parse(process.env.SET);
const browser=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',protocolTimeout:600000,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--hide-scrollbars']});
for (const v of views) for (const site of sites.split(',')) {
    const page=await browser.newPage(), start=Date.now();
    page.on('pageerror',e=>console.log(v.name,site,'ERROR',e.message));
    page.on('console',m=>{ if (/Ray tracing is off|unavailable/i.test(m.text())) console.log(v.name,site,m.text()); });
    try {
        await page.setViewport({width:v.w,height:v.h});
        await page.emulateMediaFeatures([{name:'prefers-reduced-motion',value:'reduce'}]);
        const url=base+(site==='off' ? '/before' : '/'+site)+v.url.replace('&view=&','&').replace(/&view=$/,'');
        await page.goto(url,{waitUntil:'networkidle0',timeout:240000});
        await page.waitForFunction(()=>window.lab?.set,{timeout:240000});
        await new Promise(r=>setTimeout(r,v.city ? 1500 : 4000));
        const data=await page.evaluate(async (v,traced)=>{
            if (v.zoom && v.zoom!==1 && window.groundFx) { const c=groundFx.camera, k=v.pan ? v.zoom/2 : 1, [sx,sy]=v.pan ?? [0,0]; c.zoom*=v.zoom; if (v.pan) { c.x=-sx*k; c.y=(-22-sy)*k; } }
            if (v.fight) { groundFx.load(...v.fight); const t=groundFx.timeline, b=t.blasts?.find(b=>b.radius>40); if (v.fight[2]==='blast') { const c=groundFx.camera, s=[...document.querySelectorAll('canvas')].length; window.blastAt=b?.at; window.cam={...c}; groundFx.focus?.(b.at,v.zoom); groundFx.seek(b.t+.09); } else groundFx.seek(v.fight[2]); }
            lab.set({path:traced,show:v.show,shrink:.5,samples:v.samples ?? 6,bounces:2,clock:1,...v.set});
            const canvas=document.querySelector('canvas#city') ?? [...document.querySelectorAll('canvas')].sort((a,b)=>b.width*b.height-a.width*a.height)[0];
            // Copy in the frame that draws, before the browser clears the buffer.
            return await new Promise(done=>{ requestAnimationFrame(function wait() {
                const flat=document.createElement('canvas'); flat.width=canvas.width; flat.height=canvas.height;
                const c=flat.getContext('2d'); c.fillStyle='#000'; c.fillRect(0,0,flat.width,flat.height); c.drawImage(canvas,0,0);
                if (wait.tries===undefined) wait.tries=0;
                const d=c.getImageData(0,0,flat.width,flat.height).data; let sum=0; for (let i=0;i<d.length;i+=404) sum+=d[i]+d[i+1]+d[i+2];
                if (sum===0 && wait.tries++<30) return requestAnimationFrame(wait);
                done(flat.toDataURL('image/png'));
            }); });
        },v,site!=='off');
        if (v.fight?.[2]==='blast') console.log(JSON.stringify(await page.evaluate(()=>[blastAt,cam,groundFx.timeline.blasts.map(b=>[b.t,b.radius,b.weapon])])));
        writeFileSync(`${out}/${v.name}-${site}.png`,Buffer.from(data.split(',')[1],'base64'));
        console.log(v.name,site,((Date.now()-start)/1000).toFixed(1)+'s');
    } catch (e) { console.log(v.name,site,'FAILED',e.message.slice(0,200)); }
    await page.close();
}
await browser.close();

// flyview.mjs SITE CITY.bin OUT_PREFIX NAME:EX,EY,EZ,TX,TY,TZ ...: the web viewer in Fly mode, eye at E looking at T.
import {createServer} from 'node:http';import {readFileSync,writeFileSync} from 'node:fs';import {extname,join,normalize} from 'node:path';
import {launch} from '../../audit/browser.mjs';
const [,,site,bin,prefix,...shots]=process.argv,types={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css'};
const server=createServer((q,r)=>{try{const path=normalize(decodeURIComponent(new URL(q.url,'http://x').pathname));
 const body=readFileSync(path==='/city-alien.bin'?bin:join(site,path.endsWith('/')?path+'index.html':path));
 r.setHeader('content-type',types[extname(path)]??(path.endsWith('/')?'text/html':'application/octet-stream'));r.end(body)}catch{r.statusCode=404;r.end()}});
await new Promise(d=>server.listen(0,'127.0.0.1',d));
process.env.CHROMIUM??='/usr/bin/google-chrome';
const page=await launch({width:900,height:600,ratio:1}),wait=ms=>new Promise(d=>setTimeout(d,ms));
try{for(const shot of shots){const [name,rest]=shot.split(':'),v=rest.split(',').map(Number),t=Date.now();
 await page.go(`http://127.0.0.1:${server.address().port}/?map=alien&view=${v[3]},${v[4]},${v[5]},0.8,0.5,5`);
 for(let i=0;i<600&&!await page.run(`document.title.startsWith('Alien')&&document.querySelector('#loading').hidden&&document.querySelector('#spriteStatus').hidden`).catch(()=>false);i++)await wait(100);
 await page.run(`document.querySelector('#fly').click()`);await wait(6000);
 await page.run(`document.head.append(Object.assign(document.createElement('style'),{textContent:'#cockpit{opacity:0!important}'}))`);
 console.log(await page.run(`window.__fly([${v.slice(0,3)}],[${v.slice(3)}])`));await wait(4000);
 const {data}=await page.send('Page.captureScreenshot',{format:'png'});writeFileSync(`${prefix}${name}.png`,Buffer.from(data,'base64'));
 console.log(name,Date.now()-t,'ms',page.errors.splice(0).join(' | '))}}finally{await page.close();server.close()}

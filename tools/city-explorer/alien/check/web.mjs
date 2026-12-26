// web.mjs SITE CITY.bin OUT_PREFIX NAME:X,Y,Z,YAW,PITCH,SCALE[,QUERY] ...: pictures from the real web viewer with this scene.
// X, Y, Z are viewer units, angles are degrees, SCALE is pixels per unit. QUERY is e.g. lighting=0 or mode=sprites.
import {createServer} from 'node:http';import {readFileSync,writeFileSync} from 'node:fs';import {extname,join,normalize} from 'node:path';
import {launch} from '../../audit/browser.mjs';
const [,,site,bin,prefix,...shots]=process.argv,types={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css'};
const server=createServer((q,r)=>{try{const path=normalize(decodeURIComponent(new URL(q.url,'http://x').pathname));
 const body=readFileSync(path==='/city-alien.bin'?bin:join(site,path.endsWith('/')?path+'index.html':path));
 r.setHeader('content-type',types[extname(path)]??(path.endsWith('/')?'text/html':'application/octet-stream'));r.end(body)}catch{r.statusCode=404;r.end()}});
await new Promise(d=>server.listen(0,'127.0.0.1',d));
process.env.CHROMIUM??='/usr/bin/google-chrome';
const page=await launch({width:900,height:600,ratio:1}),wait=ms=>new Promise(d=>setTimeout(d,ms));
try{for(const shot of shots){const [name,rest]=shot.split(':'),v=rest.split(','),t=Date.now(),view=[...v.slice(0,3),v[3]*Math.PI/180,v[4]*Math.PI/180,v[5]].join(',');
 await page.go(`http://127.0.0.1:${server.address().port}/?map=alien&view=${view}&${v.slice(6).join('&')}`);
 for(let i=0;i<600&&!await page.run(`document.title.startsWith('Alien')&&document.querySelector('#loading').hidden&&document.querySelector('#spriteStatus').hidden`).catch(()=>false);i++)await wait(100);
 await page.run(`document.head.append(Object.assign(document.createElement('style'),{textContent:'#topbar,footer,#pins,#site,#hint,#nav{display:none!important}'}))`);await wait(2500);
 const {data}=await page.send('Page.captureScreenshot',{format:'png'});writeFileSync(`${prefix}${name}.png`,Buffer.from(data,'base64'));
 console.log(name,Date.now()-t,'ms',page.errors.splice(0).join(' | '))}}finally{await page.close();server.close()}

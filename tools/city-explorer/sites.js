// The ten sites of the Alien Dimension: a pin on each, a list to jump to, a
// click on an organism to select it, and a card that leads to its interior.
let selectedSite=null,pins=[],siteCard;
if(sites){
 const go=$('go'),group=(label,entries)=>{
  const list=document.createElement('optgroup');list.label=label;
  list.append(...entries.map(([key,name])=>new Option(name,key)));return list;
 };
 go.replaceChildren(go.options[0],group('Sites',sites.map(site=>['s'+site.id,site.name])),
  group('Landmarks',Object.entries({center:'Middle of the map',flora:'Flora fields',mushrooms:'Mushrooms',violet:'Violet crystals',teal:'Teal crystals',
   green:'Green crystals',pools:'Lava pools',lava:'Lava falls',vents:'Vents',pit:'Pit',crater:'Great crater',ridge:'High cliffs',tube:'Tubes'})));
 go.selectedIndex=0;
 const layer=document.createElement('div');layer.id='pins';
 pins=sites.map(site=>{
  const button=document.createElement('button'),name=document.createElement('span');
  name.textContent=site.name;button.append(name);button.title=button.ariaLabel=site.name;
  button.onclick=()=>jump('s'+site.id);
  layer.append(button);
  return {site,button};
 });
 siteCard=document.createElement('div');siteCard.id='site';siteCard.className='bar';siteCard.hidden=true;siteCard.setAttribute('role','status');
 siteCard.innerHTML='<div><strong></strong><br><small></small></div><button>Zoom to site</button><a>Open in Battlescape</a><button class="icon" aria-label="Close" title="Close">✕</button>';
 const [zoomTo,close]=siteCard.querySelectorAll('button');
 zoomTo.onclick=()=>jump('s'+selectedSite.id);close.onclick=()=>{select(null);update()};
 siteCard.querySelector('a').onclick=()=>{
  // Go the way of the Battlescape link, which keeps this camera.
  destinations.battlescape.click();return false;
 };
 city.after(layer,siteCard);
 // A click selects; a drag moves the map.
 let pressed;
 city.addEventListener('pointerdown',e=>{pressed=e.isPrimary&&!e.button?[e.clientX,e.clientY]:null});
 city.addEventListener('click',e=>{
  if(!pressed||range?.active||Math.hypot(e.clientX-pressed[0],e.clientY-pressed[1])>5)return;
  select(siteAt(pick(e.clientX-innerWidth/2,e.clientY-innerHeight/2)));update();
 });
}
/** The site that owns a point: its organisms first, then its lot. */
function siteAt([x,y,z]){
 const within=([l,r,t,b])=>x>=l&&x<=r&&y>=t&&y<=b;
 return (z>20&&sites.find(({box})=>within(box)))||sites.find(({lot:[l,r,t,b]})=>within([32*l,32*r+32,32*t,32*b+32]))||null;
}
const nearestSite=()=>selectedSite??[...sites].sort((a,b)=>Math.hypot(a.at[0]-X,a.at[1]-Y)-Math.hypot(b.at[0]-X,b.at[1]-Y))[0];
function select(site){
 if(!sites)return;
 selectedSite=site;siteCard.hidden=!site;
 for(const pin of pins)pin.button.setAttribute('aria-pressed',pin.site===site);
 if(!site)return;
 siteCard.querySelector('strong').textContent=site.name;
 siteCard.querySelector('small').textContent=`Site ${site.id+1} of ${sites.length} · tile ${site.at.slice(0,2).map(v=>v>>5).join(', ')}`;
 siteCard.querySelector('a').href=`ground/#${site.ground}`;
}
/** Move the pins with the camera and mark the sites on the small map. */
function markSites(ctx){
 if(!sites)return;
 const a=Math.cos(angle),b=Math.sin(angle);
 // A name may not run under the controls at the top.
 const taken=[...document.querySelectorAll('header .bar')].map(bar=>{const o=bar.getBoundingClientRect();return [o.left,o.top,o.right,o.bottom]}),bars=taken.slice();
 for(const {site,button} of [...pins].sort((p,q)=>(q.site===selectedSite)-(p.site===selectedSite))){
  const [x,y,z]=site.at,dx=x-X,dy=y-Y;
  const u=innerWidth/2+s*(dx*b-dy*a),v=innerHeight/2-s*((z-Z)*vertical(tilt)-(dx*a+dy*b)*Math.sin(tilt))-26;
  const wide=site.name.length*6.6+34,box=[u-wide/2,v-12,u+wide/2,v+12];
  const crowded=innerWidth<700&&site!==selectedSite||taken.some(o=>box[0]<o[2]&&box[2]>o[0]&&box[1]<o[3]&&box[3]>o[1]);
  if(!crowded)taken.push(box);
  button.className=crowded?'dot':'';
  button.hidden=u<-90||v<-20||u>innerWidth+90||v>innerHeight+20||bars.some(o=>u>o[0]-9&&u<o[2]+9&&v>o[1]-9&&v<o[3]+9);
  button.style.transform=`translate(${Math.round(u)}px,${Math.round(v)}px) translate(-50%,-50%)`;
  ctx.beginPath();ctx.arc(x/8,y/8,site===selectedSite?11:7,0,2*Math.PI);
  ctx.fillStyle=site===selectedSite?'#fff':'#ffb067';ctx.fill();ctx.lineWidth=3;ctx.strokeStyle='#1b1028';ctx.stroke();
 }
}

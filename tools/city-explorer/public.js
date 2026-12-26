async function fetchScene(name){
 const response=await fetch(`${name}-${number}.bin`);
 if(!response.ok)throw Error('Map unavailable. Reload the page or choose a different map.');
 const stream=response.body.pipeThrough(new DecompressionStream('gzip'));
 return new Response(stream).arrayBuffer();
}
async function loadSprites(){
 const image=new Uint8Array(await fetchScene('sprites'));
 if(image.length!==2048+6400*3360)throw Error('Incomplete sprite image');
 return image;
}
const {surface,instances,outside,views,sites,flow,mini:overhead}=decodeScene(await fetchScene('city'));
const wallShapes=WALL_SHAPES[number];
if(wallShapes)for(const {shape} of instances)shape.wall=wallShapes[shape.id];
const atlasWidth=4096,atlasHeight=surface.length/atlasWidth;
const colors=12,evening=0;
// Preserve both RGB444 palettes without expanding the whole atlas in memory.
const strip=new Uint16Array(64*atlasWidth);
function uploadPaint(shift){
 for(let y=0;y<atlasHeight;y+=64){
  const rows=Math.min(64,atlasHeight-y),start=y*atlasWidth;
  if(surfaceLook?.marks)for(let i=0;i<rows*atlasWidth;i++){
   const plain=surfaceLook.paint[surfaceLook.marks[start+i]];
   strip[i]=(((plain===0xffffffff?surface[start+i]:plain)>>shift)<<4)|15;
  }else for(let i=0;i<rows*atlasWidth;i++)strip[i]=((surface[start+i]>>shift)<<4)|15;
  gl.texSubImage2D(gl.TEXTURE_2D,0,0,y,atlasWidth,rows,gl.RGBA,gl.UNSIGNED_SHORT_4_4_4_4,strip.subarray(0,rows*atlasWidth));
 }
}
// All public surfaces are triangles, including streets and terrain.
const sharedShapes=true;
const height=new Uint8Array(3200*3200),chunks=[],rectangles=new Uint16Array();
const turnXY=(x,y,k)=>[[x,y],[-y,x],[-x,-y],[y,-x]][k];
const pickSurface=(bx,by,dx,dy,hit)=>hit;

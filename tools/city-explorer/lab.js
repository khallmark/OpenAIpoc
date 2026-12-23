// The effects behind the Lighting button. A viewer imports this file on the
// first press and draws exactly as before until then. An address with ?lab
// opens the panel at once, and ?lab=undither,path starts with both on.
import {createUndither, undithered} from './undither.js';
import {createTracer} from './trace.js';
import {createPathTracer, shows, tools} from './pathtrace.js';
import {createCityTracer, cityShows} from './citytrace.js';
export {undithered, cityShows};
export const cityLab=(gl,state,parts)=>createCityTracer(gl,state,{...parts,tools});

const names = {undither:'Anti-dither', mask:'Show what changes', path:'Full ray tracing'};

/** Switches in the corner. `measure`, if given, times one frame in ms. */
export function panel(allowed, redraw, measure, scenes=shows) {
    const asked=(new URLSearchParams(location.search).get('lab') ?? '').split(',');
    const state=Object.fromEntries(allowed.map(key=>[key,asked.includes(key)]));
    const host=document.createElement('div');
    host.id='lab';
    document.body.append(host);
    const root=host.attachShadow({mode:'open'});
    root.innerHTML=`<style>
        :host{position:fixed;z-index:20;right:96px;top:156px;background:#091929f2;border:1px solid #c98a4b;border-radius:9px;padding:8px 10px;font:600 13px/1.4 system-ui;color:#fff;max-width:230px;max-height:calc(100dvh - 250px);overflow:auto}
        :host([hidden]){display:none}
        @media(max-width:770px){:host{right:10px;top:auto;bottom:112px;max-height:42dvh}}
        b{display:block;color:#ffce87;margin-bottom:4px}label{display:flex;gap:7px;align-items:center;min-height:30px;cursor:pointer}input{accent-color:#ffb15e;width:17px;height:17px;margin:0}
        button{font:inherit;color:#fff;background:#24415a;border:1px solid #507184;border-radius:6px;padding:6px 9px;cursor:pointer}button:disabled{opacity:.5}select{font:inherit;color:#fff;background:#24415a;border:1px solid #507184;border-radius:6px;padding:5px;width:100%;margin:3px 0}
        pre{font:11px/1.45 ui-monospace,monospace;white-space:pre-wrap;margin:6px 0 0;color:#c6deec}pre:empty{display:none}
        :focus-visible{outline:2px solid #8de8f6}
        </style><b>Lighting lab</b>`;
    for (const key of allowed) {
        const box=Object.assign(document.createElement('input'),{type:'checkbox',id:key,checked:state[key]});
        const label=document.createElement('label');
        label.append(box,names[key]);
        root.append(label);
        box.onchange=()=>{
            state[key]=box.checked;
            // Only the Dynamic lighting can be traced.
            const dynamic=document.getElementById('dynamic');
            if (key==='path' && box.checked && dynamic?.getAttribute('aria-pressed')==='false') dynamic.click();
            redraw();
        };
    }
    if (allowed.includes('path')) {
        const pick=document.createElement('select'), size=document.createElement('select');
        pick.setAttribute('aria-label','Ray tracing scene');
        size.setAttribute('aria-label','Ray tracing resolution');
        pick.append(...Object.entries(scenes).map(([key,{name}])=>new Option(name,key)));
        size.append(new Option('Traced at half size','.5'),new Option('Traced at full size','1'));
        Object.assign(state,{show:Object.keys(scenes)[0],shrink:.5,stage:0});
        pick.onchange=()=>{state.show=pick.value;state.stage++;redraw()};
        size.onchange=()=>{state.shrink=+size.value;redraw()};
        const here=Object.assign(document.createElement('button'),{textContent:'Move scene here'});
        here.onclick=()=>{state.stage++;redraw()};
        const note=document.createElement('pre');
        note.setAttribute('role','status');
        root.append(pick,size,here,note);
        // Back to the normal picture, for good, if this device can't do it.
        state.fail=why=>{
            const box=root.getElementById('path');
            state.path=box.checked=false;
            box.disabled=true;
            note.textContent=`Ray tracing is unavailable here. ${why}`;
            requestAnimationFrame(redraw);
        };
    }
    if (measure) {
        const button=Object.assign(document.createElement('button'),{textContent:'Time this view'}), out=document.createElement('pre');
        out.setAttribute('role','status');
        root.append(button,out);
        button.onclick=async()=>{
            button.disabled=true;
            out.textContent='Timing…';
            const kept={...state};
            try { out.textContent=(await timings(state,allowed,measure)).text; }
            catch (e) { out.textContent=e.message; }
            Object.assign(state,kept);
            button.disabled=false;
            redraw();
        };
    }
    return {state, remove:()=>host.remove(), toggle() {
        host.hidden=!host.hidden;
        return !host.hidden;
    }, set(values) {
        Object.assign(state,values);
        for (const key of allowed) root.getElementById(key).checked=!!state[key];
        redraw();
    }};
}

/** Median and 95th percentile of finished frames, with each switch off and on.
 *  The order alternates, so a device that warms up slows every case alike. */
export async function timings(state, allowed, measure, frames=40) {
    const cases=[[]];
    for (const key of allowed.filter(k=>k!=='mask' && k!=='path')) cases.push(...cases.map(c=>[...c,key]));
    if (allowed.includes('path')) cases.push(['path']);
    const times=cases.map(()=>[]);
    for (let round=0;round<4;round++) for (let c=0;c<cases.length;c++) {
        for (const key of allowed) state[key]=cases[c].includes(key);
        measure();
        for (let i=0;i<frames/4;i++) times[c].push(measure());
        await new Promise(requestAnimationFrame);
    }
    const rows=cases.map((c,i)=>{
        const sorted=times[i].sort((a,b)=>a-b), at=q=>sorted[Math.min(sorted.length-1,Math.floor(q*sorted.length))];
        return {on:c, median:at(.5), p95:at(.95)};
    });
    const text=rows.map(r=>`${r.on.join(' + ') || 'off'}: ${r.median.toFixed(1)} ms (p95 ${r.p95.toFixed(1)})`).join('\n');
    return {rows, text};
}

export function rendererName(gl) {
    const info=gl.getExtension('WEBGL_debug_renderer_info');
    return gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
}

/** Smoothed twins of the art on unit 0 and the relief on unit 5. */
export function artSwitch(gl) {
    const filter=createUndither(gl);
    let pairs, shown;
    return {
        adopt(art, relief, width, height, options={}) {
            if (pairs) for (const texture of pairs.slice(2)) gl.deleteTexture(texture);
            const smooth=filter.art(art,width,height,options), mask=filter.art(art,width,height,{...options,show:true});
            pairs=[art,relief,smooth,filter.relief(smooth,relief,width,height,options.solid),mask];
            shown=undefined;
        },
        bind({undither,mask}) {
            const next=mask ? 2 : undither ? 1 : 0;
            if (!pairs || next===shown) return;
            shown=next;
            const unit=gl.getParameter(gl.ACTIVE_TEXTURE);
            gl.activeTexture(gl.TEXTURE0);
            const zoom=gl.getTexParameter(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER);
            gl.bindTexture(gl.TEXTURE_2D,[pairs[0],pairs[2],pairs[4]][next]);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,zoom);
            gl.activeTexture(gl.TEXTURE5);
            gl.bindTexture(gl.TEXTURE_2D,next===1 ? pairs[3] : pairs[1]);
            gl.activeTexture(unit);
        }
    };
}

/** The same choice for a three.js texture. `picture` makes the changed image.
 *  `made` lists the textures to dispose of. */
export function twins(texture, picture=show=>undithered(texture.image,show)) {
    const made=[texture];
    return Object.assign(({undither,mask})=>{
        const next=mask ? 2 : undither ? 1 : 0;
        if (!made[next]) {
            made[next]=texture.clone();
            made[next].source=new texture.source.constructor(picture(next===2));
            made[next].needsUpdate=true;
        }
        return made[next];
    },{made});
}

/** What Ground's renderer needs: its switches and the tracer. */
export const groundLab = state => ({
    state,
    open:(gl,fragment,coats)=>{
        const tracer=createTracer(gl);
        return {art:artSwitch(gl),tracer,path:createPathTracer(gl,state,tracer,fragment,coats)};
    }
});

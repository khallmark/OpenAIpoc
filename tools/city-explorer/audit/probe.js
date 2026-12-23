// Counts what a page asks of WebGL. The performance run loads this before the
// page's own scripts; it is not part of the viewer.
(() => {
    const GL = WebGL2RenderingContext.prototype, counts = {}, live = {buffers: 0, textures: 0, bufferBytes: 0, textureBytes: 0};
    const add = (name, n=1) => { counts[name] = (counts[name] ?? 0)+n; };
    const sizes = new WeakMap(), bound = new WeakMap();
    const wrap = (name, before, after) => {
        const original = GL[name];
        GL[name] = function(...args) {
            before?.call(this, ...args);
            const result = original.apply(this, args);
            after?.call(this, result, ...args);
            return result;
        };
    };
    const bytes = data => typeof data === 'number' ? data : data?.byteLength ?? 0;
    const keep = (kind, object, size) => {
        if (!object) return;
        live[kind] += size-(sizes.get(object) ?? 0);
        sizes.set(object, size);
    };
    const slot = (gl, key, value) => {
        const slots = bound.get(gl) ?? new Map();
        bound.set(gl, slots);
        if (value !== undefined) slots.set(key, value);
        return slots.get(key);
    };
    const texel = (gl, format) => ({[gl.RGBA32F]: 16, [gl.R8]: 1, [gl.RG8]: 2, [gl.RGBA4]: 2, [gl.DEPTH_COMPONENT16]: 2})[format] ?? 4;

    for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) wrap(name, function(mode, a, b, c, d) {
        const n = name.startsWith('drawArrays') ? b : a;
        const copies = name === 'drawArraysInstanced' ? c : name === 'drawElementsInstanced' ? d : 1;
        add('draws');
        add('vertices', n*copies);
        // The city's sun map is the only depth pass this large.
        const box = slot(this, 'viewport');
        if (box && box[2] === box[3] && box[2] >= 1024) add('shadowDraws');
    });
    wrap('viewport', function(...box) { slot(this, 'viewport', box); });
    wrap('clear', function() {
        const box = slot(this, 'viewport');
        if (box && box[2] === box[3] && box[2] >= 1024) add('shadowPasses');
    });
    wrap('bindBuffer', function(target, buffer) { slot(this, target, buffer); });
    wrap('activeTexture', function(unit) { slot(this, 'unit', unit); });
    wrap('bindTexture', function(target, texture) { slot(this, `${slot(this, 'unit') ?? this.TEXTURE0}:${target}`, texture); });
    const texture = (gl, target) => slot(gl, `${slot(gl, 'unit') ?? gl.TEXTURE0}:${target}`);
    wrap('bufferData', function(target, data) {
        add('bufferUploads');
        add('uploadBytes', typeof data === 'number' ? 0 : bytes(data));
        keep('bufferBytes', slot(this, target), bytes(data));
    });
    wrap('bufferSubData', (target, at, data) => { add('bufferUploads'); add('uploadBytes', bytes(data)); });
    for (const name of ['texSubImage2D', 'texSubImage3D']) wrap(name, (...args) => { add('textureUploads'); add('uploadBytes', bytes(args.find(a => ArrayBuffer.isView(a)))); });
    wrap('texImage2D', function(target, level, format, w, h, ...rest) {
        add('textureUploads');
        add('uploadBytes', bytes(rest.find(a => ArrayBuffer.isView(a))));
        if (typeof h === 'number' && rest.length > 1) keep('textureBytes', texture(this, target), w*h*texel(this, format));
    });
    wrap('texImage3D', function(target, level, format, w, h, d, ...rest) {
        add('textureUploads');
        add('uploadBytes', bytes(rest.find(a => ArrayBuffer.isView(a))));
        keep('textureBytes', texture(this, target), w*h*d*texel(this, format));
    });
    wrap('texStorage2D', function(target, levels, format, w, h) { keep('textureBytes', texture(this, target), w*h*texel(this, format)*(levels > 1 ? 4/3 : 1)); });
    for (const [kind, name] of [['buffers', 'Buffer'], ['textures', 'Texture']]) {
        wrap(`create${name}`, null, () => { live[kind]++; });
        wrap(`delete${name}`, object => {
            if (!object) return;
            live[kind]--;
            keep(`${kind.slice(0, -1)}Bytes`, object, 0);
        });
    }
    wrap('getUniformLocation', () => add('uniformLookups'));
    wrap('useProgram', () => add('programSwitches'));
    wrap('bindFramebuffer', () => add('framebufferBinds'));
    wrap('readPixels', () => add('readbacks'));
    wrap('generateMipmap', () => add('mipmaps'));
    // Reading a program's state waits for its compiler.
    for (const name of ['getProgramParameter', 'getShaderParameter']) {
        const original = GL[name];
        GL[name] = function(...args) {
            const start = performance.now(), result = original.apply(this, args);
            add('compileWaitMs', performance.now()-start);
            return result;
        };
    }
    window.glProbe = {
        take() {
            const result = {...counts};
            for (const key in counts) delete counts[key];
            return result;
        },
        live: () => ({...live}),
    };
})();

// Browser half of the city audit. The audit server splices this into the
// viewer's closure, where the camera is X, Y, Z, angle, tilt and s.
window.auditCity = async (number, column, row, blocks=5) => {
    const side = 3200/blocks, w = 484, h = 400;
    const out = new OffscreenCanvas(4*(w+4), 24+3*(h+18)), g = out.getContext('2d');
    g.fillStyle = '#15181c';
    g.fillRect(0, 0, out.width, out.height);
    g.imageSmoothingQuality = 'high';
    const text = (s, x, y, size) => {
        g.font = `${size}px Menlo, monospace`;
        g.fillStyle = '#fff';
        g.fillText(s, x, y);
    };
    const x0 = Math.round(column*100/blocks), y0 = Math.round(row*100/blocks);
    text(`City ${number} · block ${column},${row} · tiles ${x0},${y0} to ${x0+100/blocks-1},${y0+100/blocks-1}`, 6, 17, 14);
    const cells = [['sprites', 45, 30], ...[0, 45, 90, 135, 180, 225, 270, 315].map(a => ['shaded', a, 30]),
        ['top', 90, 90], ['mesh', 45, 30], ['mesh', 225, 30]];
    spriteImage ??= await loadSprites();
    const index = id => modes.findIndex(b => b.id === id);
    cells.forEach(([kind, turn, lean], n) => {
        setMode(kind === 'sprites' ? index('sprites') : kind === 'mesh' ? index('mesh') : 0);
        fit = false;
        X = (column+.5)*side;
        Y = (row+.5)*side;
        Z = 40;
        angle = turn*Math.PI/180;
        tilt = lean*Math.PI/180;
        const wide = side*(Math.abs(Math.sin(angle))+Math.abs(Math.cos(angle)));
        s = Math.min(innerWidth/wide, innerHeight/(wide*Math.sin(tilt)+130*vertical(tilt)));
        window.renderStudy(null);
        const x = (n%4)*(w+4), y = 24+Math.floor(n/4)*(h+18);
        g.drawImage(kind === 'sprites' ? picture : city, x, y+14, w, h);
        text(`${kind === 'shaded' || kind === 'top' ? '3D' : kind} · ${kind === 'top' ? 'top' : turn+'°'}`, x+4, y+11, 12);
    });
    const name = `cities/${number}/${column}-${row}.jpg`;
    const blob = await out.convertToBlob({type: 'image/jpeg', quality: .9});
    const response = await fetch(`/save/${name}`, {method: 'POST', body: blob});
    if (!response.ok) throw Error(`Could not save ${name}`);
    return name;
};

// Close-up of one spot. x and y are tiles, z is a height in world units.
window.auditSpot = async (name, {at=[50, 50], z=30, yaw=45, pitch=30, span=8, mode='upscale'}) => {
    if (mode === 'sprites') spriteImage ??= await loadSprites();
    setMode(modes.findIndex(b => b.id === mode));
    fit = false;
    [X, Y, Z, angle, tilt, s] = [at[0]*32, at[1]*32, z, yaw*Math.PI/180, pitch*Math.PI/180, innerWidth/(span*32*Math.SQRT2)];
    window.renderStudy(null);
    const out = new OffscreenCanvas(innerWidth, innerHeight);
    out.getContext('2d').drawImage(mode === 'sprites' ? picture : city, 0, 0, out.width, out.height);
    await fetch(`/save/${name}`, {method: 'POST', body: await out.convertToBlob({type: 'image/jpeg', quality: .9})});
    return {file: name};
};

// Each fault as one row: sprites, 3D from the same angle, from behind, mesh.
window.auditRows = async (rows, name) => {
    spriteImage ??= await loadSprites();
    const w = 470, h = 333, out = new OffscreenCanvas(4*(w+4), rows.length*(h+24)), g = out.getContext('2d');
    g.fillStyle = '#15181c';
    g.fillRect(0, 0, out.width, out.height);
    g.imageSmoothingQuality = 'high';
    rows.forEach(({n, name, city: number, at, span}, r) => {
        const y = r*(h+24);
        g.font = '14px Menlo, monospace';
        g.fillStyle = '#fff';
        g.fillText(`City fault ${n} · ${name} · city ${number} at ${at} · sprites, 3D 45°, 3D 225°, mesh 45°`, 6, y+16);
        [['sprites', 45], ['upscale', 45], ['upscale', 225], ['mesh', 45]].forEach(([mode, turn], i) => {
            setMode(modes.findIndex(b => b.id === mode));
            fit = false;
            [X, Y, Z, angle, tilt, s] = [at[0]*32, at[1]*32, 40, turn*Math.PI/180, Math.PI/6, innerWidth/(span*32*Math.SQRT2)];
            window.renderStudy(null);
            g.drawImage(mode === 'sprites' ? picture : city, i*(w+4), y+22, w, h);
        });
    });
    await fetch(`/save/${name}`, {method: 'POST', body: await out.convertToBlob({type: 'image/jpeg', quality: .9})});
    return name;
};

# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow", "pycdlib"]
# ///
"""Pack authored inputs for the on-device battle baker. Never opens a CD."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from bake_battle3d import GROUND, ROOT, LIBRARY
from bake_live3d import Glb, maps


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    script = """
        import {modelsOf} from './props.js';
        import {wreckage} from './remains.js';
        const names = Array.from({length:100}, (_, i) => modelsOf(String(i).padStart(2, '0'))).flat();
        console.log(JSON.stringify([...new Set([...names, ...wreckage.map(([, name]) => name)])].sort()));
    """
    names = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', script], cwd=GROUND))
    textured = {}
    models = out / 'models'
    models.mkdir(exist_ok=True)
    for name in names:
        path = LIBRARY / f'{name}.glb'
        shutil.copyfile(path, models / path.name)
        glb = Glb(path)
        doc = glb.json
        images = maps(glb)
        m = next(m for m in doc['materials'] if m.get('pbrMetallicRoughness', {}).get('baseColorTexture'))
        pbr = m['pbrMetallicRoughness']
        spans = []
        for tex in (pbr['baseColorTexture'], pbr['metallicRoughnessTexture'], m['normalTexture']):
            image = doc['images'][doc['textures'][tex['index']]['source']]
            view = doc['bufferViews'][image['bufferView']]
            spans.append([path.stat().st_size - len(glb.data) + view.get('byteOffset', 0), view['byteLength']])
        textured[name] = [images['color'].width // 2, *spans]
    (out / 'pictures.json').write_text(json.dumps(textured))
    patches = {}
    for file in (ROOT / 'data/resource_patch/maps').glob('*/mapsector.xml'):
        patches[file.parent.name] = [
            [*(int(e.findtext('key/' + axis)) for axis in 'xyz'), int(e.findtext('value').split('_')[-1])]
            for e in ET.parse(file).findall('initial_grounds/entry')]
    (out / 'patches.json').write_text(json.dumps(patches))


if __name__ == '__main__':
    main(Path(sys.argv[1]))

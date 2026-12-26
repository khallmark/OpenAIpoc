"""Audit complete Git trees or reject new model sources relative to a base."""

import json
import re
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path


# These are modelling APIs used by this project, not general buffer or draw APIs.
PRIMITIVE = re.compile(
    r"\bnew\s+(?:\w+\s*\.\s*)?(?:Box|Sphere|Cone|Cylinder|Tube|Torus|Lathe|Capsule|"
    r"Dodecahedron|Icosahedron|Octahedron|Tetrahedron|Extrude|Plane|Ring|Circle)Geometry\s*\("
    r"|\b(?:k|kit|shape)\s*\.\s*(?:box|tube|ball|loft|face|prism|sheet|lathe)\s*\("
    r"|\b(?:m|shape|model|mesh|out)\s*(?:\.|->)\s*(?:quad|frustum)\s*\("
    r"|\b(?P<city>quad|frustum|block)\s*\("
    # City ring sections and Ground chair rails carry their authored profiles inline.
    r"|\b(?P<profile>rings\s*\(\s*(?:shape|m)\s*,[^,;()]+,|tube\s*\()[^,;()]+,\s*(?:\[\s*\[|\{\s*\{)"
    r"|\bplane\s*\(\s*\{[^}]+\}\s*,\s*\{"
    # A spherical direction becomes a mesh recipe when emitted as both position and normal.
    r"|\bvec3\s+(?P<point>\w+)\s*\(\s*-?\s*(?:\w+::)?cos\s*\(\s*(?P<lon>\w+)\s*\)\s*\*\s*"
    r"(?:\w+::)?sin\s*\(\s*(?P<lat>\w+)\s*\)\s*,\s*(?:\w+::)?cos\s*\(\s*(?P=lat)\s*\)\s*,\s*"
    r"(?:\w+::)?sin\s*\(\s*(?P=lon)\s*\)\s*\*\s*(?:\w+::)?sin\s*\(\s*(?P=lat)\s*\)\s*\)"
    r"(?=\s*;\s*vertex\s*\(\s*(?P=point)\s*,\s*(?P=point)\s*,)"
    r"|\bflat\s*\(\s*k\s*,\s*\[\s*\["
    r"|\b(?:lathe|makeBox|makeSphere|makeCylinder)\s*\("
    r"|\bmesh\s*\(\s*quad\s*=>|\bplanes\s*\(\s*\[\s*(?:\[\s*\[|0\s*,\s*1\s*,\s*2\s*\]\s*\.\s*map)"
    r"|\b(?:body\s*\(\s*out\s*,\s*(?:true|false)\s*,|turn\s*\(\s*out\s*,)\s*\[\s*\["
    r"|\bbuild\s*\(\s*\w+\s*,\s*(?:arms\s*\[|\[\s*\[\s*0\s*,\s*0\s*,\s*0\s*,)"
)
PACKED_PROP = re.compile(r'''\bpoints\s*:\s*['"][A-Za-z0-9+/=]{64,}['"]\s*,\s*faces\s*:''')
NON_CODE = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|`(?:\\.|[^`])*`|"(?:\\.|[^"\n])*"|'(?:\\.|[^'\n])*' ''', re.X)
# Map reconstruction and screen passes, reviewed call by call. Each may appear
# once in its own file. An edit, a copy or another call needs its own review.
REBUILT = {
    'tools/bake_character_studies.mjs': ('new T.PlaneGeometry(2,2)',),
    'tools/city-explorer/alien/terrain.mjs': (
        r"shape.quad(corner(0,0),corner(32,0),corner(32,32),corner(0,32),(a,b)=>paint(inset(a+16),inset(b+"
        r"16),z))",
        r"shape.quad([l-16,t-16,z],[r-16,t-16,z],[r-16,b-16,z],[l-16,b-16,z],deep?dark:(a,c)=>paint(inset("
        r"a+16),inset(c+16),rest),deep?material.rock:kind)",
        r"shape.quad([...A,high],[...B,high],[...B,next],[...A,next],[on(A,high),on(B,high),on(B,next),on("
        r"A,next)],material.lava)",
        r"shape.quad([...A,high],[...B,high],[...B,next],[...A,next],[uv(0,high),uv(1,high),uv(1,next),uv("
        r"0,next)],material.rock)",
    ),
}
MODEL = {'.obj', '.gltf', '.fbx', '.dae', '.stl', '.ply', '.3ds', '.usdz'}
# Four corners and paint, two square sections and sides, or a box and material.
CITY_ARGS = {'quad': 5, 'frustum': 9, 'block': 7}


def recipes(source):
    for match in PACKED_PROP.finditer(source):
        yield source.count('\n', 0, match.start()) + 1, match[0]
    code = NON_CODE.sub(lambda m: '\n' * m[0].count('\n') + ' ', source)
    for table in re.finditer(r'\bconst\s+arms\s*=\s*\{[^{}]*\}', code):
        for row in re.finditer(r'\w+\s*:\s*\[\s*\[[^:}]+?(?=,\s*\w+\s*:|\})', table[0]):
            yield code.count('\n', 0, table.start() + row.start()) + 1, ''.join(row[0].split())
    for match in PRIMITIVE.finditer(code):
        # Match the call, not its line: reformatting or editing adjacent code is fine.
        line = code.count('\n', 0, match.start()) + 1
        city = match['city']
        if (city or match['profile']) and code[:match.start()].rstrip().endswith(
                ('.', '->', '::', 'function', 'void')):
            continue
        start = code.index('(', match.start())
        depth, args = 0, 1
        for end in range(start, len(code)):
            if code[end] in '([{':
                depth += 1
            elif code[end] in ')]}':
                depth -= 1
                if not depth:
                    break
            elif depth == 1 and code[end] == ',':
                args += 1
            elif city and depth == 1 and code.startswith('...', end):
                # City spreads four corners into quad or an XY pair into frustum.
                args += {'quad': 3, 'frustum': 1, 'block': 0}[city]
        if city and args < CITY_ARGS[city]:
            continue
        yield line, ''.join(code[match.start():end + 1].split())


def additions(before, after, name=''):
    # Union, not sum: once merged, a reviewed call still counts only once.
    reviewed = Counter(''.join(call.split()) for call in REBUILT.get(name, ()))
    known = Counter(recipe for _, recipe in recipes(before)) | reviewed
    for line, recipe in recipes(after):
        if known[recipe] == 0:
            yield line, recipe
        else:
            known[recipe] -= 1


def git(*args):
    return subprocess.check_output(['git', *args]).decode()


SOURCE = {'.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.html', '.template',
          '.cpp', '.cc', '.c', '.h', '.hpp', '.mm'}
LIBRARY = 'tools/city-explorer/models/'
CHECKLIST = LIBRARY + 'checklist.json'


def missing_models(rows, paths):
    for row in rows:
        ids = list(row.get('looks', []))
        if row.get('model'):
            ids.append(row['model'])
            if row.get('damaged'):
                ids.append(row['model'] + '.damaged')
        for model in sorted(set(ids)):
            path = f'{LIBRARY}glb/{model}.glb'
            if path not in paths:
                yield 1, f"{row['key']}: missing {path}"


def checklist_errors(ref, paths):
    if CHECKLIST not in paths:
        return [(1, 'missing model checklist')]
    text = git('show', f'{ref}:{CHECKLIST}') if ref else Path(CHECKLIST).read_text()
    return list(missing_models(json.loads(text), paths))


def model_file(name):
    if name.startswith(('dependencies/', 'tests/')) or '/vendor/' in name:
        return False
    suffix = Path(name).suffix.lower()
    return suffix in MODEL or suffix == '.glb' or (
        suffix in SOURCE and '.test.' not in name and not name.endswith('.min.js'))


def glb_error(data):
    # Also cover archives and scenery outside the model library's validate.mjs.
    try:
        magic, version, size, length, kind = struct.unpack_from('<4sIII4s', data)
        if (magic, version, size, kind) != (b'glTF', 2, len(data), b'JSON') or length % 4:
            return 'invalid GLB header'
        end = 20 + length
        size, kind = struct.unpack_from('<I4s', data, end)
        if kind != b'BIN\0' or size % 4 or end + 8 + size != len(data):
            return 'invalid GLB binary chunk'
        doc = json.loads(data[20:end])
        buffer, = doc['buffers']
        if 'uri' in buffer or not 0 < buffer['byteLength'] <= size or size - buffer['byteLength'] > 3:
            return 'invalid or external GLB buffer'
        if any('uri' in image for image in doc.get('images', [])):
            return 'external GLB image'
    except (struct.error, ValueError, TypeError, KeyError):
        return 'malformed GLB'


def findings(name, data, before=''):
    suffix = Path(name).suffix.lower()
    if suffix in MODEL:
        yield 1, 'non-GLB model'
    elif suffix == '.glb':
        error = glb_error(data)
        if error:
            yield 1, error
    else:
        for line, recipe in additions(before, data.decode(), name):
            yield line, recipe[:90]


def inventory(ref, cache):
    # PR stacks share most blobs. Reviewed map calls depend on the path too.
    paths = set()
    with subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as reader:
        for entry in git('ls-tree', '-rz', ref).split('\0'):
            if not entry:
                continue
            meta, name = entry.split('\t', 1)
            paths.add(name)
            if not model_file(name):
                continue
            oid = meta.split()[2]
            if (name, oid) not in cache:
                reader.stdin.write((oid + '\n').encode())
                reader.stdin.flush()
                size = int(reader.stdout.readline().split()[2])
                data = reader.stdout.read(size)
                reader.stdout.read(1)
                cache[name, oid] = list(findings(name, data))
            yield name, cache[name, oid]
    yield CHECKLIST, checklist_errors(ref, paths)


def check(base, target=None):
    base = git('merge-base', base, target or 'HEAD').strip()
    old = set(git('ls-tree', '-rz', '--name-only', base).split('\0'))
    refs = [base, target] if target else [base]
    changed = git('diff', '--no-renames', '--name-only', '--diff-filter=AM', '-z', *refs).split('\0')
    if not target:
        changed += git('ls-files', '--others', '--exclude-standard', '-z').split('\0')
    if target:
        paths = set(git('ls-tree', '-rz', '--name-only', target, LIBRARY).split('\0'))
    else:
        paths = {str(p) for p in Path(LIBRARY + 'glb').glob('*.glb') if p.is_file()}
        if Path(CHECKLIST).is_file():
            paths.add(CHECKLIST)
    for line, error in checklist_errors(target, paths):
        yield CHECKLIST, line, error
    for name in changed:
        path = Path(name)
        if not model_file(name):
            continue
        before = git('show', f'{base}:{name}') if name in old and path.suffix.lower() in SOURCE else ''
        after = subprocess.check_output(['git', 'show', f'{target}:{name}']) if target else path.read_bytes()
        for line, recipe in findings(name, after, before):
            yield name, line, recipe


if __name__ == '__main__':
    if sys.argv[1:2] in (['--audit'], ['--report']):
        cache = {}
        failed = False
        for ref in sys.argv[2:] or ['HEAD']:
            files = dict(inventory(ref, cache))
            count = sum(map(len, files.values()))
            models = sum(name.lower().endswith('.glb') for name in files)
            print(f'{ref}: {len(files)} files, {models} GLBs, {count} findings')
            for name, issues in files.items():
                # Inherited recipes are visible in CI while their owners migrate them.
                # Broken containers and missing checked-in variants always block.
                if issues and (sys.argv[1] == '--audit' or name == CHECKLIST or name.lower().endswith('.glb')):
                    failed = True
                for line, issue in issues:
                    print(f'{name}:{line}: {issue}')
        sys.exit(int(failed))
    if len(sys.argv) not in (2, 3):
        sys.exit('Usage: python3 tools/check_model_sources.py BASE [TARGET] | --audit [REF ...] | --report [REF ...]')
    errors = list(check(*sys.argv[1:]))
    for name, line, recipe in errors[:20]:
        print(f'{name}:{line}: {recipe}')
    if errors:
        sys.exit(f'{len(errors)} new model source(s). Author geometry in GLB; see docs/glb-migration.md.')

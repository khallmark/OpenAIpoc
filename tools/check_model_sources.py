"""Reject new authored mesh recipes, without grandfathering whole legacy files."""

import re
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
    r"|\bplane\s*\(\s*\{[^}]+\}\s*,\s*\{"
    # A spherical direction becomes a mesh recipe when emitted as both position and normal.
    r"|\bvec3\s+(?P<point>\w+)\s*\(\s*-?\s*(?:\w+::)?cos\s*\(\s*(?P<lon>\w+)\s*\)\s*\*\s*"
    r"(?:\w+::)?sin\s*\(\s*(?P<lat>\w+)\s*\)\s*,\s*(?:\w+::)?cos\s*\(\s*(?P=lat)\s*\)\s*,\s*"
    r"(?:\w+::)?sin\s*\(\s*(?P=lon)\s*\)\s*\*\s*(?:\w+::)?sin\s*\(\s*(?P=lat)\s*\)\s*\)"
    r"(?=\s*;\s*vertex\s*\(\s*(?P=point)\s*,\s*(?P=point)\s*,)"
    r"|\bflat\s*\(\s*k\s*,\s*\[\s*\["
    r"|\b(?:lathe|makeBox|makeSphere|makeCylinder)\s*\("
    r"|\bbuild\s*\(\s*\w+\s*,\s*(?:arms\s*\[|\[\s*\[\s*0\s*,\s*0\s*,\s*0\s*,)"
)
PACKED_PROP = re.compile(r'''\bpoints\s*:\s*['"][A-Za-z0-9+/=]{64,}['"]\s*,\s*faces\s*:''')
NON_CODE = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|`(?:\\.|[^`])*`|"(?:\\.|[^"\n])*"|'(?:\\.|[^'\n])*' ''', re.X)
# Surfaces rebuilt from original map data, reviewed call by call. Each may appear
# once in its own file. An edit, a copy or another call needs its own review.
REBUILT = {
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
    for match in PRIMITIVE.finditer(code):
        # Match the call, not its line: reformatting or editing adjacent code is fine.
        line = code.count('\n', 0, match.start()) + 1
        city = match['city']
        if city and code[:match.start()].rstrip().endswith(('.', '->', '::', 'function', 'void')):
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
    known = Counter(recipe for _, recipe in recipes(before)) | Counter(REBUILT.get(name, ()))
    for line, recipe in recipes(after):
        if known[recipe] == 0:
            yield line, recipe
        else:
            known[recipe] -= 1


def git(*args):
    return subprocess.check_output(['git', *args]).decode()


# Moving a building recipe into its family must remove that exact call from
# the old file. Keep separate counts for each language and every other file.
CITY_SPLIT = (
    {'tools/city-explorer/' + stem + '.js'
     for stem in ('modules', 'buildings', 'districts', 'slums', 'offices', 'citylandmarks')},
    {'game/ui/tileview/city' + stem + '.cpp'
     for stem in ('modules', 'buildings', 'architecture', 'districts', 'slums', 'offices', 'landmarks')},
)


def moved_recipes(changes):
    removed = Counter()
    pending = []
    for name, before, after in changes:
        removed.update(Counter(r for _, r in recipes(before)) - Counter(r for _, r in recipes(after)))
        pending.extend((name, line, r) for line, r in additions(before, after, name))
    for name, line, recipe in pending:
        if removed[recipe]:
            removed[recipe] -= 1
        else:
            yield name, line, recipe[:90]


def check(base, target=None):
    base = git('merge-base', base, target or 'HEAD').strip()
    old = set(git('ls-tree', '-rz', '--name-only', base).split('\0'))
    refs = [base, target] if target else [base]
    changed = git('diff', '--no-renames', '--name-only', '--diff-filter=AM', '-z', *refs).split('\0')
    if not target:
        changed += git('ls-files', '--others', '--exclude-standard', '-z').split('\0')
    for group in CITY_SPLIT:
        # Only credit moves during the split. Later changes use per-file accounting.
        if not (group.intersection(changed) - old):
            continue
        deleted = git('diff', '--no-renames', '--name-only', '--diff-filter=D', '-z', *refs).split('\0')
        changes = []
        for name in sorted(group.intersection(changed + deleted)):
            before = git('show', f'{base}:{name}') if name in old else ''
            after = ''
            if name not in deleted:
                after = git('show', f'{target}:{name}') if target else Path(name).read_text()
            changes.append((name, before, after))
        yield from moved_recipes(changes)
        changed = [name for name in changed if name not in group]
    for name in changed:
        path = Path(name)
        if not name or name.startswith(('dependencies/', 'tests/')) or '/vendor/' in name:
            continue
        if path.suffix.lower() in MODEL:
            yield name, 1, 'non-GLB model'
        elif path.suffix in {'.js', '.mjs', '.ts', '.html', '.template', '.cpp', '.cc', '.h', '.hpp'}:
            if '.test.' in name or name.endswith('.min.js'):
                continue
            before = git('show', f'{base}:{name}') if name in old else ''
            after = git('show', f'{target}:{name}') if target else path.read_text()
            for line, recipe in additions(before, after, name):
                yield name, line, recipe[:90]


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit('Usage: python3 tools/check_model_sources.py BASE_REF [TARGET_REF]')
    errors = list(check(*sys.argv[1:]))
    for name, line, recipe in errors[:20]:
        print(f'{name}:{line}: {recipe}')
    if errors:
        sys.exit(f'{len(errors)} new model source(s). Author geometry in GLB; see docs/glb-migration.md.')

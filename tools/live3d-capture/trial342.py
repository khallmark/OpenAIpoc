import re
def ours(p,fix=lambda s:s,both=False):
    s=open(p).read()
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',lambda m:m[1]+(m[2] if both else ''),s,flags=re.S)
    s=fix(s); assert '<<<<' not in s; open(p,'w').write(s)
def sh(s):
    a="Function('window', 'nearbyGLSL', declarations + '\\nreturn {vs,fs,project:sunlight+projection}')"
    assert s.count(a)==1; return s.replace(a,a.replace("'nearbyGLSL', ","'nearbyGLSL', 'sites', "))
def cm(s):
    a='if(NOT APPLE AND EXISTS "${city_dir}/craft.js")'; assert s.count(a)==1
    return s.replace(a,'if(NOT APPLE AND EXISTS "${city_dir}/models/legacy-craft.glb")')
ours('game/ui/CMakeLists.txt',cm); ours('tools/bake_viewer_shaders.mjs',sh); ours('tools/city-explorer/.gitignore',both=True)

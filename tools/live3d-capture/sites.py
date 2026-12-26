import re
p='tools/bake_viewer_shaders.mjs'; t=open(p).read()
n=0
def f(m):
    global n; n+=1
    assert "'sites'" in m[1] and m[1].count('\n')<7,m[1]
    return '    // Only the Alien Dimension has a list of sites. The native renderer draws the city.\n'+re.sub(r"Function\('window', 'nearbyGLSL', (?!'sites')",r"Function('window', 'nearbyGLSL', 'sites', ",m[2],count=1)
t=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',f,t,flags=re.S); open(p,'w').write(t); print('resolved',n)

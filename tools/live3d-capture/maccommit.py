import subprocess as S, re
def git(*a,i=None): return S.run(['git',*a],input=i,capture_output=True,text=True,check=True).stdout
def stage(p,t):
    h=git('hash-object','-w','--stdin',i=t).strip(); git('update-index','--cacheinfo',f'100644,{h},{p}')
P='game/ui/CMakeLists.txt'; cur=open(P).read(); old=git('show',f'HEAD:{P}')
i=cur.index('			set(live_shaders'); j=cur.index('			target_include_directories(OpenApoc_Live3d')
a=old.index('			add_custom_command(OUTPUT "${model_shaders}"'); b=old.index('			target_include_directories(OpenApoc_Live3d')
stage(P,cur[:i]+'			file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/live3d")\n'+old[a:b]+cur[j:])
P='game/ui/tileview/citygl.cpp'; cur=open(P).read(); old=git('show',f'HEAD:{P}')
k=cur[cur.index('#ifdef __APPLE__'):cur.index('#endif',cur.index('#ifdef __APPLE__'))+7]
l='		display = eglGetDisplay(EGL_DEFAULT_DISPLAY);\n'; assert old.count(l)==1; stage(P,old.replace(l,k))
P='docs/solutions/native-tile-renderer.md'; cur=open(P).read(); old=git('show',f'HEAD:{P}')
k=cur[cur.index('macOS has no EGL'):cur.index('Copy `build/mods/live3d`')]; stage(P,old.replace('Copy `build/mods/live3d`',k+'Copy `build/mods/live3d`',1))

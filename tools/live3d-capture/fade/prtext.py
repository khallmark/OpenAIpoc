p='.amp/in/orb-backup/fade-pr.md'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
r("On this branch (develop e9587a9cc):\n","On the last commit, e59f0854d:\n\n- [x] `test_city_explorer` with the case \"What hides a followed vehicle\", `test_tile_renderer`\n- [x] 1200 ticks in Classic and in 3D while following a car behind towers: 301 updates and the final save match\n- [x] Clicks while following, at two places and seven camera views: 504 of 512 on scenery and 84 of 84 on the car hit what the picture shows\n- [x] The wall end beside a faded gate from two sides, and a drive through a gate with shading on\n\nOn d2aa0a8db, before the fix for the dark wall end:\n")
i=s.index("On d2aa0a8db, before"); h,t=s[:i],s[i:]
for l in ['- [x] `test_city_explorer` with the case "What hides a followed vehicle", `test_tile_renderer`\n','- [x] 1200 ticks in Classic and in 3D while following a car behind towers: 301 updates and the final save match\n']:
    assert t.count(l)==1; t=t.replace(l,'')
s=h+t
r("- The 50 missed scenery clicks land","- The missed scenery clicks land")
r("A small notch can show where a faded stretch of wall meets a solid one.","A small notch or dark dash can show at the wall's red stripe where a faded stretch meets a solid one.")
r("The fix for the dark wall end came later and is not measured.","The fix for the dark wall end came later and is not measured. It adds up to two map reads per pixel while a model is faded.")
open(p,'w').write(s)

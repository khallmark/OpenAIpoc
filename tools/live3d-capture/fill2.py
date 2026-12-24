p='.amp/in/orb-backup/pr-live3d-new.md'; t=open(p).read(); U='https://ampcode.com/user-content/artifacts/'
def one(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
one('@@CLICKS@@',"""- In the street view, 254 of 254 Go To clicks on level road hit the tile shown, give or take one tile. All 59 of those orders that could be repeated in Classic were the same.
- At the classic angle, 44 of 46 clicks at the same screen points gave the same order in 3D and Classic. The other two differ by one and two tiles.""")
one("- The Mac has built 2972a2020, the last commit, but has not run it. That commit only changes which eight lights are drawn.","""- The last commit, 2972a2020, also ran on the Mac: a Valkyrie flight at dusk at 114 frames a second. Without the mod, or with the mod but without `--Game.TileRenderer=live3d`, the City stays Classic there.""")
one("**A building that collapses in that view** keeps",f"""**The final version on the Mac**, at 2972a2020

![A Stormdog crossing the overpass while the camera turns]({U}9b89b89e3f6488854d515242ed99bf166b9d74548d0d9044195f11e7642512a9-mac-street-2972.gif)

[Video, MP4]({U}4a9966af14846dd0d977ed50478ecc202120a2b786b487569c12f508d2b2fa31-mac-street-2972.mp4)

![A Valkyrie at dusk, lighting the warehouse]({U}0b9d0c602f81e4dcc6b29d51a0fb04bb3f9541b378aac21432dc594182713d7d-mac-valkyrie-2972.jpg)

**The reloaded drive in the street view** on Linux, sped up twice

![The Stormdog driving through the street view]({U}171ddc15dbf8e31b638c6e07968c32a3ec89f602d415b65798f00bf69b6c9fdf-street-drive.gif)

[Video, MP4]({U}871f7368b8b9026553284037b3ab7650858aacd159520ef6730af750cb28de1f-street-drive.mp4)

**A building that collapses in that view** keeps""")
one("- In the lowered area some tubes","- A followed car is hidden while it drives under a gate in the city wall. The fade should fix that.\n- In the lowered area some tubes")
open(p,'w').write(t)

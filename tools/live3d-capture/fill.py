t=open('.amp/in/orb-backup/pr-live3d-new.md').read()
i=t.index('M2 Max at 1728x1080, median'); j=t.index('## Testing')
t=t[:i]+"""M2 Max at 1728x1080, middle of three runs, at 1a4b4b5f2. Every view ran at 108 to 120 frames a second and none fell back to Classic.

| View | Still, ms | Turning, ms |
| --- | --- | --- |
| Classic angle, zoom 0.25 | 4.6 | 8.1 |
| Classic angle, zoom 1 | 4.6 | 7.5 |
| Classic angle, zoom 6 | 3.7 | 5.6 |
| Street, zoom 6 | 3.9 | 6.5 |
| Street, zoom 12 | 3.8 | 5.8 |

The slowest frame, while turning at street level, took 30 ms.

"""+t[j:]
t=t.replace('@@PROOF@@',"""Both views ran the same saves and orders. Every update was compared, including random numbers, and so were the final saves.

| Run | Updates compared | Result |
| --- | --- | --- |
| Stormdog drive up to the mid-route save | 404 | Identical |
| The rest of the drive after reloading that save | 2,598 | Identical |
| Building collapse | 721 | Identical |
| Stormdog drive on an M2 Max Mac, at 1a4b4b5f2 | 5,001 | Identical |
| Valkyrie flight, on an earlier build (600239a17) | 901 | Identical |

The first three ran on this branch rebased onto `develop` at 31d6bfe7e.""")
t=t.replace('@@TESTS@@',"""- All 84 tests pass on Linux, on this branch rebased onto `develop` at 31d6bfe7e, and on the Mac at 1a4b4b5f2.
@@CLICKS@@
- With no model pack, or an old one, the view stays Classic and the log says why (checked at 99d2edd08).
- The Mac has built 2972a2020, the last commit, but has not run it. That commit only changes which eight lights are drawn.""")
U='https://ampcode.com/user-content/artifacts/'
open('.amp/in/orb-backup/pr-live3d-new.md','w').write(t)

# Release notes draft (collected as work lands; shorten before the draft release)

## Economy and bases (#570, landed 4db3af0de to a3aceb7e1; reported by its thread, not yet played in a round)
- Hostile organisations can now also raid bases you buy during a game. Whoever is in a base defends it.
- Broken building parts are billed.
- Workshops and repair bays run at the original's rate.
- Three options now start off, and players can turn them back on: "Allow nearby vehicles to pick up loot", "Transtellar checks relationship when buying items" and "Call existing transport instead of spawning them".
- Full list: artifact "Economy parity results" (139a8406-dafa-44b9-945f-d4805d9841d2).

## Aliens (#557)
- The Overspawn walks through the city. Destroying one makes its autopsy researchable (#576).

## Waiting to land
- #580 (merged): incursions come about twice as often in normal play, as in the original. Kevin can veto.

## Destruction
- #562 (landed 64069639e, in round 7): battle walls and floors fall by the original's rules. On by default; the OriginalCollapse option turns it off.
- #563 (waiting): the same in the web viewer.
- #574 and #592 (landed; #592 at 3928b85aa): city buildings fall floor by floor in 3D and Classic, damage what they hit and leave rubble. Same option. Picture: .amp/in/artifacts/fix592/before-after.jpg.
- #585 (landed 57e2c533e, after round 9): after buying a second base, hiring could stop at every base for good. Fixed, also in older saves.
- #581 (merged): 8,622 dead trees stand in and around ruined Toronto, each at its real place.
- #587 (landed f4642257d, after round 9): battles feel different. Beaten alien squads run for an exit instead of fighting to the last, and nobody shoots through a nearer enemy. Fire and smoke, turn based stamina, morale, base turrets, sight and cloaking, aiming, throwing and psionics follow the original too. Full list: artifact "Battle rules comparison" (d1ba8948-a557-4a73-a2fd-0d63fd4de813). Kevin can veto.

## Things break into real pieces
- #603 (landed c4cd20b2a): in 3D battles, walls, floors and furniture break into pieces by material. Needs the new debris.dat, made by bake_battle_models.py.
- #596 (landed 04424d041): the same on every battle map in the web viewer.
- #606 (landed cd917f0cc): the web viewer's model files are smaller. The look does not change; its owner compared eight views.

## Decided to leave out
- #589 (mods can filter the picture or draw the maps) and #590 (separate 3D mod): drafts, after this release. My choice, Kevin can overrule.

## Models and battles
- #608 (landed f89436e45): Poppers lay smoke only while X-COM can see them, as in TACP.EXE. Its owner measured 169 smoking tiles instead of 869 after 44 s.
- #611 (landed 08b57716b, played in round 14; replaces #599): every building, plant and tube of the human city is a Blender model, in the game and on the web.
- #610 (landed b79c75618, played): damaged alien buildings show flesh, pulp or broken stone where they are cut. Pictures: .amp/in/artifacts/round15/.
- #613 (landed 58e909e02, played in round 16; replaces #595): 657 models for battle walls, stairs, machines, plants, UFO hulls and craft, and brighter rooms. Battle packs must be baked again. Pictures: .amp/in/artifacts/round16/.
- #615 (passed in round 20, not merged yet; replaces #612): 82 wreck models, so destroyed things leave the right wreck, eight damaged craft, 112 repairs. Pictures: .amp/in/artifacts/round20/*-blast.jpg.
- #617 (passed on top of round 20, not merged yet): stunned City craft are darker, and wrecked ones use their damaged model. A crashed Phoenix still shows its flat picture. Pictures: .amp/in/artifacts/round20/craft-3d.jpg and craft-classic.jpg.
- #616 (passed in round 20, not merged yet; replaces #614): outdoor 3D battles follow the clock. Before, noon looked like night. Pale haze on large maps and nearly black bushes at noon are look questions. Picture: .amp/in/artifacts/round20/noon-crash-site.jpg.
- First full 3D battle fought to its end in round 16: 16 of 17 soldiers left.

## City air combat (#605, landed e9275919e; reported by the money thread)
- UFOs aim as in the original, and shots that miss fly about half as far. A lost defence costs 669 points on average in eight simulated visits, down from 838: buildings 238 (was 538), lost craft 431 (was 300).
- Control modules now make a craft's aim worse, as a bug in the original does. Kevin can veto.
- At the fastest speed the game now stops when UFOs arrive (#597, landed a0a24be1a).
- Difficulty measured before #605: attacking five UFOs with four light fighters is worse than leaving them alone.

## Collapse freeze
- #609 (landed 715442598): the first big collapse in 3D froze for 10.5 s with software graphics, 1.25 s after the fix (owner's test, empty Mesa cache). My own timings used a warm ~/.cache/mesa_shader_cache_db, so they do not show a first collapse. Real graphics card untested.
- #605 fight proof (merger, e9275919e): Classic and 3D, 300 simulated seconds each, two mid-fight reloads each, no crash. Building penalty -386 at 300 s.

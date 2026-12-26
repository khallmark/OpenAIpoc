# Paint for damaged alien buildings

In the native live 3D view, `AlienCity::build()` closes a cut with faces of the original hit shapes and paints them
with the original sprites. This work replaces that paint with paint from `models/cuts.glb`. The web viewer never shows
damage.

## What works

- `source/cuts.py` makes `models/cuts.glb`: broken stone, red flesh, green pulp and the teal tissue of tubes. Nothing
  uses them yet.
- The way to damage chosen parts in the native game works, see below.

From reading the code:

- Only rock, tubes, pillars and organisms can show a cut. Plants, crystals, mushrooms and loose stones are `Loose` in
  `AlienPart`, and `build()` never exposes their neighbours. A destroyed plant turns into rock tile 46, or uncovers the
  rock below it.
- The level ground is painted from the original sprites in the intact scene, too: `ground.glb` holds no picture.

## What is left

1. Pictures of the damage as it looks now.
2. (done) `source/cuts.py` and `models/cuts.glb`: flesh for organisms and tubes, broken stone for rock and tiles 45, 46, 630
   and 631, and the same stone for pillars, whose outer paint is as grey as the ground.
3. Bake the paint into `city-alien.bin`, after all other paint so that the rest of the sheet stays as it is, and tell the
   game where it lies.
4. Let the alien shader paint the cut faces from it by their place in the world. One projection for all directions,
   as the sprites have it, leaves no seam between cells or at corners.
5. Remove `CityMesh::unroll()`.
6. Compare the same damage before and after, falling parts, the intact city, the human city and Classic.
7. Merge the fix for vanishing city buildings (`tileplugin.cpp`) once it lands, and check that alien parts still fall.

## Build and test in the native game

Build the game and the `OpenApoc_Live3d` module, and bake the scene:

```sh
cd tools/city-explorer
uv run alien/extract.py /path/to/cd.iso           # once, writes build/alien/map.bin
node alien/bake.mjs build/alien/map.bin /tmp/out  # writes /tmp/out/city-alien.bin
```

Copy `city-alien.bin` over the one in the `live3d` mod folder. Start the game with `--Game.TileRenderer=live3d`,
`--Framework.Harness.Enable=1` and a save that opens in the Alien Dimension. `gs view3d` must report `active=1`.

The game has no command that destroys a part. For the test only, add this to `introspectGameState()` in
`game/state/gamestateintrospect.cpp`, before `if (q == "time")`, with `<cstdio>` and `game/state/city/scenery.h`
included. Do not commit it.

```cpp
if (q.size() > 6 && q.substr(0, 6) == "break ")
{
	int x = 0, y = 0, z = 0;
	std::sscanf(q.c_str() + 6, "%d %d %d", &x, &y, &z);
	std::vector<sp<Scenery>> hit;
	for (auto &sc : state.current_city->scenery)
		if (sc->initialPosition == Vec3<int>{x, y, z} && sc->isAlive() && sc->tileObject)
			hit.push_back(sc);
	for (auto &sc : hit)
		sc->die(state, false);
	return format("broken={0}", hit.size());
}
```

`python3 tools/oa_harness.py "gs break X Y Z"` then destroys a part as a shot does. Game tiles are map cells plus
20, 20 and 1. These map cells show each kind of cut:

| Part | Map cells |
| --- | --- |
| Organisms | 83,49,5 and 82,49,6; 75,26,5 and 76,26,4 |
| Rock | 92,83,7; 92,83,6; 93,83,6; 93,83,5; 93,84,6; 93,84,5; 93,82,6 |
| Plants | 52,29,1; 53,29,1; 52,30,1; 53,30,1 |

Let the game run until nothing falls, then wait a second: the view builds the city again only after a collapse.
`gs save FILE` keeps the damage, so that a later build can show exactly the same.

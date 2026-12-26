# Paint for damaged alien buildings

In the native live 3D view, `AlienCity::build()` closes a cut with faces of the original hit shapes and paints them
with the original sprites. This work replaces that paint with paint from `models/cuts.glb`. The web viewer never shows
damage.

## What works

- `source/cuts.py` makes `models/cuts.glb`: broken stone, red flesh, green pulp and the teal tissue of tubes. Pillars
  share the stone, because their outer paint is as grey as the ground.
- The bake adds that paint after the rest of the sheet and lists its places as `cuts` in the scene's information. This
  adds 0.17 MB to `city-alien.bin`.
- `cutOf()` in `terrain.mjs` says which tile shows which inside. The shader baker hands that to the game as `alienCuts`.
- `CityMesh::expose()` gives a cut face its paint instead of its sprite, and the alien shader spreads it by its place in
  the world. `CityMesh::unroll()`, which held the sprites, is gone.
- The game module builds with this. It needs a new `city-alien.bin`: with the committed one it reports "No paint for
  damage" and falls back to Classic.

From reading the code:

- Only rock, tubes, pillars and organisms can show a cut. Plants, crystals, mushrooms and loose stones are `Loose` in
  `AlienPart`, and `build()` never exposes their neighbours. A destroyed plant turns into rock tile 46, or uncovers the
  rock below it.
- The level ground is painted from the original sprites in the intact scene, too. That is meant to stay.

## What is left

1. Compare the same damage before and after, falling parts, the intact city, the human city and Classic.
2. Bake `scenes/city-alien.bin`. The lead thread does this last.
3. Merge the fix for vanishing city buildings (`tileplugin.cpp`) once it lands, and check that alien parts still fall.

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

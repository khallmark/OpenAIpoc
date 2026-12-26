**Damaged alien buildings in the native 3D City now show flesh, pulp, tube tissue or broken stone where they are cut open.** Before, the game closed the cuts with the original sprites. This is the last Alien Dimension model PR.

![The same damage before and after: Sleeping Chamber, Dimension Gate, rock, pillar with a tube, and plants. Fog is off](https://ampcode.com/user-content/artifacts/81f65c120e9b2015bdfa87676e54904200ec662e7b7dec6e4dc41a92e320efed-ae4187c6-file.jpeg)

![A damaged Sleeping Chamber at four moments of its fall, with its new paint](https://ampcode.com/user-content/artifacts/74b25af9de93a5c14e462bb3fb1a8098822b3ebff8f49f19f6ba21843837d9fe-9e1d6598-file.jpeg)

## What changes

- The paint comes from a new model, `cuts.glb`, made by a Blender script. The bake adds it to `city-alien.bin`.
- What a shot hits and how a building falls stay the same. Only the paint of the cut faces changes.
- The web viewer never shows damage, so it looks the same.

```diff
-	whole.unroll(palette);
+	if (int(whole.scene.cuts.size()) <=
+	    *std::max_element(std::begin(alienCuts), std::end(alienCuts)))
+		throw std::runtime_error("No paint for damage in " + file);
```

**The game module and `city-alien.bin` must come from the same build.** With an older scene file, the module reports "No paint for damage" and the Alien Dimension falls back to the Classic view.

## For whoever merges this

1. Rebase-merge when the checks pass. Do not squash.
2. If `tools/city-explorer/scenes/city-alien.bin` conflicts, do not pick a side. Bake it again, with your own disc image, from `tools/city-explorer`:

   ```sh
   uv run alien/extract.py /path/to/cd.iso
   node alien/bake.mjs build/alien/map.bin /tmp/bake
   gunzip < /tmp/bake/city-alien.bin | sha256sum
   # 4ae7f645c806248c54703985b9a13dbced796a84d17b585231eb68444e834b70, unless an alien model or the baker changed
   ```

## Checks

- **Second agent:** it compared this PR with develop in the native game and found no defect that should hold it.
- **Intact city:** with time stopped, four views were compared before and after. Close up, no pixel differs by more than 1 of 255. In the two far views about 30 of 655,360 pixels differ by more than 8, and none by more than 18, because the paint lies in another place on its sheet.
- **City file:** all shapes, placements and existing paint are unchanged. It grows from 12.87 to 13.05 MB.
- **Falling parts:** gate, rock, pillar, tube and disc parts, up to 83 at once, were drawn from the models and never from a sprite.
- **Human city:** its shaders come out byte for byte the same.

## Known limits

- Some cut faces stand out past the model's skin, and a gap about one unit wide shows at rock cuts. The cuts follow the original hit shapes, and both were there before.
- Until everything has landed, a hole shows where a falling part was, and falling parts are hollow. Develop does the same.
- Explosions and smoke are still sprites.
- Not checked: frame rate, and a real graphics card. All native pictures come from the software renderer.

Part of AI-1698

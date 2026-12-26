**Merge order: none. #584 is on develop, and this PR needs nothing else.** This finishes the intact Alien Dimension city: the Food Chamber gets its remodeled pod, the Alien Farm's eyes get the city sprite's color, and a gap under the Dimension Gates' rear tube is closed.

![Food Chamber: sprite, old model and new model without light, then old and new in the city's light](https://ampcode.com/user-content/artifacts/f721661bfbd087f32eb0262542f10a0777e527827bb854bc53125a96fc3561e1-followup-food-pod.jpg)

![Alien Farm: the sprite, the blue eyes from #584 and the new eyes, in flat light and in the city's light without fog](https://ampcode.com/user-content/artifacts/25df121e1ed240f711303659195ff3ecdc0a0fb900a4721da598fcab26cadd46-followup-farm-eyes.jpg)

![Dimension Gate from below and behind: the gap in #584 on the left, closed on the right](https://ampcode.com/user-content/artifacts/ace8118d487ac0a169d2c300c5e19b8967afb7da081261db4b9122bbd66df5ce-followup-gate-foot.jpg)

## For Kevin: the Food Chamber's veins

The city sprite shows only a few red specks on the pod. The UFOpaedia picture shows red veins and a crease, so the model keeps both, painted more quietly than in the picture. Say so if you want them gone.

## Flight

- **Food Chamber:** no route closes for hulls 5, 17 or 21. One leg for hull 5 is newly blocked, by about 0.03 units.
- **Gate:** of 40,000 test legs per hull near the tubes, none is newly blocked for hulls 17 and 21. For hull 5, 7 legs are, all with both ends inside the closed heads, where no craft can get. No place is cut off, and all three portals are still reached.
- **Farm:** only paint changed.

## For whoever merges this

1. Rebase-merge when the checks pass. Do not squash.
2. If `tools/city-explorer/scenes/city-alien.bin` conflicts, do not pick a side. Bake it again, with your own disc image, from `tools/city-explorer`:

   ```sh
   uv run alien/extract.py /path/to/cd.iso
   node alien/bake.mjs build/alien/map.bin /tmp/bake
   gunzip < /tmp/bake/city-alien.bin | sha256sum
   # 663a208dd07f63e9b172336324fee568801e08cc2b0df1c01bbb96cd0172a24d, unless an alien model or the baker changed
   ```

## Checks

- An agent other than the author checked each change against the original pictures and passed it. All three were also checked in the native game's live 3D.
- `check_model_sources.py` passes, and so do the 36 viewer tests that the alien scene can affect.
- The scene grows from 12.65 to 12.87 MB.

## Known limits

- **Food Chamber:** faint rings show on the crown in flat light. The city's light almost hides them.
- **Alien Farm:** close up, the flat faces of the eyes show a little more than before, because the paint is lighter.
- **Ground:** its shapes come from `ground.glb`, but its paint still comes from the original sprites on the player's own disc.
- **Damaged buildings** in native live 3D still use original sprites. A separate PR will replace them.

Part of AI-1698

The walkways of the Alien Dimension city now look like the original's: dark green hide with a pale net and thin yellow hoops. They are the first of twelve groups of models remodeled in Blender.

![Walkway tubes before and after, in the viewer's normal fog and light](https://ampcode.com/user-content/artifacts/f15b42cc58ddcfb9846a0cb7fe653ce18d163889a4403a0071c8351bbd0fc406-tubes-before-after.jpg)

**Beside the original sprite, without fog**

![Original sprite and the new tubes, on a bend and over a pillar](https://ampcode.com/user-content/artifacts/3e1bec516afb1bca769f2ae712d463228f4fcea1c5e6c6935f2b5041c508a6fb-tubes-beside-original-sprite.jpg)

**In the native live 3D game**

![The new tubes in the native game, from four places](https://ampcode.com/user-content/artifacts/11e343bab64ddeefa11492ace7f62f76981fab127ac13cc54b2e2b7c640283fa-tubes-native-game.jpg)

## Commits

1. **`fix(alien)`: bake the lava streams as they shipped.** Since #498, a full bake of the city no longer gave the shipped scene. It moved some stream banks by up to 2.7 units and turned some currents. The baker now gives the shipped currents exactly, and no height differs by more than 1/128 unit. Every later model needs a fresh bake, so this comes first.
2. **`feat(alien)`: model the walkway tubes in Blender.** This replaces the eleven tube models. `alien/source/tubes.py` writes them, and `.gitignore` now lets such scripts into Git.

## What it changes for players

- **Look:** only the 232 tube placements change. The net's exact lines, the far side and underside of the hoops, and the dark mouth on `tube/end` are inferred because the sprites do not show them.
- **Flight in the web viewer:** the new skin lies inside the old one. Of 58,614 test legs, none is newly blocked and 131 newly pass.
- **Size:** `city-alien.bin` grows from 8.32 to 8.55 MB.

## Checks

- A bake with the old and new packs differs only in the tubes.
- The viewer build and 33 of its browser tests pass locally, including `alien.test.mjs` and `flight.test.mjs`.
- [x] A second agent checked this version: it matches the sprites, every tube-to-tube join is closed, and it draws correctly in the viewer, in Enhanced and in the native live 3D game. In its own 180,000 test legs, none is newly blocked and 124 newly pass.
- Not checked: the native game's own flight mode, and flicker while the camera moves.

Part of AI-1698

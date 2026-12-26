# Plan: finish weapon, fire and smoke effects in the live 3D battle

Status: steps 8a and 8b are done on `khallmark/live3d-battle-effects`, with
`tests/test_battle_effects.cpp` and before and after captures of the same battle moments. Steps 8c
to 8g wait for the owner's approval.

The live 3D battle already draws shots, blasts, fire and smoke, and holds them to the
game's clock. Three faults change what a player can read, so fix those first:

1. **Smoke and gas flash like fire.** A smoke grenade spreads as a grid of glowing white
   lights, then almost disappears. Classic fills the same tiles with a grey haze.
2. **A big fireball falls apart into balls.** Classic draws one solid cloud of flame.
3. **Tracers and missiles lose their colour.** Classic's are yellow with red tips. In 3D
   they are nearly white.

Start with step 8a. It stops the smoke flash and brings back tracer colours in one file,
`battleplugin.cpp`, with no change to the renderer interface. Step 8b then thickens the smoke that
stays and closes the gaps in fireballs.

Step numbers continue the effects remaster plan, whose steps 1 to 5 are merged.

## What was checked

`develop` at `43d42b0ff`, built with the `live3d` mod and run on a software GPU. One saved
battle was paused at fixed game ticks and drawn in 3D and in Classic from the same state. A
scratch copy of the game had test commands to place one named effect.

Those commands, the trial and the capture scripts are on the branch `live3d-effects-trial`, which
is not for merging. The later `develop` commit `55c1356e7` changes none of the effect code
described here.

| Effect | Classic | Live 3D today | Seen or read |
| --- | --- | --- | --- |
| Bullet, laser, plasma, disruptor, Devastator impact | A picture for each | One soft blob, tinted and sized from the picture | Seen |
| Shield hit | Blue crackling arcs | Blue blob | Seen |
| Enzyme, stun | Green burst, small blue ring | Green blob, blue dot | Seen |
| Broken wall | Small fireball | Small fireball | Seen |
| Launcher, Vortex Mine | Solid fireball that spreads by tile, then thick smoke | Separate balls, then smoke that hardly shows | Seen |
| Smoke, alien gas and stun gas as they spread | See-through cloud | Glowing white, pink or green ball that lights the room | Seen |
| Smoke that stays | Thick dotted haze | Hardly visible | Seen |
| Burning tiles | Flames that grow and shrink | Paler flames, evenly spaced | Seen |
| Tracers | Coloured from head to tail | Nearly white | Seen in a real firefight |
| Missile | Coloured missile | Short pale streak | Seen |
| Muzzle flash, sparks, shockwave ring, scorch, embers | None, or part of the pictures | None | Read |

The launcher and the Vortex Mine look the same in Classic too. Telling them apart would
improve on the original. It is not something 3D lost.

## Why it happens

**Glowing smoke.** Smoke and gas spread by placing a doodad on each tile
(`BattleExplosion::expand()`). `battleplugin.cpp` turns every doodad into `OA_BLAST`, which
the module draws as six flame sprites, three soot sprites and a light.

**Pale tracers.** Each projectile carries a list of pictures from head to tail. The host
passes on the average colour of the first one only. The tracer logged from a real firefight
had 31, and its first was nearly white (1.00, 1.00, 0.86).

**Broken-up fireballs.** Each tile of a blast is its own small burst. The sprites are 0.7 of
the picture's radius, so neighbours do not meet.

**Faint smoke.** `effects()` in `live3d/battle.cpp` draws it at 0.3 of its strength on
purpose, so that whoever stands in it stays in sight.

## Steps

Each step is one pull request. The view stays Classic without the `live3d` mod, and G
switches back during a battle, so every step has the same way back. No step may touch
`game/state/` or draw from `state.rng`.

| Step | Change | Files | Needs | Test |
| --- | --- | --- | --- | --- |
| 8a | Smoke and gas arrive as smoke, without a light. A shot arrives as up to four stretches, each in its own colour | `battleplugin.cpp` | Nothing | A recording module: each of the 13 impact types must arrive as the right kind, and none from an undiscovered tile |
| 8b | Solid fireballs and smoke as thick as Classic. Move `effects()` to `live3d/effects.cpp` | `live3d/battle.cpp`, new file, `CMakeLists.txt` | `live3d-props` landed | Same held moments beside Classic, and every unit in smoke still visible |
| 8c | One blast per explosion, with the flash, ring, rolling fire, smoke and sparks of the viewers | `battlerenderer.h`, `battleplugin.cpp`, `groundfx.cpp`, `live3d/effects.cpp` | 8b | Remove each layer in turn: the test must fail every time |
| 8d | Shapes for shield, enzyme, stun and Devastator hits. Dust for broken walls | `battleplugin.cpp`, `live3d/effects.cpp` | 8c | One picture of all types, 3D beside Classic |
| 8e | Muzzle flash, missile model and trail | `live3d/effects.cpp`, `bake_battle_models.py` | 8c, LOD owner | Flash sits at the gun during `OA_FIRING` only |
| 8f | Fire that catches, burns and dies to embers. Scorch marks | `live3d/effects.cpp` | 8b | Fire's look follows `BattleHazard` `age`, forward and after loading a save |
| 8g | Keep big sprites inside their room. Low-cost mode | `live3d/people.cpp`, `live3d/effects.cpp` | 8c, LOD owner | A blast under a solid floor changes no pixel above it |

For every step, run one save with the same orders in Classic and in 3D and compare `gs trace`
up to the first spreading fire. After that, two Classic runs can differ as well.

### What the trial showed

- **Smoke: works.** A smoke grenade reads as smoke from the first moment. The cloud is about as
  thick as Classic's, and the soldiers in it stay visible.
- **Fireballs: half works.** Larger sprites close the gaps, but the front of the blast turns
  plain white and loses its flames. Step 8b must also lower the brightness where sprites overlap.
- **Tracers: the first idea failed.** Taking the strongest colour in the list turned bullets,
  lasers and missiles all red, so they were harder to tell apart. Splitting a shot into stretches
  keeps the colours in order and needs no new field, because the host can send several `OAShot`
  entries. The module puts a glow on the end of each one, so the later stretches must be thin.
  This version has not been tried.

### The first step in code

This uses the names in `battleplugin.cpp` today, in the loop over `battle.doodads`:

```cpp
// Smoke and gas spread as doodads too, but they do not burn.
const auto &id = d->type.id;
const bool gas = id == "DOODAD_18_SMOKE" || id == "DOODAD_19_ALIEN_GAS" ||
                 id == "DOODAD_20_STUN_GAS";
cloud.kind = gas ? OA_SMOKE : OA_BLAST;
// ... position, colour and age as now; gas takes the radius and fading of a hazard's smoke
clouds.push_back(cloud);
if (!gas)
	shine(d->position, d->position, color * light * (1 - cloud.age), 30 + cloud.radius * 4);
```

It stops a smoke grenade from looking like an explosion. A cheaper alternative is to drop
these doodads, because the game also leaves a smoke hazard on each tile. The cloud would
then appear without the short burst that Classic shows.

### The record for step 8c

`OACloud` and `OAShot` cannot say which explosion a tile belongs to. Add one list:

```c
typedef struct OABlast
{
	uint64_t id;   // the same for the whole life of one explosion
	int32_t look;  // launcher, Vortex, Dimension Missile, fire, gas
	float position[3], radius, color[3];
	float seconds; // of game time since it went off
} OABlast;
```

- **Which weapon.** `BattleExplosion` has no weapon, but its damage type and centre doodad
  are enough. All three explosive weapons use `DAMAGETYPE_EXPLOSIVE`. The launcher has no
  doodad of its own, the Vortex Mine uses `DOODAD_25_DEVASTATOR` and the Dimension Missile
  `DOODAD_24_DISRUPTOR`.
- **What the player may know.** Pass a blast only when its centre is on a tile the player
  has discovered. Otherwise send only the visible tiles, as now. Never pass the shooter or a
  direction that points back to one.
- **Old modules.** The game compares only the sizes of `OABattleFrame` and `OABattleUnit`.
  The new list makes `OABattleFrame` larger, so an old module is refused. Later changes to
  `OABlast`, `OACloud` or `OAShot` alone would not be, so add their sizes to the check here.
  New fields go at the end: the battle test in #432 fills these structs by position.
- **Shared recipe.** The viewers' blast is inside `FxStage::impact()` in `groundfx.cpp`,
  mixed with scripted damage. Move the particles into a function of their own first, with no
  visible change, and confirm it with `tools/check_ground_fx.mjs`.

## Cost

Software GPU, 1024 x 640. Use the numbers to compare, not to predict a real frame rate. The
module reports a frame time only when map parts change, so each is a single frame.

| Moment | Milliseconds |
| --- | --- |
| Before the blast takes hold, 9 clouds or fewer | 402 to 420 |
| About a quarter of a second in, some 60 clouds | 474 to 499 |

At most eight lights reach the shaders, and a large blast already fills all eight. By count,
step 8a lowers the cost: three sprites per smoke tile instead of nine, and no light. Step 8c
adds 96 sprites per explosion by the viewers' recipe, against 9 for every tile today.
The low-cost mode drops smoke sprites first, then lights from 8 to 4. It never drops the
flash or the weapon's timing.

## Owners

| Files | Owner |
| --- | --- |
| `battleplugin.cpp`, `battlerenderer.h` | Whoever takes step 8. The live battle thread found nobody else changing them |
| `live3d/battle.cpp`, `groundgl.cpp` | Playable 3D, until `live3d-props` lands. Ask it before starting 8b |
| `live3d/people.cpp`, `bake_battle_models.py` | The model detail (LOD) thread |
| `groundfx.cpp` and the viewers' effects | Whoever takes step 8 |

## Not verified

- Real graphics hardware, macOS and phones. Every picture and timing came from a software GPU.
- Fights with a shielded target. The shield hit was placed by a test command.
- Burning units, and anything drawn through a wall or floor in the live game. By the code,
  `addSprite()` in `people.cpp` treats every wall as infinitely far away.
- Whether 3D changes the outcome of a battle. This work did not repeat that comparison.

## Decisions

1. Approve step 8a.
2. Choose how thick smoke should be in 3D. Recommended: as thick as Classic, with units still
   drawn through it. The alternative is to keep it thin, as now.

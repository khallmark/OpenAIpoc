# Film camera

Work in progress, kept as it was used. Do not merge this branch: it is based on an old `develop`
(`eaf314a2c`) and holds an early copy of the Toronto ruins, which `develop` has since replaced.

It adds a scripted camera to the game and holds the scripts that shot and cut three videos on a Mac:
the first trailer, the five-minute film and the 20-minute deep cuts.

## How it works

- `game/ui/tileview/film.cpp` reads a shot file named by the environment variable `OA_FILM`, moves the
  camera, stages the scene and writes the frames. `flying.h` adds a perspective camera for flights,
  and `OA_STAGE` a turntable for models.
- `framework/filmsound.h` reports every sound the game plays, so the cut can place it.
- `studio.py` starts the game off screen and shoots. `shots.py`, `fights.py`, `wipe.py` and `deep.py`
  hold the shots. `final.py` and `deepcut.py` cut them, using `edit.py`.

Build the game in `build-film`, then run the scripts from the repository root, for example
`python3 .amp/in/shots.py city preview k1`. They expect to be in `.amp/in/` and contain absolute
paths of the Mac they ran on, so change those in `studio.py` and `edit.py` first.

`music.py` and `final.py` read the original music and intro audio from the user's own disc. Neither
those sounds nor any footage are in this branch.

## Next: the New Year trailer

- Move the camera onto the current `develop`. `citygl.cpp`, `battleplugin.cpp`, `live3d/plugin.cpp`,
  `live3d/fleet.cpp` and `tileplugin.cpp` have changed the most. Take everything about Toronto from
  `develop`, not from here.
- Shoot and cut to the new score, "Mega-Primus" (2:31). Its cue sheet gives every section and hit.
- New since the last film: destructible ruins, fading ruins, new fire, weapons that fire from the
  muzzle, the energy dome and new desks.
- `develop` fixes the crash with craft outside the map in its own way, so drop this branch's change
  to `tileobject_vehicle.cpp`.

# Film camera

Work in progress, kept as it was used. Do not merge this branch: it changes the game for filming only.
It is based on `develop` at `a9a5975c9`. The branch `khallmark/film-camera` holds the older camera
that shot the first three videos.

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

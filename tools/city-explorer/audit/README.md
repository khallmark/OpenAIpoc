# Rendering audit

Photographs every ground map, every distinct tile model and every city block
from eight directions and from above, then scores what a program can see.
Everything it writes goes to `build/audit`, which stays out of Git: the images
show original game art.

## Run it

Build the private ground data and the full site first, from this folder:

```sh
uv run ground/assemble.py path/to/cd.iso path/to/OpenApoc
FULL_VIEWER=1 node pages.mjs scenes _site
node audit/capture.mjs workers=8
```

Limit a run with `maps`, `tiles` or `cities`, `only=02POLICE,28SLUMS` and
`city=3`. It needs a headless Chromium: a Playwright copy is found
automatically on macOS, or set `CHROMIUM`. Nothing is installed.

| Output | Contents |
| --- | --- |
| `tiles/SET/NN.jpg` | One row per tile model: sprite, eight directions, top |
| `maps/SET/MAP[-BLOCK]-a.jpg` | One row per floor: sprites, four corner views, top |
| `maps/SET/MAP[-BLOCK]-b.jpg` | One row per floor: four side views |
| `…-mesh.jpg` | The same views without paint, to separate shape from paint |
| `cities/N/X-Y.jpg` | One 20 × 20 tile block: sprites, eight directions, top, mesh |
| `tiles.json`, `maps.json` | Automatic scores for each view |

Magenta means nothing was drawn there. A tile model is listed once, under the
first tileset that uses it; `sets` and `count` in `tiles.json` say where else.

## Scores

Shares are percentages of the visible surface, or of the sprite for the last four.

| Score | Meaning |
| --- | --- |
| `black` | Opaque black surface |
| `specks` | Tiny gaps enclosed by surface |
| `flicker` | Pixels that change after a 0.02° turn: surfaces sharing a plane |
| `missing`, `extra` | Sprite without 3D surface, and the reverse, at the classic angle |
| `colour` | Mean colour difference where both are drawn |
| `spriteBlack` | Black in the sprite, usually its dithered ground shadow |

## Review and rank

`node audit/assign.mjs` fails if any planned view is missing, then writes reading
lists to `review/NAME/todo.txt`. Reviewers record faults in
`review/NAME/findings.jsonl`, and `node audit/rank.mjs` merges them into
`ranked.json`, one entry per tile model, by severity and number of placements.

`node audit/evidence.mjs` then renders each serious fault on a real map beside its
sprites, from the front, from behind and unpainted, for a second opinion.

## Look closer

```sh
node audit/view.mjs 02POLICE 13 out.jpg floor=2 at=26,4 span=6 yaw=135 pick=600,400
node audit/view.mjs 02POLICE tile:02F73 out.jpg
node audit/view.mjs city 3 out.jpg at=52,41 yaw=225 span=10
```

`pick` names the tile drawn at that pixel.

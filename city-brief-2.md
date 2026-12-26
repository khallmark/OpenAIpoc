# City models, second round: Claude Code's buildings

Claude Code's City models (draft PR #535) now join ours on the GitHub branch `city-wip/joined` (618dbd8f2). It is
develop plus #528 plus #535. Every building, tube, plant and wall in the five maps is there, but nobody has checked
Claude's models against the original sprites from outside its own team. Your message names the ones that are yours.

## What to do

1. `git fetch origin city-wip/joined && git switch -c city-fit/NAME FETCH_HEAD`, with the NAME from your message.
   `~/private/ref/cd.iso` holds the original disc; `getref.sh` from the first round restores it.
2. Fix the faults that your message names.
3. Then compare each of your models with its sprites, from the original camera and from the three hidden corners. Fix
   what is clearly wrong: a missing or invented part, a wrong outline, wrong colours, holes, floating pieces, flickering
   or stretched paint. Leave a model that is already right alone.
4. Look at your models in their places in the maps, with their neighbours, not only on a sheet.

`compare_parts.py` reads single parts by the number at the end of a node's name. A building of several tiles needs its
sprites put together: `citylandmarks.js` and `buildings.js` show which map cells a building covers.

## Rules

- The sprite decides shape and colour. Read `models/README.md`, "City parts", for the format.
- The original voxels still decide clicks and shots in the game. In the web City craft stop at what is drawn. Do not
  close an opening that craft use, or open a new one, without telling me.
- Never flatten, lower or cut terrain. Nothing may float, and nothing may stand in a road or a tube.
- Change only the files or functions in your message. If you need a change in a loader, `modules.js`, `buildings.js`,
  `citylandmarks.js` or C++, send me the exact change instead.
- If a GLB has no script in `source/`, say so and keep its other nodes byte for byte.
- Original art, and any picture that shows it, stays out of Git, PRs and public links.
- Do the work yourself, without starting threads. Push only to your `city-fit/NAME` branch, and open no PR.

## Report

Use `send_thread_message` to send https://ampcode.com/threads/T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618:

- the commit
- a list of every model that is yours, each marked right, fixed or still wrong, with the reason
- the paths of a private comparison sheet, and of one picture without original art
- what you did not check

Another orb will review your changes against the sprites.

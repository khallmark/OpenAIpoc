# Test and capture scripts of the live 3D city and battle

These scripts drove the game for the captures and Classic comparisons of the live 3D pull
requests. They are kept as they were used on a Linux orb. They are not part of the build.

They expect the paths of that orb: the checkout in `/home/user/workspace/repo`, themselves in
`.amp/in/orb-backup`, private game data in `~/private/ref` and saves in `~/private/runs`. The saves
and the original data are not in Git. `restore.sh` rebuilds the setup.

| Script | Purpose |
| --- | --- |
| `b.sh`, `look.sh`, `look87.sh`, `game.sh` | Build, then play a save on the desktop or the test display |
| `goto.py` | Point the paused 3D view at a tile and save a picture |
| `proof.sh`, `demo.py`, `fallpair.sh`, `collapse.py` | City drive, reload and collapse against Classic |
| `gatesave.py`, `gatereturn.py`, `gatecross.py` | Order a craft through a dimension gate and film it |
| `alien/aliensave.py`, `aliensave-near.py`, `alienfly.py`, `alienproof.sh` | Craft in the Alien Dimension, against Classic |
| `battle3d.py` | Start a skirmish in 3D |
| `street-kit/` | Compare clicks in 3D with Classic |
| `props/` | Battle props: coverage, comparison with the web viewer, destruction |
| `fade/` | Follow fade checks that differ from the scripts above |

A test save that puts a craft into the air must also set its `goalPosition`. Without one the craft
accepts an order and never moves, so a comparison of two runs passes without testing anything.

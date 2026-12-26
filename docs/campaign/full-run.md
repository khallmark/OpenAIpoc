# Winning a whole campaign

Nobody has finished a campaign in this project yet. One recorded run is under way. This page says what counts as a win, how to follow or restart the run, and what is likely to stop it.

## What counts

One campaign on Novice must go from New Game to the alien defeat and the winning film. Debug shortcuts and reloading after a loss are not allowed. The proof is the log, a save from before the final mission, the video and the seed.

`restarts` in the log's progress lines must stay at 0. The driver reloads its last checkpoint when the game stops, so a crash makes the run exploratory.

## The recorded run

| | |
| --- | --- |
| Seed | 2030 |
| Revision | `796420841`, branch `campaign/ufo-patrol` |
| Started | 26 December 2026, 12:50 UTC |
| Last checked | 12:51 UTC, day 1 |
| Output | `~/runs/rec-2030` in the orb of the campaign thread: `victory.log`, `saves/`, `video/` |

An earlier recorded run, on seed 2029 at `9778ab996`, was lost on day 1. The driver left its craft hovering while time ran on, and they ran out of fuel. That is fixed in `3e60cbd89`.

The output holds original game data, so it stays out of Git. To start a run like it:

```sh
Xvfb :98 -screen 0 1280x720x24 -nolisten tcp &
tools/campaign/record.sh <out> &
CAMPAIGN_DISPLAY=:98 tools/campaign/campaign.sh <checkout> <out> <seed> --port 17820
```

Use a separate checkout and leave it at one commit. `tools/campaign/mon.sh <run> <port>` reads progress from `~/runs/<run>`.

## What works

- **Building sweeps:** the squad is ordered with the battle paused. An exploratory campaign on seed 2028 won 20 of its first 21 battles.
- **UFOs:** a visit lasts about 4,300 ticks, or 30 seconds of game time, so fighters wait in the building nearest the dimension gates. In a replay from a day 1 save they shot down a scout and the transport recovered it. Completed research went from 1 topic to 6.
- **Alien buildings:** in skirmish rehearsals the squad disabled the Sleeping Chamber (map row 9) and the Food Chamber (row 10).

## What still blocks a win

- **Wrecks are not certain.** A UFO crash-lands at low health, and shots already in flight can then destroy it.
- **Six rehearsals have not beaten the Spawning Chamber (row 15) or the Dimension Gate (row 18).** One crashed and the others withdrew. In the best Gate attempt the squad cut the standing tiles it had found from 63 to 35. These rehearsals used starting equipment plus Marsec charges.
- **Rows 11 and 12 ended in withdrawal, and rows 13, 14, 16 and 17 have not been tried.**
- **Crossing to the alien dimension has not been tried with this driver.**

Rehearse a raid with `SEED=5 tools/campaign/raid.sh <row> <port> <seconds> <log> [alien=n ...]`. Add `queenspawn=1 egg=4` for row 15.

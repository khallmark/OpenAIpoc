# Winning a whole campaign

Nobody has finished a campaign in this project yet. One recorded run is under way. This page says what counts as a win, how to follow or restart the run, and what is likely to stop it.

## What counts

One campaign on Novice must go from New Game to the alien defeat and the winning film. Debug shortcuts and reloading after a loss are not allowed. The proof is the log, a save from before the final mission, the video and the seed.

`restarts` in the log's progress lines must stay at 0. The driver reloads its last checkpoint when the game stops, so a crash makes the run exploratory.

## The recorded run

| | |
| --- | --- |
| Seed | 2033 |
| Revision | `c25655ea6`, branch `campaign/recover-ufos` |
| Started | 26 December 2026, 13:46 UTC |
| Output | `~/runs/rec-2033` in the orb of the campaign thread: `REVISION`, `victory.log`, `saves/`, `video/` |

Four earlier recorded runs ended without a win:

- Seed 2029 lost its craft on day 1. They hovered while time ran on, and ran out of fuel.
- Seed 2030 shot down no UFO in a week, because its fighters waited too far from the gates.
- Seeds 2031 and 2032 were stopped on day 2, before any loss. Their drivers would have raided with too few seats or too few soldiers.

The output holds original game data, so it stays out of Git. To start a run like it:

```sh
Xvfb :98 -screen 0 1280x720x24 -nolisten tcp &
tools/campaign/record.sh <out> &
CAMPAIGN_DISPLAY=:98 tools/campaign/campaign.sh <checkout> <out> <seed> --port 17820
```

Use a separate checkout and leave it at one commit. After moving it to another commit, build `OpenApoc` and `extract-data`: the extracted game data must match the code. `tools/campaign/mon.sh <run> <port>` reads progress from `~/runs/<run>`.

## What works

- **Building sweeps:** the squad is ordered with the battle paused. An exploratory campaign on seed 2028 won 20 of its first 21 battles.
- **UFOs:** a visit lasts about 4,300 ticks, or 30 seconds of game time, so fighters wait in the building nearest each dimension gate. Replayed from a day 3 save, they shot down two scouts and the transport recovered a wreck. Completed research went from 4 topics to 8.
- **Alien buildings:** in skirmish rehearsals the squad disabled the Sleeping Chamber (map row 9), the Food Chamber (10), the Spawning Chamber (15) and the Dimension Gate (18), which ends the game. The Gate fell to squads of 18 and 24 and held against one of 14.

## What still blocks a win

- **Losing the government ends all funding.** In a replay of seed 2030 two sweeps of the Senate failed, a squad of five then stayed home, and the aliens had the government by day 11. The driver now sweeps government buildings first. Whether that is enough is not known yet.
- **Soldiers run short.** A sweep costs about two soldiers, and few recruits are on offer.
- **The Alien Farm (row 11), rows 12, 13, 14 and 17** beat a squad of 14 with starting guns. A squad of 20 also lost the Alien Farm.
- **Crossing to the alien dimension has not been tried with this driver.**

Rehearse a raid with `SEED=5 tools/campaign/raid.sh <row> <port> <seconds> <log> [alien=n ...]`. Add `queenspawn=1 egg=4` for row 15. `KIT="NUM_HUMANS=16 LAUNCHERS=8"` sets the squad.

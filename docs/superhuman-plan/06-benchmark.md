# 06 - Benchmark (Superhuman)

**Status.** No benchmark run exists at develop `874a5700` (checked 2026-12-21). The newest data is a 16-run batch on an older build, `dad57abd`, whose takeover rule develop no longer has, so its rates do not carry over. The first job is a 16-run baseline at `874a5700` (section 2.2). Nothing here has won a campaign.

**Terms.** Superhuman is UI button 5 and engine `difficulty` 4. Day N is the harness day: Day 1 starts at 12:00 on a Tuesday, and the weekly funding roll runs at 00:00 on Days 7, 14, 21, 28. Metrics are `BM-n` (section 3). Milestone names are from `08-integrated-schedule.md`, steps A-G and defects `H-n` from `05-harness-ai.md`, fix keys (G4, NA-WEAR, ...) from `04-engine-fidelity.md`.

**Machine rule.** One game process at a time unless the owner says otherwise. Every batch below is sequential and checks for a running game before each launch.

## 1. What December showed

### 1.1 The batch

- **Build.** Commit `dad57abd`, 2026-12-14, one binary (sha256 `9311c064...`), default genome, Superhuman. 8 seeds (801-808) x 2 identical arms = 16 runs. A third arm (8 runs, another genome) was stopped after 11-15 wall minutes and gives no rates. Artifacts: `mac-candidate:validation/dad57abd/pairs`.
- **Rules in that build.** Takeover possible at any infiltration above 0, tested every 125 minutes; hostile units unscaled; start 180,000 with 10,000 a week (G4 open; fixed since).
- **Harness.** Close to today's: `tools/oa_learn.py` and `oa_victory.py` differ from `874a5700` by 7 and 8 lines, `oa_play.py` by 125.

### 1.2 Survival

All values [DERIVED] from each run's `final.json`, log and last save; takeover day from the Government's daily infiltration history in the save, +-1 day.

| Quantity | `dad57abd`, n = 16 (95% interval) | October, mixed builds |
| --- | --- | --- |
| Government not taken over at Day 15 / 21 / 25 | 0.44 [0.20, 0.66] / 0.17 [0.03, 0.39] / 0.08 [0.01, 0.30] | 0.74 / 0.21 / 0.07 |
| Takeover day | 8 8 10 10 11 12 13 13 14 16 16 16 19 24 28; one run not taken by Day 18; median 13 | median 16 |
| Funding intact after the roll of Day 7 / 14 / 21 / 28 | 1.00 / 0.53 [0.26, 0.74] / 0.18 [0.03, 0.43] / 0.00 | 0.97 / 0.69 / 0.10 / 0.00 |
| First decisive event | median Day 12; a takeover in 13 of 15 runs, a lost base in 2 | - |

What this supports:

- **No sign of improvement since October, possibly earlier takeovers.** Day 21 and later match. Day 15 is lower (7 of 16 against 0.74: exact binomial probability 0.0098), but October spans several builds, so this is not causal.
- **Funding follows the takeover.** 11 of 12 cuts are the first Monday after the Government takeover: it sets the relation to -100 and the roll cuts funding on Hostile. "Funding intact" is not an independent endpoint.

Why the rates do not carry to `874a5700`:

- **The takeover rule changed.** In the 15 takeovers the Government's last midnight reading before the flip was 0, 0, 0, 0, 0, 1, 4, 4, 8, 23, 24, 28, 29, 30, 30 raw (at most 15% displayed). Develop rolls only above 100 raw [ENGINE game/state/shared/organisation.cpp `Organisation::takeOver`; tests/test_organisation.cpp]. None could have rolled at that reading today (midnight readings miss peaks inside a day).
- **Battles changed.** Develop scales hostile units by difficulty [ENGINE game/state/shared/agent.cpp `Agent::applyBattleDifficulty`]. The batch fought 1-6 unscaled aliens with 12-58 X-COM units.
- **Small and uneven.** 8 seeds; arms started 16 minutes apart and ran 45-50 against 31-33 wall minutes; an operator stop ended them; provenance is one hand-written hash file.

### 1.3 Noise and seeds

- **Identical arms differed by 37-46 points at 8 per arm.** Government taken by Day 14: 3 of 8 against 6 of 8 (Fisher p 0.32). Funding cut by Day 14: 2 of 8 against 5 of 7 (p 0.13). Eight per arm is never a verdict.
- **A seed fixes the start, not the run.** The first alert building matched in 8 of 8 same-seed pairs (2 of 56 cross-seed); after it the alert sequences shared one element in 8 of 8. Same-seed pairs agreed no more often than random re-pairing (3 of 8 against 3.5 expected); 8 pairs cannot exclude a moderate correlation. Rule: size every comparison as unpaired.

### 1.4 What the harness was doing

| Finding (24 runs unless stated) | Count |
| --- | --- |
| Loadout orders that bought nothing | 1,055 of 1,227 with a result line (86%); 1,297 were planned |
| Cause of those failures | One line from a hostile maker cancels the whole order. Orders with only makers not taken over: 140 of 146 bought. With at least one taken-over maker: 810 of 812 bought nothing [DERIVED: order lines by `manufacturer`, joined to takeover days from the saves; 60 orders within a day of a takeover left out] |
| Megapol, which makes most of the kit | Taken over in 13 of the 14 default runs with a save; the 11 that can be dated fall on Days 7-12 |
| Soldiers holding a loaded weapon | 81 of 147 on the rosters; no loaded weapon at the main base in 13 of 20 saves |
| Second base | Bought on Day 1 for 20,000 in 24 of 24 runs (Warehouse Eight, one facility); no agent there in 19 of 19 two-base saves |
| Battles typed "base defence" | 38: 29 opened by the harness sweeping an X-COM building, 8 raised by the engine, 1 re-entry |
| Outcome, engine-raised / harness-opened | 2 held, 3 lost, 3 undecided / 24 resolved, 1 lost, 1 timed out, 3 ended by a game death |
| Labs | 59 of 72 idle at the last save; the workshop idle in 24 of 24; no manufacture order in any log |
| Raids | 1,131 of 2,450 attempts ended "no armed transport"; 17 decided battles |

The 29 harness-opened "defences" followed alerts from a rule develop has removed: forced detection of aliens in X-COM buildings [ENGINE game/state/city/building.cpp `Building::updateDetection`; tests/test_city_rules.cpp]. Expect fewer at `874a5700` [MEASURE]. A battle inside an X-COM base building is still typed a base defence, staff included [ENGINE game/state/rules/battle/battlemap.cpp `BattleMap::createBattle`].

### 1.5 Cost

Measured with 16 games at once. Wall seconds per game day: 110-167 while a campaign is alive, 28-43 after it has collapsed, median 74. Battles: median 8-9 s over 69 debriefings, maximum 110 s, one at the 900-s limit. Develop changed the turbo rule [ENGINE game/state/gamestate.cpp `checkCityTurbo`] and battle scaling, so re-measure. Budget from the alive figure: a working treatment stays in the expensive mode.

## 2. The minimum protocol

### 2.1 Rules

1. **One thing differs between arms.** A harness change is a default-off switch in one build. An engine fix is the parent and child binaries of its one commit, selected with `OA_BUILD_DIR`; there are no runtime fidelity toggles.
2. **Every run uses `--validation --single-campaign`.** It snapshots the binary, writes `provenance.json`, `events.jsonl` and `terminal.json`, and makes a game death terminal instead of a restart [ENGINE tools/oa_play.py `RunReceipt`, `run_provenance`; tools/oa_victory.py `main`].
3. **Arms are interleaved** run by run in one batch on one machine, with the same seed list. Analysis is unpaired. A one-armed result is never accepted.
4. **An arm is never restarted, re-seeded or topped up.** One look, at the end.
5. **Endpoints are read from game state** (the save), not from harness counters.
6. **The recorder is measurement only.** No decision code may read the timeline row, the save or `provenance.json`.

### 2.2 Tonight: the baseline at `874a5700`

No code change is needed. The harness passes `--Framework.CD=data/cd.iso`; the checked worktree has no such file, so put the CD image there first. 8 seeds x 2 replicates, default genome, launched as 18 runs so that about 16 survive infrastructure failures (3 of 24 games died in December). Seeds 801-808 repeat the December openings.

```bash
cd <checkout of develop 874a5700, built>
export OA_BUILD_DIR=build
B=$PWD/build/bench/aa-874a5700; mkdir -p "$B"
test -e data/cd.iso || echo "no data/cd.iso: stop"
{ git rev-parse HEAD
  git status --porcelain --untracked-files=no -- . ':!docs' | wc -l   # must print 0
  shasum -a 256 "$OA_BUILD_DIR/bin/OpenApoc.app/Contents/MacOS/OpenApoc"
  shasum -a 256 data/mods/base/base_gamestate
} > "$B/manifest.txt"
i=0
for seed in 801 802 803 804 805 806 807 808 801 802 803 804 805 806 807 808 801 802; do
  pgrep -fl 'OpenApoc.app/Contents/MacOS/OpenApoc' && { echo "a game is running"; break; }
  i=$((i+1))
  python3 -u tools/oa_victory.py --validation --single-campaign --difficulty 5 \
      --seed "$seed" --hours 1.0 --no-audio --out "$B" > "$B/run$i-seed$seed.log" 2>&1
done
```

- Each run gets a directory `victory-<stamp>-seed<seed>-<id>` under `$B` with `provenance.json`, `events.jsonl`, `terminal.json`, `final.json` and `victory.save` (rewritten every 300 wall seconds and at shutdown); the log is beside it.
- `--hours 1.0` is a wall cap, not a game-day budget: about Day 22-33 at the December alive rate. The batch takes up to 18 wall hours. Run 1 is the timing probe: its last `progress` line gives the day reached.
- Do not rebuild, re-extract data or edit `tools/` mid-batch. Each run keeps a 29 MB copy of the app; delete it once the batch is read.
- After run 1 check that the first `[sell]` line shows the opening balance (100,000; 180,000 on a build before fix G4, such as `874a5700`).

### 2.3 Provenance

- **Per run, already written** (`provenance.json`): git head, binary sha256, engine argv, seed. Argv matters: the two starting-base planner options change the start; the harness passes neither, and a run that does is not comparable.
- **Per batch** (`manifest.txt`): git head, a clean-tree count outside `docs/` that must be 0, the binary hash and **one data hash**, the sha256 of `data/mods/base/base_gamestate`. The harness points the engine at the checkout's `data/` (`--Framework.Data`), so that file is loaded, not the copy inside the app bundle [ENGINE tools/oa_play.py `GameProcess.start`; framework/os/app_paths.cpp `applyDataRelativeModPath`]. It is generated and untracked: a data-only fix is invisible to the git head, and a re-extracted file may hash differently. On the checked build it is `bdf8b70a...8fe75b05`.
- **Engine options.** The harness leaves `AllowNearbyVehicleLootPickup` and `CrashingDimensionGate` at their defaults (on). 04 wants both off in benchmarks (TD19, VC-8): a harness change, made between batches with a new baseline.
- **Read back from the run:** `<difficulty>` in the save must be 4; the start fingerprint (BM-9) tells a G4 binary from a fixed one.

### 2.4 The four additions (05 step A)

Until these land, 2.2 and 2.5 work as written.

| Addition | Behaviour | Where |
| --- | --- | --- |
| `--until-day N` | At the first `CityView` poll at or after Day N 00:00: save, write the last row, exit `day_budget` | `Victory.run`, on its existing `gs time` sample |
| Early stop (flag, default off) | Exit `decisive` at the first of: Government taken over, funding cut, last base lost | same loop |
| `timeline.jsonl` | One row at the first `CityView` poll of each game day (below) | recorder |
| Data hash | The `manifest.txt` data hash and a dirty flag, in `provenance.json` | `run_provenance` |

**Timeline row.** `day, ticks, wall_s, balance, income, funding_cut, score_total, score_week, gov_taken, gov_raw, orgs_taken, bases, soldiers, soldiers_loaded, labs_busy, battles_decided`. The recorder saves the game at that poll (`day.save`, overwritten; kept as `monday-DD.save` on Days 7, 14, 21, 28) and fills the row from the save and `gs funds`. The first day on which two same-seed runs differ in `balance` or `gov_raw` is their divergence day.

**Day budget.** Day 21 (three funding rolls) for the baseline and the first three experiments, unless the baseline moves it (2.7).

### 2.5 Endpoints read from state

A run is **admitted** when `terminal.json` gives the outcome `victory`, `defeat`, `time_budget`, `day_budget` or `decisive`. The harness's own bankruptcy rule also ends as `defeat` there, with `exit: bankrupt` in `final.json`. Any other outcome (`timeout`, `protocol_error`, `process_error`, `transport_error`, `gameplay_incomplete`, `unexpected_terminal`, `unexpected_error`, `signal`) is **infrastructure**: counted, reported, not an outcome. A battle undecided after 900 s ends a validation run as `timeout`; scaled aliens may raise that rate.

This reader works on any run directory today [DERIVED; checked against the December saves]:

```python
import json, re, sys, zipfile
import xml.etree.ElementTree as ET
DAY = 12441600  # ticks per game day; Day 1 00:00 is tick 0
for run in sys.argv[1:]:
    z = zipfile.ZipFile(run + "/victory.save")
    g = z.read("gamestate.xml").decode("utf8", "replace")
    day = int(re.search(r"<gameTime><ticks>(\d+)", g).group(1)) // DAY + 1
    row = {"run": run, "day": day, "funding_cut": "<fundingTerminated>true" in g}
    for e in ET.fromstring(z.read("gamestate/organisations.xml")).findall("entry"):
        k, v = e.findtext("key"), e.find("value")
        if k == "ORG_GOVERNMENT":
            h = [int(x.text) for x in v.find("infiltrationHistory") if x.tag == "entry"]
            n = next((i for i, x in enumerate(h) if x < 200), len(h))  # newest first
            taken = v.findtext("takenOver") == "true"
            row.update(gov_taken=taken, gov_raw=int(v.findtext("infiltrationValue") or 0),
                       takeover_day=day - n if taken else None)
        if k == "ORG_X-COM":
            row.update(balance=int(v.findtext("balance") or 0),
                       income=int(v.findtext("income") or 0))
    row["bases"] = len(ET.fromstring(z.read("gamestate/player_bases.xml")).findall("entry"))
    print(json.dumps(row))
```

- `takeover_day` is good to +-1 day; the history holds 56 daily readings.
- The funding-cut day is the latest Monday on or before `metrics.funding_lost_day` in `final.json` (the first sampled day with funding cut); cuts happen only at the roll.
- Under a wall cap, a run that reached neither Day D nor an event is **unobserved at D**: reported, never counted either way. With `--until-day` and early stop every admitted run is observed.

### 2.6 The primary endpoint

**`healthy@D` (BM-4):** at Day D 00:00 the Government is not taken over, funding is not cut and at least one base stands. One bit per admitted run; with early stop a run ends when the bit is lost. Report beside it the first event (BM-5) and the Government-only bit (BM-1), because in December funding was not an independent event.

### 2.7 What the baseline decides

Read from the admitted runs, with Wilson intervals (of 16: 4 is [0.10, 0.49], 8 is [0.28, 0.72], 12 is [0.51, 0.90]):

| Read | Decision |
| --- | --- |
| `healthy@14`, `@21` and the event mix | D for the experiments: the day whose baseline share is nearest 0.5 and inside [0.15, 0.85] |
| Share above 0.85 at Day 21 | Re-run the baseline to Day 28 before any experiment. Still above 0.85: survival is no longer the measure and the first comparison moves to the income pillars (section 6) |
| Share below 0.15 at Day 14 | Keep D = 14; expect power only for very large gains (2.8) |
| BM-15, BM-16 | Replace the figures of 1.5 and 2.9; set the launch count per arm. Infrastructure above 15%: fix the harness first |
| Divergence day, BM-7, BM-8, BM-10, BM-11 | Descriptive; each replaces a December figure in 1.3-1.4 |

### 2.8 An experiment

- **Size.** 32 admitted runs per arm: launch 36 per arm, 72 runs, strictly alternating. Seeds 1001-1036 in both arms; a fresh list for each experiment.
- **Test.** Two-sided Fisher exact on `healthy@D`, alpha 0.05, one look after the last run. Report both proportions with Wilson intervals and the first-event mix.
- **Void** when either arm has fewer than 28 admitted runs, the arms' infrastructure counts differ by more than 4, any run's git head, binary hash or data hash differs from its arm's, or fewer than 90% of treatment runs show the treatment acting (each experiment names its check).
- **No extension.** A comparison short of p < 0.05 is reported as "no difference of the size in the power table" with its interval. A second attempt needs a changed treatment.

Power, exact Fisher, one look [DERIVED]:

| Baseline -> treatment | 16 per arm | 32 per arm | 48 per arm |
| --- | --- | --- | --- |
| 0.10 -> 0.40 / 0.50 | 0.36 / 0.58 | 0.75 / 0.94 | 0.91 / 0.99 |
| 0.25 -> 0.55 / 0.65 | 0.27 / 0.50 | 0.62 / 0.88 | 0.81 / 0.97 |
| 0.45 -> 0.75 / 0.85 | 0.27 / 0.53 | 0.62 / 0.90 | 0.81 / 0.98 |
| 0.75 -> 0.95 | 0.19 | 0.48 | 0.72 |
| no difference (false positive) | 0.02 | 0.03 | 0.03 |

32 per arm sees a 40-point gain nine times in ten, a 30-point gain six in ten, and 20 points or less rarely. A control of 8 successes in 32 needs 17 in the treatment for p < 0.05; 16 needs 25. So test only changes meant to move survival by tens of points; tuning waits for cheaper tests (section 6).

### 2.9 Wall time, one game at a time

[DERIVED] from the December alive rate of 110-167 s per game day, measured with 16 games running. One game on an idle machine may be faster; the baseline's first run gives the real figure [MEASURE]. Early stop shortens runs that fail early.

| Job | Per run | Total, sequential |
| --- | --- | --- |
| Baseline tonight: 18 runs, 1-hour wall cap | 60 min | up to 18 h |
| Baseline with `--until-day 21`: 18 runs | 38-58 min | 12-18 h at most |
| Experiment to Day 14: 72 runs | 26-39 min | 31-47 h at most |
| Experiment to Day 21: 72 runs | 38-58 min | 46-70 h at most |

Under the rule one experiment is one and a half to three days and the three of section 5 four to nine. With 16 games at once an experiment to Day 21 is 3-5 hours, same protocol; that is the owner's choice.

## 3. Metric dictionary

"Source" is where the value is read today; "row" is the timeline row (2.4).

| ID | Metric | Definition | Source |
| --- | --- | --- | --- |
| BM-1 | Government intact at Day D | `takenOver` false for the Government at Day D 00:00 | save |
| BM-2 | Takeover day | Day the Government flipped, +-1 day | save history; row |
| BM-3 | Funding intact after the roll of Day 7k | `fundingTerminated` false. A cut is *hostility* if the Government was taken over or Hostile at the roll, else *score* | save; `final.json` |
| BM-4 | `healthy@D` | BM-1 and BM-3 and at least one base at Day D 00:00. The primary endpoint | save |
| BM-5 | First decisive event | Kind (takeover, funding cut, last base lost) and Day | save; row |
| BM-6 | Bases gone | Base entries lost between rows, with or without a battle | save; row |
| BM-7 | Engine-raised base defences | Battles entered through `BaseDefenseScreen`: held / lost / undecided. Read the stage sequence, not the mission header | log |
| BM-8 | Own-building sweeps | Battles typed base defence that the harness opened from an alert | log |
| BM-9 | Start fingerprint | Balance / stored weekly income at the first sample: 100,000 / 80,000; 180,000 / 10,000 on a build before fix G4 [ENGINE data/difficulty4_patch/gamestate/organisations.xml] | log; save |
| BM-10 | Armed share | Soldiers holding a loaded weapon / soldiers, per base by presence | save |
| BM-11 | Loadout failure rate | `[loadout-buy] mission` orders whose `[buy]` line reads "ordered 0" / orders with a `[buy]` line; split by whether a taken-over maker was in the order | log, save |
| BM-12 | Base-2 state | Day bought; agents present at each midnight, and those with a loaded weapon | save; row |
| BM-13 | Decided battles | By mission type and outcome (resolved, lost, returned), one per debriefing | `events.jsonl` |
| BM-14 | Sweep cost | Per sweep: owner, Units Lost N on entry, result, soldiers lost, tactical score change, relation label and Government reading before and after, wall seconds. A battle costs no city time: the clock is rolled back [ENGINE game/state/gamestate.cpp `updateAfterBattle`] | log; save |
| BM-15 | Wall seconds per game day | Alive / after the decisive event | row |
| BM-16 | Infrastructure share | Non-admitted runs / launched, by outcome | `terminal.json` |
| BM-17 | Pillar: workshop output | Manufacture orders started, items finished | log; no reader for finished items |
| BM-18 | Pillar: sales by source | Proceeds tagged loot, manufactured, craft, Cult loot | no reader; needs the balance around each sale |
| BM-19 | Pillar: Cult raids | Raids decided, soldiers lost, proceeds of the loot sold | BM-13 + BM-18 |

BM-12 and BM-17 to BM-19 measure the owner's pillars: expand bases, manufacture and sell, raid the Cult. The last three have no baseline: December logged no manufacture order and no Cult raid.

**Existing fields that do not mean what their names say** [ENGINE tools/oa_victory.py `fight`, `restart`, `sample_metrics`, `bankrupt`; game/state/gamestateintrospect.cpp `describeFunds`, `describeAgents`]:

| Field | What it holds |
| --- | --- |
| `progress.base_defences` | Every battle typed base defence, own-building sweeps included (BM-7 + BM-8) |
| `progress.bases_lost` | Base-defence battles lost; a base gone without a battle is not counted |
| `progress.bases` | A ratchet: stays 2 after a base is gone. Use the save |
| `progress.battles` | Calls of `fight`: 59 against 69 debriefings in December; a re-entered battle counts again |
| `metrics.ufos_downed`, `metrics.tactical_missions` | Score points, not counts |
| `metrics.armed` | Soldiers holding any weapon, loaded or not |
| `exit: bankrupt` | A harness rule: funding cut, balance below +5,000, nobody armed. The original ends below -5,000 after a Monday [EXE G8], and so does the engine since AI-1695. In December it ended two runs at +2,669 and +3,970 while two played on below -44,000 |
| `exit: restart_failed` | After four restarts the checkpoint is retired and the counters zeroed. Unreachable under `--validation`; the learner does not pass it |

## 4. Reward: problems and proposed fixes

The learner's objective is `reward()` [ENGINE tools/oa_learn.py `REWARD_WEIGHTS`, `reward`, `make_record`]. Comparisons in this file use `healthy@D`, never the reward; it matters when the learner runs again (05 step G). **Every change below waits for the owner's decision**; the weights were never decided.

### 4.1 Problems

| # | Problem | Evidence |
| --- | --- | --- |
| 1 | Three penalties are the whole signal: -400 per base defence, -800 per base lost, -1,000 for defeat | 33.8% + 27.2% + 36.0% = 97.0% of reward variance (n = 16, SD 1,080) |
| 2 | The -400 mostly fines the harness for sweeping its own building | 29 of 38 such battles, 24 of them won |
| 3 | A `restart_failed` run is scored as valid with its penalties wiped | The two such runs had the best rewards of the 16 (+87, +130) |
| 4 | `second_base` +20 pays for the empty Day-1 base | Earned in 24 of 24 runs; the plan's rule is no base without its garrison |
| 5 | `alive_at_end` +40 is never earned | 0 of 24 runs |
| 6 | `survival` pays 8 per funded day | Funding ends the Monday after a takeover, so it restates takeover timing |
| 7 | `per_infil_raid` pays for lost raids and `per_recovery` for dispatches | `progress.infil_raids` counts decided raids, `progress.recoveries` dispatches |
| 8 | `per_alien_building` cannot be earned | The harness has no action that destroys a raid objective (05) |
| 9 | `milestone_workshop`, `milestone_shifter` reward a Dimension Shifter | The item gates nothing [EXE VC-7] |
| 10 | Nothing pays for the pillars | No term for a garrisoned base 2, goods made and sold, or Cult loot |
| 11 | The learner promotes noise | On a simulated flat landscape with SD 272, the champion rule (best lower bound among genomes with 2 or more runs) reports a median gain of +332; the measured SD is 1,080 |

### 4.2 Proposed fixes

Corrections of quantity (no weight changes; each with a test that fails without it):

1. Score `restart_failed` as infrastructure in `reward()` and `make_record()`; remove the fresh-campaign branch for single-campaign runs.
2. Split the base-defence counter into BM-7 and BM-8; the penalty reads BM-7. `bases_lost` becomes BM-6.
3. `infil_raids` counts resolved raids; `recoveries` counts recovery battles won; `funding_lost_day` becomes the Monday of the cut.
4. Delete `alive_at_end`, `second_base`, `milestone_workshop`, `milestone_shifter`.
5. The learner passes `--validation` and partitions its history by git head and binary hash.

Questions for the owner:

| # | Question | Proposal |
| --- | --- | --- |
| 1 | Should being attacked cost anything? | No. Penalise an engine-raised defence lost or undecided, and a base gone. More bases mean more defences, so a per-defence fine taxes the expansion pillar |
| 2 | Keep the flat -1,000 for defeat on top of the base penalties? | Keep one. A defeat is the last base lost; today it is charged twice |
| 3 | Replace `survival` per day with `healthy@D` bits? | Yes, once 2.7 has fixed D |
| 4 | Add pillar terms (BM-12, BM-17 to BM-19)? | Yes, once each has a reader and a baseline; weights decided then |
| 5 | May the learner name a champion without a control-arm comparison? | No. A candidate becomes a champion only through 2.8 on fresh seeds |

## 5. The first three experiments

**Before them, and not an experiment: the loadout fix** (05 steps A1 and B). In December one refused line cancelled whole kit orders, so most soldiers stayed unarmed once Megapol was lost, and every comparison measures that. The baseline of 2.2 runs without the fix and shows how often it still bites (BM-11). The fixed harness is the control arm below; every experiment reports BM-10 and BM-11.

Each experiment runs under 2.8 on the newest develop binary, with D from 2.7. The G4 fix has landed, so experiments 1 and 2 run on the fixed binary, design unchanged.

### Experiment 1: land-and-leave containment

- **Why first.** A Government takeover came first in 13 of 15 December runs. On develop aliens deployed into a building battle never return, whoever wins or leaves; only those beyond the unit limit move next door [ENGINE game/state/battle/battle.cpp `Battle::finishBattle`; game/state/rules/battle/battlemap.cpp `BattleMap::createBattle`; tests/test_battle_original_rules.cpp `building_battle_aliens_do_not_return`]. So a squad that starts the battle and leaves still empties the building; whether that saves the Government over a campaign is [MEASURE]. (The `raid_infiltrated_building` docstring saying a retreat hands the aliens back is stale.)
- **Control.** The current sweep: fight to a decision, withdraw only when badly outnumbered.
- **Treatment.** One default-off switch: on an alert under 03's containment ladder, land, enter the battle, open the abort box and read "Units Lost: N"; leave when N is 0, otherwise fight on (03 ML-8, 05 step D7). Never on a base defence, a UFO recovery or a Cult raid. `leave_battle` confirms without reading N today; the read is part of the switch.
- **Check that it acted.** In 90% of treatment runs at least one sweep ends *returned* with N = 0 read on entry and no soldier lost.
- **Read.** `healthy@D`; then BM-1, BM-2, BM-14 (both arms), BM-13.
- **Decision.** Adopt as the default containment action at p < 0.05 in its favour. Otherwise report the interval and keep the control; BM-14 still prices the action for 03.
- **Limit.** If the baseline has the Government surviving to Day 28 anyway, the endpoint has no room and the experiment waits. 03's model points that way: one Transporter drop into the Senate passes 50% in about 1.5% of trials.

### Experiment 2: base 2 off

- **Why.** The harness buys Warehouse Eight on Day 1 in every run and leaves it empty (05 H-2); the plan buys base 2 only at the schedule's `Base 2` milestone, garrison staged. In one December seed it was the building seeded with aliens: a battle at 12:10 on Day 1.
- **Control.** Current behaviour.
- **Treatment.** One default-off switch that skips the purchase. Buying it later with a garrison is section 6, item 2.
- **Check that it acted.** BM-12 shows one base in every treatment run and two in at least 90% of control runs.
- **Read.** `healthy@D`; BM-6, BM-7, BM-8; balance at Days 7 and 14.
- **Decision.** A check for harm: adopt "off" unless the treatment is worse at p < 0.05. With one base one lost defence ends the campaign, so report defeats separately. 32 per arm sees only harm of 30-40 points; say so.

### Experiment 3: the G4 fix

- **Why.** G4 was the largest known economy difference: 180,000 with 10,000 a week against the original's 100,000 with 80,000. The fix was adopted on its own test (04), not on this result; the experiment measures how far the baseline moves, so later gains are not credited to the harness.
- **Arms.** Parent and child binary of the fix commit, in two build directories selected by `OA_BUILD_DIR`. Same harness, same data hash.
- **Check that it acted.** BM-9 reads 100,000 / 80,000 in every child run and 180,000 / 10,000 in every parent run; any other reading voids the run.
- **Read.** `healthy@D`; balance after each roll; BM-3 by cause; BM-10.
- **Expectation.** Opening cash is 80,000 lower and each roll pays up to 70,000 more; at the start burn of 22,700 a week the parent loses money every week and the child does not. Inside a Day-21 window the survival bit may not move; report the balances either way.
- **After.** Every later comparison uses the fixed binary; the child arm replaces the 2.7 baseline.

## 6. Later

In this order, each only after the step before it has produced a result:

1. **Cult-raid probe.** One raid, with the record of 01 section 11: loot and proceeds, soldiers lost, clips spent, tactical score gained, aliens present, guns recovered, whether the Wolfhound reached the temple by road. The other probes of that list follow in its order; its first item (Day-1 funds, first Weekly Funding screen) is BM-9 and the balance after the Day-7 roll, read from the baseline.
2. **Base 2 on schedule.** Bought at the `Base 2` milestone with its garrison, against no base 2; BM-12 is the check.
3. **Workshop probe.** One product built and sold; the BM-17 and BM-18 readers.
4. **Raid-objective execution** and the victory chain as measured milestones (05 step E). Log which event listed the alien-system topics (unmanned wreck, lost landing, won landing), and per alien-building raid: charges carried and used, tiles destroyed per charge, minutes to the building-disabled message, aliens alive at exit, soldiers lost.
5. **The softer engine fixes, in 04's order,** each a parent/child pair like experiment 3; one re-baseline per group.
6. **A longer horizon** (Day 42 and beyond) for the income pillars, once `healthy@21` is above 0.85.
7. **Game-time cadence** (05 step C); only then is seed pairing worth testing.
8. **Cheaper tests:** scenario saves (they need a reseed-on-load option, or replicates share one random stream) and sequential looks at 16, 32, 48, 64 per arm.
9. **The learner** (05 step G): after the decisions of section 4, with a control-arm judge.

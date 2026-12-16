# Battle AI

## Retail learning

Retail learns from graded orders across battles. OpenApoc's [model](../../../game/state/battle/ai/brainmodel.h)
can score and refit those records **offline only**. No live planner calls it. Agent stat awards and
the fork's external AI tuning runs are separate systems.

The following are physical file offsets in the **non-4 CD `TACP.EXE`** (CRC32 `FEBBE39E`).
See [V-AG-14](../../superhuman-plan/evidence/adjudications.md#v_agents--v-ag-14---engine_missing-medium-high)
for the call sites, file formats and limits of the save evidence.

| Stage | Retail evidence |
| --- | --- |
| Scoring | The caller requests six classes at `0xEACBB`. The evaluator at `0xFBA54` bins integer inputs (`0xFBABD`). Each context has three outcomes: bad, even and good. The score is the expected outcome within the selected context, from 0 to 2. |
| Recording | The planner periodically flushes graded records from a 100-slot buffer to `EXPERIEN.DAT` (`0xF0013`). Each record is 114 bytes. |
| Debrief | With new records in ordinary single-player play, `0x10E6B5–0x10E6C9` keeps the newest 10,000, refits (`0xFC098`) with age weighting and writes `BRAIN.DAT`. The offline refit expects an already capped log. |
| Next battle | Initialization takes the existing-file branch at `0x6F5EB` and calls the model reader at `0x6F5FE`. `WEAPEXP.DAT` holds two separate effectiveness tables. |

**Unseen outcomes matter.** Initialization at `0xFBFFF–0xFC079` gives every class zero scores,
zero penalty and an identity matrix. Even a class above the header's observed count therefore
contributes weight 1. Skipping it can reverse a ranking. For example, after the refit below,
action 103 on record 0 in context 1 scores 0.03005749 in retail versus 1.9999325 in
[PR #1740 at 99c171ac](https://github.com/OpenApoc/OpenApoc/commit/99c171ac1fd7d4f72f79c15027020d38fa0e94f8),
the starting point for the model code.

### Independent score checks

The [regression test](../../../tests/test_battle_ai_model.cpp) reads the player's CD. Reference
values came from running the retail x86 evaluator and refit in Unicorn with in-memory file I/O.
Use `BRAIN0.DAT` (CRC32 `06492D30`) as the factory model. Refitting the 7,884 records in
`EXPER0.DAT` (CRC32 `0B7CB993`) alone does **not** reproduce that model. Record indices below
start at zero. For each triplet of probabilities, compute `(P1 + 2 * P2) / (P0 + P1 + P2)`.

- Score each squad action (1–11) on its first record and each unit action (101–112) on record 0.
  Repeat after appending a copy of squad record 11 and refitting. All 92 values across both
  contexts matched within 0.00001. The unmodified PR missed 24.
- For a separate full-log comparison after that refit, use each of the 6,393 unit records in its
  recorded context and score all 12 unit actions. The maximum absolute difference was 0.00000328
  across 76,716 scores. All top ranks agreed, with no ties for first place.
- To isolate learning from the factory/refit difference, append a copy of unit record 1128 to the
  original log. Change only its class from 3 (bad) to 5 (good) between two refits. On that input
  in context 1, action 110 rises from 0.67933824 to 1.41738909 and overtakes 106 (1.03694994).

These are rankings **before** eligibility checks and random draws. They do not establish which
orders units execute. On a separate factory probe (109, record 143), emulated normalization yielded
no usable score. The port subtracts the largest log weight within each context before exponentiating
to keep scores finite. This is not a bit-exact claim. The `4` build remains unchecked. Before live
integration, trace a squad order and a unit order through execution, grading, debrief and the next
battle in a retail campaign.

## Current OpenApoc tactics

[ai.txt](../../../tools/extractors/docs/ai.txt) already specifies Panic Run, Panic Freeze, Berserk, Default, Aggressive, Normal, Cautious, and Vanilla. OpenApoc implements a vanilla-style priority (`CTH * DAMAGE / TIME`) in [unitaivanilla.cpp](../../../game/state/battle/ai/unitaivanilla.cpp). Tactical retreat chance is `neutralizedPercent - 50` ([tacticalaivanilla.cpp](../../../game/state/battle/ai/tacticalaivanilla.cpp)).

[Cover movement](../../../game/state/battle/ai/unitaihelper.cpp#L146-L239) compares exposure at the unit's position and allied positions. Staying put can win. The fork does not yet include the original map waypoints.

[issue 265](https://github.com/OpenApoc/OpenApoc/issues/265) still wants:

- Normal: cautious engagement and potshots
- Aggressive: ignore risk — `UnitAIBehavior` returns immediately (`ai.txt` “Nothing?”)
- Panic Run: drop hands on entry; flee to an adjacent LOS block farther from the closest globally visible enemy; always run
- Wounded movement/shooting penalty and medkit use in cover (no recovered constants)
- Hostile patterns: crawl under fire, smoke, retreat, regroup

Done from the same issue: group move passes `useTeleporter=true` (full-ammo units teleport, the rest walk). Mind Shield `useItem` adds 30, cap 200 (flat TACP `FUN_0009b780` @ `0x9B780`).

TACP printable confirmation: `Cautious mode`, `Aggressive mode`, `Kneel down`, `Reserve TUs for kneel`, `Unit critically wounded`, `Unit under fire` (`0x2E0438`), `Unit has gone berserk` (`0x2DF134`), `Medi-kit`. No printable `cover`, `potshot`, or `evasive` — those behaviors stay prior-art from [ai.txt](../../../tools/extractors/docs/ai.txt), not string-backed.

Ghidra on TACP is allowed; confirm these modes before inventing new ones. Bound TACP strings for Cautious / Aggressive / Kneel / Medi-kit / Entropy Enzyme / Personal Cloaking Field still have empty function xrefs. Flat `FUN_0009b780` @ `0x9B780` is a Mind Shield *effect* candidate (type `0x05`, add 30, cap 200) and is not in the bound TACP export. Flat `FUN_000ca5d8` @ `0xCA5D8` compares type `'\t'` (9, teleporter) only — do not treat that listing as a group-teleport algorithm.

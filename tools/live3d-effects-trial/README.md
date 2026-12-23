# Live 3D battle effects trial

Not for merging. It holds the evidence tools behind
`docs/plans/2026-12-23-001-live-3d-battle-effects-plan.md`.

- `battleview.cpp` gains test-only harness commands: `gs fx doodad ID x y z`,
  `gs fx blast WEAPON x y z` and `gs fx shot WEAPON x y z vx vy vz`.
- `battleplugin.cpp` and `live3d/battle.cpp` hold a rough trial of steps 8a and 8b.
- `livefx.py` loads a save in 3D, holds it at exact game ticks and photographs the same moment
  in 3D and in Classic. `runall.sh` shows how it is called.

The scripts keep the paths of the machine they ran on. They need a private disc image and a
saved battle, which are not included.

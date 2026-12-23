# One weapon's blast at SPOT, held at fixed game ticks, in 3D and Classic.
X, Y, Z = map(int, os.environ["SPOT"].split(",")); W = os.environ["WEAPON"]; N = os.environ["NAME"]
h("control BUTTON_SPEED0 click", f"gs centre {X} {Y} {Z}", "wait 1.5"); view(); snap(f"{N}-before-3d")
print(h(f"gs fx blast AEQUIPMENTTYPE_{W} {X} {Y} {Z}")); done = 0
for t in map(int, os.environ.get("TICKS", "14,36,72,144,288,576").split(",")):
    step(t - done); done = t; print(t, end=' ', flush=True); pair(f'{N}-{t:03d}')

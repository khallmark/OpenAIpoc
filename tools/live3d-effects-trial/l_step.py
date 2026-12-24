# A blast stepped DT game ticks at a time for a clip; frames NAME-NNN-{3d,cl}.png.
X, Y, Z = map(int, os.environ["SPOT"].split(",")); W, N, DT, END = os.environ["WEAPON"], os.environ["NAME"], int(os.environ["DT"]), int(os.environ["END"])
calm(); h("control BUTTON_SPEED0 click", f"gs centre {X} {Y} {Z}", "wait 1.5"); pair(f"{N}-000")
print(h(f"gs fx blast AEQUIPMENTTYPE_{W} {X} {Y} {Z}"))
for t in range(DT, END + 1, DT): step(DT); pair(f"{N}-{t:03d}")

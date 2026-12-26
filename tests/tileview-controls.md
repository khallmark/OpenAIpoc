# Tile view input regressions

Use a turn-based battle with a selected soldier, two walkable floors and a clear
area around tile (10, 10, 0). Pause before issuing each order.

1. Switch to Strategy on floor 1. Use the battle harness command
   `tile_screen 10 10 0` and then `pick X Y` at offsets (4, 0), (4, 4)
   and (4, 7) from that corner. Expect (10, 10, 0) each time. Repeat the
   centre click with 3D disabled. Check a Classic isometric ground click too.
2. In 3D hover over an off-centre walkable tile until the path cost appears.
   Hold Z for a quarter turn without moving the pointer. Repeat by scrolling.
   The cursor must match `pick X Y` on each frame, with the old path and
   attack cost gone on a tile change. Compare J and a click from the same
   starting state. Move selection by keyboard and turn again. The keyboard
   selection must stay put until the pointer moves.
3. Hold Z, tap Tab, release Z, tap Tab again. Compare two successive
   `view3d` readings after returning. Yaw must stay fixed. Repeat with X,
   then R and F for pitch. Repeat in the city with Q, E, R and F.
4. Order the soldier on floor 1 to floor 2. Before the soldier moves, inspect
   the destination on Strategy. Expect sprite 483 on floor 1 and 482 on floor
   2. Reverse the trip and verify that the icons swap.

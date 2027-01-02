# 0006 · Walking an area

**Experimental for 0.2** · [Movement and controls](../design/05-how-the-player-experiences-a-game.md)

From the bridge a player can walk along the road to the dragon or
approach the rail to wave at a moving passenger. A single horizontal
interval cannot distinguish those positions.

A rectangular room uses all four arrows for walking, checks both axes
of reach and suggests an action on **Z**. Holding **X** moves the cursor
into a menu of available actions and items. The player stays still while
timers and performances continue. Release **X** to cancel or press **Z**
while holding **X** to confirm. Monkey Lives records the menu as `picker`.

The declaration extends the existing walk bounds with a pair of vertical
limits. All rooms use the same menu, reach rules and inventory. Rooms
without walking keep Left/Right for target selection outside the menu. Diagonal input advances one pixel on each free
axis. The bounds apply to the player's top left. This experiment covers
open floors. Obstacles and automatic routes remain design goals.

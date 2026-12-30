# 0006 · Walking an area

**Experimental for 0.2** · [Movement and controls](../design/05-how-the-player-experiences-a-game.md)

From the bridge a player can walk along the road to the dragon or
approach the rail to wave at a moving passenger. A single horizontal
interval cannot distinguish those positions.

A rectangular room uses all four arrows for walking, checks both axes
of reach and suggests an action on **Z**. **X** opens the other actions
and carried items when available. It keeps the player still and leaves
timers and performances running. The menu can close without performing
an action. Monkey Lives records the menu as `picker`.

The declaration extends the existing walk bounds with a pair of vertical
limits. Older horizontal rooms keep Up/Down for verbs. Rooms without
walking keep target selection. All modes share the same actions, reach
limits and inventory. Diagonal input advances one pixel on each free
axis. The bounds apply to the player's top left. This experiment covers
open floors. Obstacles and automatic routes remain design goals.

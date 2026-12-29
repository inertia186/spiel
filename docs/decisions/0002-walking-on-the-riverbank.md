# 0002 · Walking on the riverbank

**Experimental for 0.2** · [Player controls and proximity](../design/05-how-the-player-experiences-a-game.md)

The Ride used the same button to select a staircase across the dock
as it did to select a window overhead. The player should still see the
window from a distance, but must reach the stairs to climb.

Let a room opt into a horizontal walk interval and let individual verbs
specify their reach. The dock needs one row of movement. A navigation
mesh or automatic pathfinding would add cartridge cost without helping
this scene. Keep scene geometry in SPIEL so the runtime can work with
other stories. Up/down cycles through actions while left/right walks.

The kitchen uses the same interval and action ranges. Walking past the
window brings the pie into reach. Walking back to the landing makes
the stairs available again. The other demos retain target selection. All three
carts include the shared interpreter, so their digests change together.
Record fresh lives for rebuilt carts. Keep the original 0.1.0 package
for playing back recordings from that release.

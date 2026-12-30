# 0004 · Boarding the ride

**Experimental for 0.2** · [Background events](0003-background-events.md)

The Ride begins with a moving street, a knight's challenge and an
unscheduled stop. A player reading a line should still see it all. A
recurring event would eventually restart the approach. A foreground
entrance would lock the controls.

A room can opt into `on enter background`. Treat that as a one-time
background event due after the first input tick. Use `after N ticks`
for a later cue, either in the background or as a cutscene. Both use
the existing task scheduler. The compiler stores a one-time delay as
a negative interval. The runtime counts down its absolute value once.
There is no extra timer field in existing stories.

Let objects move like actors so the template can scroll the scenery
with the window. Let an actor or object use a rectangle of tiles for
each frame so the dragon can be animated like the child. The engine
still measures reach from the top left. Inventory icons stay one tile.

A boat, staircase and bridge reach the same riverbank at different
points. An optional `at X Y` on `go` supplies the landing for this
visit. It avoids copies of the room and flags to identify the last
exit. Plain `go` still uses the original placement.

Existing source keeps its behavior. Rebuild carts and record new lives
because the shared runtime changed. The story, artwork and tests in
[The Ride](../../src/spiel/examples/ride) were created for this example.

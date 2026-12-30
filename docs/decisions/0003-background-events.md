# 0003 · Background events

**Experimental for 0.2** · [Execution model](../design/04-the-spieler-execution-model.md)

An ordinary boat pass took control for 53 ticks. A train announcement
required two button presses before the player could answer the porter.
Both events should be part of the room while the player acts.

Let the author opt into `on event NAME background`. Keep the existing
foreground behavior for plain events and allow the explicit spelling
`on event NAME cutscene`. Changing the default would silently change
the timing and input requirements of existing stories.

A background timer owns at most one task. It uses the same instructions
as a foreground task, with timed speech and no input, inventory transfer,
room transition or control of the player. This bounds the number of tasks
by the authored timers. Advance them in source order after foreground
input so a wave can reach the passing boat on the same tick. Share one
caption area and release all room activity on departure.

All three example carts include Spieler. Record fresh Monkey Lives for
the new binaries and keep earlier recordings with their original carts.

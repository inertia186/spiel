# Inspect a Monkey Life

**Experimental in the development checkout.** The first Backstage tool
works at the command line. The [full workbench](../design/14-debugging-and-the-development-environment.md)
is still a design goal.

## Follow a puzzle

Can you tell whether the child waved back before the dragon boarded?
Record one trip in native PICO-8. Choose an output directory that does
not exist yet.

```sh
spiel test --demo ride --life two_rows --output .tmp/river
life=.tmp/river/ride-two_rows-1.json
spiel inspect "$life" --watch flag.waved_back flag.guest has.photo
```

Look for `flag.waved_back=true` in the kitchen, `flag.guest=true` on
the boat and finally `has.photo=true` back on the riverbank. A room
change always gets a line. A dash in a field means that value is absent.
Buttons on a line are the buttons held on that tick. A dash in the
button column means the player had released all buttons.

Omit `--watch` for a timeline of room changes, controls, speakers,
choices, inventory, flags and poses. Add `--at` to read the full state
of a single tick, counting from 1. Positions are in pixels. Use any keys
from the state as watches.

```sh
spiel inspect "$life"
spiel inspect "$life" --at 106
spiel inspect "$life" --at 788 --watch at.dragon speaker ambient_speaker
```

These commands read JSON offline. They work even if you have changed
the story since recording. A failed expectation shows its source line.
An incomplete recording shows how far the player got. Checking a saved
trace cannot establish that a new build behaves the same way.

## Why did the dragon stay behind?

Record two lives with `--trace`. Both players wave to the child. Only one
boards with the dragon. Look at the exact tick each player boarded.

```sh
spiel test --demo ride --life wave_back --trace --output .tmp/alone
spiel test --demo ride --life rail_wave --trace --output .tmp/together
spiel inspect .tmp/alone/ride-wave_back-1.json --trace --at 462 \
  --watch flag.waved_back flag.covered flag.guest
spiel inspect .tmp/together/ride-rail_wave-1.json --trace --at 584 \
  --watch flag.waved_back flag.covered flag.guest
```

In the first recording, `if covered` is marked `[skipped]`. Nobody has
agreed to take over the dragon's job. In the second, both conditions
are marked `[entered]` and the next instruction sets `guest`. The room
column shows where the player ended the tick. The source lines show
the order of events, including the departure.

Use `spiel inspect RECORDING --trace` for the complete sequence of
authored instructions. Add `--watch` to limit it to room or field
changes, or `--at` for just one tick. Tick 0 in the timeline is game
startup. The player can keep moving or reading a line for many ticks
without another SPIEL instruction running.

The recorder saves a map of the story's executable lines, including
dialogue and source paths, and an ordered list of instructions. Be
mindful of unpublished content when sharing the JSON. You can read it
offline after editing your story. Native replay checks the original
cartridge, the recorded steps and the end-of-tick states. The map
describes the recorded version. New edits may have shifted line numbers.
The tracer runs only in temporary test builds. A shared item instruction
shows the definition followed by `via` and the calling line. To follow a
letter into the bag, record `spiel test --demo moonpost --life early_shift
--trace --output .tmp/post` and run
`spiel inspect .tmp/post/moonpost-early_shift-1.json --trace --at 1`.

## Check the rail

The `rail_wave` life approaches the same passenger from the bridge.
The child appears on tick 419, one pixel out of reach. On tick 420
the player takes the last step to the rail. The knight speaks on
tick 451 with **X** held and the wrench selected. Releasing **X** puts Wave back
on **Z**. Try these four ticks with `--at` to see what changed.

```sh
spiel test --demo ride --life rail_wave --output .tmp/bridge
rail=.tmp/bridge/ride-rail_wave-1.json
spiel inspect "$rail" --at 419 --watch at.player at.kid target verb
spiel inspect "$rail" --at 420 --watch at.player at.kid target verb
spiel inspect "$rail" --at 451 --watch picker item ambient_speaker
spiel inspect "$rail" --at 453 --watch picker item verb ambient_speaker
```

## Reproduce one frame

Add `--png` to replay from the beginning through the selected tick in
native PICO-8. The knight is still doing the dragon's job at tick 788
of the example above. See if you can read both characters' lines.

```sh
spiel inspect "$life" --at 788 --png .tmp/river/arch.png
```

SPIEL checks the cartridge fingerprint and compares every recorded
state through the chosen tick before saving a new 128 by 128 PNG. It
never overwrites an existing image. The picture uses the default PICO-8
palette. Custom display palette changes are outside this first capture
tool. Capture code goes only into a temporary test cart.

A frame can help diagnose a failed expectation or a later crash.
Reproducing a frame checks only the prefix of the recording. Use
`spiel test --replay "$life"` to check the entire run and all its
expectations.

## Test your own adventure

```sh
spiel example lamp attic
spiel build attic/lamp.spiel
spiel test --cart build/lamp.p8 --lives attic/lamp.lives.spiel \
  --life last_boat --output .tmp/attic
spiel inspect .tmp/attic/cart-last_boat-1.json --at 16 \
  --cart build/lamp.p8 --png .tmp/attic/door.png
```

To trace your own adventure, give the runner the source files in build
order. It can then record the line numbers. Use `--template` when the
art cart has a different name, just as with `spiel build`.

```sh
spiel test --source attic/lamp.spiel --trace --lives attic/lamp.lives.spiel \
  --life last_boat --output .tmp/lines
spiel inspect .tmp/lines/cart-last_boat-1.json --trace
spiel test --replay .tmp/lines/cart-last_boat-1.json --cart build/lamp.p8
```

To capture a frame from a custom game, supply its original compiled
cart with `--cart`. Only run carts you trust. To test a different
[scripted life](../language/SPIEL.md#writing-a-life), pass its name to
`--life`. It runs once at `--first-seed`. With `--life monkey` only
random runs are recorded, using `--seeds` and `--frames`. With no
selection the usual scripted and random suite runs.

Use `spiel test --demo ride --compact --life hollow_arch` to record the
other solution with a [compact build](../compiler/PRECOMPILER.md#compact-stories).
The recording remembers the demo format. Replay and frame capture pick
it up automatically. For a custom game, supply the same cart that produced
the recording, whatever format it uses.

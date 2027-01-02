# Spieler

Spieler is the optional adventure engine in the [SPIEL framework](../../VISION.md).
It runs scenes written in the [SPIEL language](../../docs/language/SPIEL.md) on PICO-8.

The name comes from Disney's ride spielers, the cast members who narrate
the ride. In our first adventure, Spieler has to keep the story going
after the player gets off the boat.

Authors write `.spiel` files. The [scene compiler](../../src/spiel/scene.py)
turns them into cartridge data. [Spieler](../../src/spiel/runtime/pico8/spieler.lua)
runs the compiled scenes during play. Feynjong uses the [pack-only
precompiler](../../docs/compiler/PRECOMPILER.md) and ships without Spieler.

## Try the first two sketches

Open **SPIEL** in Cartport (`#spiel`) and choose **The Ride** or
**The Station**. Press the play button inside the game to start. The
arrow on each cartridge downloads the same demo for native PICO-8.
Expand **Read the SPIEL source** below the controls to see the scripts
used to build the selected cartridge.

To run from the repository root, use Python 3.10 or newer and native
PICO-8. Set `PICO8_BIN` if it lives outside the default macOS location.

```sh
spiel run ride
spiel run station
```

While the yellow arrow points into the scene, walk with the arrows or
use **Left/Right** to select a target in rooms without walking. Press
**Z** for the suggested action. In dialogue, use **Up/Down** to pick a
reply and **Z** to answer or advance. Each press of **Z** acts once.
Release it before advancing again, even if the action opened a choice
or took you to a different room.

When **Hold X Menu** appears, hold **X** to bring the cursor into the
options panel. Keep holding **X** as you use **Up/Down** to choose an
action or **Left/Right** to choose an item. Press **Z** to confirm.
Let go of **X** without confirming to return empty-handed to the scene.

- **Ride (0.2 experiment).** Look at the lit window or talk to the kid
  while the boat rounds the bend. The knight calls out, the dragon
  takes a breath and the ride stops. When the work lights come on, use
  **Left/Right** to select **Dock** and **Z** to step off. The boat
  waits while you read. Walk right past **Board** until **Climb** appears.
  Press **Z** to go upstairs.
  Walk right from the landing until **Window** appears. Hold **X** and use
  **Up/Down** to choose an action. Wave through the closed window, then open it and
  wave again. “You wave. Watch the boats!” confirms the gesture.
  You can keep moving. After the child replies, walk farther right to examine
  the pie. Walk left to the stairs and press **Z** to descend. Follow
  the clue to find a tool and take it upstairs. At the pie, hold **X**,
  press **Right** to pick the wrench and **Z** to use it. At the open
  window, hold **X**, choose the pie and press **Z**. Stay
  upstairs for the next boat. Try walking as it arrives or waving while
  it sails past. The child's comment clears automatically. Descend the
  stairs, board the boat and look at the same window from the water.
  Try talking to your fellow passenger again. Past the stairs, cross
  the bridge. All four arrows walk here. The golden rail looks down
  on the boats. Follow the dock sign left and press **Z** at **Return**
  anywhere along the left edge.
- **Station.** Talk to the porter. Highlight the second question and
  wait for the announcement. Change your answer and press **Z** while
  the announcer speaks. Pick up the claim ticket. With the porter
  selected, hold **X**, press **Right** and then **Z**. The announcement needs no acknowledgement.

These controls describe the source checkout. Cartport builds from a pinned
SPIEL revision and may show an earlier version.

## Two rows

<details>
<summary>How to get the dragon a ride (spoilers)</summary>

1. On foot, walk right past the stairs and **Cross** the bridge. Walk up
   to the dragon and invite him along. If you decline, ask him again.
2. Walk left to the knight. Ask him to cover for the dragon. You can
   keep talking when another boat comes through the arch. Or take the
   wrench to the bridge. Try it on top, then on the loose nut underneath
   on the riverbank. The tuned arch can supply the roar instead. You can
   tune it before or after meeting the dragon.
3. Walk down to the gold rail near the middle of the bridge. When a
   boat passes, press **Z** to wave. Or return at the left edge next to
   the post. Walk left to the stairs and climb to the window. Open it and wave. Wait for a wave back. A wave returned
   before the invitation counts too.
4. Back on the riverbank, walk left to **Board**. Once you hear the roar, select
   **Arch** and **Sail on**. Keep the photo. You can show it to the
   dragon by holding **X**, selecting the photo and pressing **Z**.
   The pie puzzle works independently.

</details>

This is one short version of the [game vision](https://github.com/inertia186/cartport/blob/4bbdeaa/game-specs/untitled-adventure/VISION.md).
The rooms and conversations live in SPIEL. The art template draws the
moving town, work lights, boats, flames and souvenir.

## Build and check

`spiel build ride` and `spiel build station` write standalone carts under
`build/`. See the [tutorial](../getting-started.md) to edit a copy.
Edit the [riverbank](../../src/spiel/examples/ride/riverbank.spiel),
[kitchen](../../src/spiel/examples/ride/kitchen.spiel),
[bridge](../../src/spiel/examples/ride/bridge.spiel) or [station](../../src/spiel/examples/station/station.spiel).
The [ride](../../src/spiel/examples/ride/ride.p8) and
[station](../../src/spiel/examples/station/station.p8) art templates supply the sprite
sheet and a `backdrop()` drawing function. The compiler inserts the same
engine and a different story table into each template at `-- insert spieler`.
Generated carts are disposable.

From an installed checkout, run `python -m unittest discover -s tests -v`
to check both programs and play scripted inputs through native PICO-8. The [checks](../../tests/test_spieler.py)
also exercise invalid source, the 180-tick boat interval, animation
completion, leaving and reentering, ambient speech and cutscene interruptions.

These measurements are for 0.1.0, before the walking experiment.
The native token counts exclude test code. Compressed counts are the
code lengths from the exported PNG headers.

| Build | Lua tokens | Compressed code | Story sprites |
| --- | ---: | ---: | --- |
| Shared runtime alone | 1,708 | Unmeasured | None |
| Ride | 3,261 | 4,604 bytes | 1–6, 16–18 |
| Station | 2,317 | 3,604 bytes | 1–5 |

## Monkey Lives

A life starts the game from scratch and drives it through the player's
controls. Run `spiel test` for all three examples, or select one with
`spiel test --demo ride`, `spiel test --demo station` or `spiel test --demo lamp`.

Each demo gets two kinds of playtester.

- **A scripted player** follows a [test script](../../docs/language/SPIEL.md#writing-a-life)
  and checks the results at specific ticks. [The Ride](../../src/spiel/examples/ride/ride.lives.spiel)
  checks that the landing stays available through a conversation, the
  reach boundaries on foot, the child's reply and the return trip. Its second life, `loose_pie`, checks
  tool use, a wrong target, inventory persistence across visits and
  the passenger's reaction to the pie. In `passing_boat` the player walks
  on the arrival tick, waves and heads downstairs before the boat leaves.
  The fourth life, `two_rows`, takes the player through all five rooms,
  gets the dragon aboard and shows him his photo. In `hollow_arch`,
  the player takes the wrench and finds a second solution to the roar.
  In `rail_wave` the player moves diagonally, opens options, cancels
  during the knight's speech and reserves the seats from the bridge.
  [The Station](../../src/spiel/examples/station/station.lives.spiel) checks
  simultaneous announcements, dialogue choices and the ticket exchange.
- **A monkey** tries random presses, holds, chords and releases for 360
  ticks. Its own random stream keeps the buttons independent of random
  draws in the game. The runner reports which rooms each life reached.

The [runner](../../src/spiel/lives.py) prints the directory where
it saves each JSON recording. To run ten seeds and revisit one of them,
choose a new output directory outside version control.

```sh
spiel test --demo ride --seeds 10 --frames 600 --output .tmp/boats
spiel test --replay .tmp/boats/ride-monkey-7.json
```

To isolate one story, use `--life two_rows` with `--demo ride`. To test
only random inputs, use `--life monkey`. [Inspect a recording](../testing/inspect.md)
with `spiel inspect` to find changes to a flag, see the buttons held at
a tick or reproduce a particular frame.

The scripted lives run once at the first seed. Random lives use consecutive
seeds starting at `--first-seed` (default 1, maximum 32767). For another
Spieler game, pass `--cart game.p8` and optionally `--lives game.lives.spiel`.
Supply the same compiled cart with `--cart` on replay. To find out
[which branch ran](../testing/inspect.md#why-did-the-dragon-stay-behind),
record with `--trace` using a demo or `--source` and the story files.
The trace includes the script text and source locations.

The [test driver](../../src/spiel/runtime/pico8/spieler-lives.lua) runs in a temporary
copy of the cart. It calls the real update and draw functions each tick,
checks the active room, controls, tasks and timers, and records the seed,
button masks and observed state. The runner starts a fresh PICO-8 process
for every replay, checks the cartridge's SHA-256 fingerprint and reports
the first differing tick or failed expectation. A failing run leaves its
inputs and any captured states in the recording directory.

Test code and tapes use space only in the temporary cart. The driver
models `btnp` on press edges and the clock at 30 ticks per second.
These checks cover game state. A captured image shows one draw from a
verified replay. Readability in motion and whether a player can discover
a solution still need playtesting.

## Design

An author should be able to write a second adventure without editing
the interpreter. The [untitled ride adventure](https://github.com/inertia186/cartport/blob/4bbdeaa/game-specs/untitled-adventure/VISION.md)
is the first game to try it with.

Borrow the idea behind SCUMM. Give authors a small language for staging
scenes and let a shared PICO-8 program run them. Design the instructions
for our own games. Running original SCUMM game files is outside the scope.

## What the author writes

Draw a room, place its actors, objects and exits, then describe what
happens when the player does something or an event occurs. A verb can
belong to a particular object. The kitchen window can offer **Wave**
without adding that word to every game's controls.

See the [SPIEL language draft](../../docs/language/SPIEL.md) for the rules and examples.
This excerpt from [the kitchen](../../src/spiel/examples/ride/kitchen.spiel) shows how
an author connects a player action to a later event.

```text
  on open window within 15
    if window is idle
      show window open

  on use pie with window within 15
    if window is idle
      say player "i'll have to open it first."
      stop
    remove pie
    show window with_pie

  on wave window within 15
    if window is idle
      say player "all i can see is me waving."
      stop
    play player wave
    set wave_pending

  on event boat_passes background
    show kid idle at 8 80
    move kid to 48 80 over 20 ticks
    if wave_pending
      clear wave_pending
      play kid wave
      wait kid
      set waved_back
      if covered
        unless has photo
          say kid "two rows saved! come aboard!"
    if window is with_pie
      unless pie_noticed
        set pie_noticed
        say kid "that's funny. that pie's been missing for twenty years."
    move kid to 112 80 over 32 ticks
    # Catch a greeting sent as the boat pulls away.
    if wave_pending
      clear wave_pending
      play kid wave
      wait kid
      set waved_back
      if covered
        unless has photo
          say kid "two rows saved! come aboard!"
    hide kid
```

The precompiler resolves `window` to the artwork and records its position.
It compiles `on wave window within 15` into an action with a reach limit. Only the interpreter
can tell whether the player has opened the window when they wave.

The child checks for a wave under the window and again just before
leaving. You can walk and wave during the crossing. Leave the kitchen
and the greeting expires.
The game can still remember a kid who waved back.

The pie stays on the sill across visits. The passenger notices it once,
after returning any pending wave. If you leave before the boat arrives,
the next pass you see upstairs still triggers the line.

## What Spieler does during play

- Let the player select a target, choose a verb or use a carried item
  on it. Look up the matching script and fall back to a response the
  author supplied for that verb.
- Keep object frames, inventory and story flags across room changes.
  Restore the room's starting positions and visibility on each visit.
- Run instructions until a script ends or needs to wait for movement,
  animation, a line of dialogue or a player choice. Remember where to
  resume while the rest of the room keeps moving.
- Run background events alongside the player. Show their speech in timed
  captions above the scene. Reserve input for the foreground. A cutscene
  can suspend a choice and restore it afterward. Cancel room events and
  captions on departure.

## How a game ships

Keep one interpreter source in `src/spiel/runtime/pico8/`. The sketches compile
the language examples directly so the examples stay playable. The
compiler's `assemble(template, paths)` also accepts a game's own art
template as text and a list of paths to its story files. It returns
the source of a standalone cart.

Measure again as scenes are added. The default build writes the
instruction tables as Lua literals. [Compact builds](../compiler/PRECOMPILER.md#compact-stories)
read those tables from a string at startup and use fewer tokens in the
examples. Both run the same engine.

## How we'll know it's reusable

1. Run the kitchen scene. Wave through a closed window, open it, wave
   again and get exactly one reply. Leave before the next reply and
   check that it doesn't follow you downstairs.
2. Swap in a tiny railway station. Give the porter a claim ticket to
   collect a suitcase while a train announcement plays. Switch the event
   to `cutscene` and check that the exchange still completes exactly once.
3. Build both with identical interpreter source. Only the game data
   and assets should change. If the station needs a special case in
   the interpreter, find the missing general operation or simplify
   the scene before writing more rooms.

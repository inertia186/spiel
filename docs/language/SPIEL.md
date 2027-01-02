# SPIEL language draft

**Scripted PICO-8 Interactive Event Language**

Use the [SPIEL framework](../../VISION.md) to pack game data or describe
interactive scenes. The [precompiler](../../docs/compiler/PRECOMPILER.md) handles the parts
known at build time. [Spieler](../../docs/engines/SPIELER.md) interprets compiled scenes
during play.

The first implementation has two build paths. The [table packer](../../src/spiel/pack.py)
handles Feynjong and Oscillarium. The [scene compiler](../../src/spiel/scene.py)
builds the playable examples. Combining both kinds of statement
in one source file is still a proposal.

The current sketch uses lowercase printable ASCII for dialogue, wraps
speech at 29 characters over three rows per page and limits choices
to 28 characters per option. Entity names fit 12 characters and verbs
fit 11. Durations and timer intervals fit 1–32767 ticks. Art comes from
fixed sprite slots in each demo's template.

## Example programs

- [Feynjong](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/feynjong/feynjong.spiel) asks for one generated table. Its
  existing Lua code runs the game.
- [Oscillarium](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/oscillarium/oscillarium.spiel) packs two tables.
  Its exhibits refer to waves by name.
- [Riverbank](../../src/spiel/examples/ride/riverbank.spiel),
  [kitchen](../../src/spiel/examples/ride/kitchen.spiel) and
  [bridge](../../src/spiel/examples/ride/bridge.spiel) form one game. A player can open a window upstairs, wave at a passing
  child and see the open window from the river.
- [Station](../../src/spiel/examples/station/station.spiel) is a separate game. An announcement
  runs alongside a conversation or a luggage exchange.
- [Moonpost](../../src/spiel/examples/moonpost/moonpost.spiel) uses the
  same `collect` definition as The Station for two letters.

Here is the entire wave interaction from the player's side.

```text
  on wave window within 15
    if window is idle
      say player "all i can see is me waving."
      stop
    play player wave
    set wave_pending
    notice "you wave. watch the boats!"
```

Only the `idle` frame is closed. The player can wave through both
`open` and `with_pie`. The flag remembers that a passenger still owes
us a wave. The notice acknowledges your wave on that very tick.
Only the child waving back counts as a reply.

## Reading a source file

The build supplies the cart root and an explicit list of UTF-8 `.spiel`
files. Read them together as one program. A file can refer to a name
declared later or in another file. There is no implicit directory scan.
Compile the examples above separately, keeping the three ride files
together.

- Write one statement per line. Indent each block by two spaces. A
  dedent ends a block. Reject tabs, skipped levels and empty blocks.
  Ignore blank lines and text from `#` to the end of the line outside
  a string.
- Names match `[a-z][a-z0-9_]*`. Keywords have meaning in their grammar
  position, so `open` can be both a verb and a frame. Display underscores
  as spaces in action menus. Numbers are unsigned decimal integers.
- Double quotes enclose single-line strings. Use `\"` for a quotation
  mark and `\\` for a backslash. Report text the cart cannot display at
  build time. Never silently truncate a line or option.
- In the forms below, uppercase words stand for values, brackets mark
  optional words and `...` allows more of the preceding value. Authors
  type the lowercase words literally.

### Which lines can contain other lines?

| Where | Allowed statements |
| --- | --- |
| Top level | `import`, `define`, `pack`, `start`, `flag`, `actor`, `object`, `item`, `room`, `fallback` |
| Inside an actor, object or item | `frame`, `animation`, and `property` on items only |
| Inside an item definition | [Item instructions](#reusable-item-actions) |
| Inside a room | `place`, `walk`, `every`, `after`, `on` |
| Inside a handler, branch or option | [Actions](#writing-actions), including nested branches and choices |
| Inside `choose` | `option` only |

Only entity declarations can omit their block when they have no children.
Statements such as `place`, `pack` and `say` always occupy a single line.

## Build instructions

```text
pack "PATH" as OUTPUT
```

The game registers each output with its packer and destination. Paths
resolve inside the cart root. For Feynjong, `pack "deals.json" as deals`
passes the existing JSON to the [deal packer](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/feynjong_deals.py)
and replaces only the contents of the marked `deals` table. SPIEL has
no tile vocabulary. Another game could register a sprite region or sound
slots in the same way.

Build pack instructions separately from a story. A program of
pack instructions alone ends here. It adds no interpreter, entry point
or event data. A build checks every input, reference and write region
before changing the cart. Reject unknown outputs, paths outside the
cart, conflicting writes and overflow. Rebuilding unchanged inputs must
produce identical bytes.

## Declaring a story

```text
start ROOM
flag FLAG
actor NAME sprite N [size WIDTH HEIGHT]
object NAME sprite N [size WIDTH HEIGHT]
item NAME sprite N
room ROOM
  place NAME at X Y [hidden]
  walk from LEFT [TOP] to RIGHT [BOTTOM]
  every N ticks emit EVENT
  after N ticks emit EVENT
```

A story has one starting room. Declare each room, flag and entity once
across the program. Actors speak and move, objects can move, and items
can go into inventory. The player is an ordinary declared actor
named `player`. Each room places the player once. Place each other
entity at most once per room. Placements, timers and handlers are
independent lists and can appear in any order.

A sprite starts at an 8 by 8 tile, numbered 0–255. Actors and objects
can span multiple tiles. For example, `actor dragon sprite 32 size 4 3`
draws a 32 by 24 pixel actor. Use the same tile dimensions for every
frame and animation of the actor. Each rectangle must fit on the 16 by
16 sprite sheet. Inventory items occupy one tile.

Coordinates locate the sprite's top left in pixels from the top left of
the screen, with both axes in 0–120. Draw in placement order. A visible
placement with actions is selectable by name, even when sprites overlap.
The art in the examples is specified by slot only.

An entity declaration may have an indented block of named frames and
animations. The two forms are `frame NAME N` and
`animation NAME every N ticks frames SPRITE ...`. The window has three
poses. The kid's wave lasts 20 ticks.

```text
object window sprite 16
  frame open 17
  frame with_pie 21

actor kid sprite 4
  animation wave every 5 ticks frames 5 6 5 6
```

The declared sprite supplies the initial frame `idle`. Frame and
animation names belong to their entity and must be distinct, including
`idle`. An animation plays its nonempty list of sprite numbers once,
holding each for the stated duration, then reveals the current frame.

| Lifetime | What it remembers |
| --- | --- |
| Game | Flags, initially false. Each entity's current frame. Each item's location. |
| Room visit | Positions, visibility, running animations, timers and pending events. Recreate these on entry. |
| Handler | Next instruction, unfinished waits and any open dialogue choice. |

An item has at most one starting placement in the game. An unplaced
item starts offstage. Only an item located in the current room can be
drawn or selected there, even after `show`. A carried or removed item
stays absent from its original room on a return visit. Starting a new
game resets all state.

## Reusable item actions

**Experimental in the development checkout.** The Station and Moonpost
both put an item in the bag and acknowledge the pickup. Each item supplies
its own wording. Here are the relevant lines for one letter.

```text
import inventory

item sunrise sprite 5
  property pickup "sunrise letter in your bag."
  property delivery "the lark breaks the seal."

room hill
  place player at 48 82
  place sunrise at 48 69
  place lark at 12 76
  on take sunrise within 13
    do collect sunrise
  on use sunrise with lark within 13
    do deliver sunrise
```

The [inventory library](../../src/spiel/examples/library/inventory.spiel)
is a bundled SPIEL file. Import it once at top level. `collect` expands to
`give` and a pickup notice. `deliver` expands to `remove` and a delivery
notice. Only the properties read by each call are required. A notice
still has to fit on one line. Use a normal handler to decide who can
receive the item and when.

Write your own definitions in the story or another explicitly listed
source file. For instance, give each item a `property description "a wax seal."`
using lowercase ASCII text. Then call `do describe sunrise` in a handler.

```text
define describe item
  say player description of it
```

The body of `define NAME item` is a nonempty list of `give it`, `remove it`,
`notice PROPERTY of it` or `say player PROPERTY of it`. Here `it` always
means the named item passed to `do`. Properties are fixed text. Definitions
can appear after calls. Duplicate names are errors. Calls inherit the
handler's restrictions, including background inventory rules. The compiler
resolves each call before writing the cart. A source trace shows the
definition and the calling line. See the
[design trade-offs](../decisions/0008-item-vocabulary.md).

## Walking and reach

This 0.2 experiment uses the dock and kitchen in The Ride.

```text
room riverbank
  walk from 6 to 94
  place player at 12 100
  place stairs at 50 98

  on climb stairs within 8
    go kitchen
```

Each room chooses its own controls. Omit `walk` for target selection,
supply just the left and right bounds for horizontal movement or include
both vertical bounds for four directions. Use one `walk` declaration
per room.

`walk from LEFT to RIGHT` enables horizontal movement.
Both endpoints are inclusive, in 0–120, with LEFT less than RIGHT. Start
the player inside this interval. Each tick of left or right moves the
visible player one pixel along the current row while the controls are free.
Background events leave them free.
An optional player animation named `walk` loops while moving. Place the
stairs sprite at the foot of the stairs where the player can reach it.

`walk from LEFT TOP to RIGHT BOTTOM` defines an inclusive rectangle
of player positions. Use increasing endpoints on each axis. The bridge
uses `walk from 12 55 to 76 70`. Each held direction moves one pixel
per tick on its axis. A diagonal press can move one pixel along both
axes. At an edge the player can still move along the other axis. Use
`go bridge at 54 70` to arrive at the front rail.

`on VERB TARGET within N` offers the action only when the visible player
and target's top-left positions differ by at most N pixels on **each**
axis (1–120). At x=41
the stairs are out of reach. At x=42 the player can climb. A verb without
a range, such as looking at the window, remains available from anywhere.
The same verb and target can have only one handler. An out-of-range
handler also suppresses the fallback for that verb on that target.

Walking suggests the nearest available target by that same distance,
with placement order breaking ties. In a room without `walk`, Left/Right
selects a target. **Z** performs the action shown beside it. Holding Z
through a room change, dialogue page or menu confirmation cannot trigger
the next action. Release Z and press it again.

Hold **X** when the menu prompt appears. The yellow cursor moves from
the scene to the options panel. Up/Down cycles through target and verb
pairs. Left/Right cycles through carried items and `hand` (empty hands).
Keep **X** held and press **Z** to act. Release **X** first to cancel
and restore the suggested action. The player stays still in the menu.
Background speakers and boats continue. The available actions change
as moving targets enter or leave reach.

In the [kitchen](../../src/spiel/examples/ride/kitchen.spiel), the window
and pie are both within reach at the counter. Spieler suggests examining
the nearer pie. Hold **X** and press **Down** to select the window.

Item interactions can use the same reach limit. In The Ride the player
must be within 13 pixels of the pie to examine it or use the wrench.

```text
  on use wrench with pie within 13
    give pie
    say player "the pie comes loose. the steam comes with it."
```

Selecting an item keeps the current target if it is still available.
The item selection ends when the menu closes.
The `give` instruction moves the pie into inventory. The wrench stays there
too unless the handler explicitly removes it.

Using the pie on the open window runs `remove pie` and `show window with_pie`.
The window shares its frame across rooms, so the pie appears on the sill
from either side and stays off the kitchen counter.

## Choosing what runs

Each `on` begins a nonempty action block inside a room. Each `fallback`
begins one at the top level. There is at most one handler per exact
trigger in its scope.

| Form | Trigger |
| --- | --- |
| `on enter` | The room has been set up, before input begins. |
| `on enter background` | Start once per visit, after the first tick of player input. |
| `on leave` | A transition is about to discard this visit. |
| `on VERB TARGET [within N]` | The player picks an action for a visible placement in range. |
| `on use ITEM with TARGET [within N]` | The player applies a carried item to a visible placement in range. |
| `fallback VERB` | A requested action has no exact handler in this room. |
| `on event EVENT background` | Run alongside the player's actions when the timer fires. |
| `on event EVENT cutscene` | Take control at the next safe point. Plain `on event EVENT` has the same behavior. |

Verbs such as `wave` or `climb` come from the author. Reserve `event`,
`enter`, `leave` and `use` for their special forms. Offer a target's
verbs in source order. A game can also offer a common verb like `look`
on every target by declaring `fallback look`. Append these verbs in
declaration order, skipping duplicates. With an item selected the player
may try it on any visible target unless the exact pair is out of range.
An out-of-range pair suppresses `fallback use` too. Try the exact pair, then `fallback use`,
then a neutral refusal. Only offer `use` with a carried item. Hidden
targets cannot be selected.

Speech, movement and visual actions require a placement in the handler's
room. For a fallback, check that requirement in every room. Inventory
actions and tests refer to game state and can use unplaced items.

## Writing actions

| Form | Effect |
| --- | --- |
| `set FLAG`, `clear FLAG` | Write true or false. Repeating the operation is harmless. |
| `if TEST`, `unless TEST` | Run the indented block if the test is true or false, respectively. An optional sibling `else` handles the other result. |
| `show NAME FRAME [at X Y]` | Set the persistent frame, make the placement visible, cancel its animation and optionally reposition it. |
| `hide NAME` | Hide the placement and cancel its animation. Keep its frame. |
| `play NAME ANIMATION` | Start or replace an animation and continue immediately. |
| `wait NAME` | Pause until that entity's animation finishes. Continue immediately if idle. |
| `move ACTOR_OR_OBJECT to X Y over N ticks` | Move in a straight line. Resume on arrival. |
| `say ACTOR "TEXT"` | Show the speaker and wrapped text. Each page waits for Z in the foreground and advances automatically in the background. |
| `notice "TEXT"` | Acknowledge a player action immediately in one line of up to 30 characters. Continue without waiting for input. |
| `choose` | Display the indented options and wait for one selection. |
| `do NAME ITEM` | Expand an [item definition](#reusable-item-actions) in this handler. |
| `give ITEM` | Transfer the item to the player from its current location. A second grant never duplicates it. |
| `remove ITEM` | Move a carried item offstage. If absent, do nothing. |
| `go ROOM [at X Y]` | Run leave cleanup and enter the destination. Optional coordinates override the player's position for this visit, before entry handlers run. |
| `stop` | Return from the entire handler, even inside a branch. |

Use `notice` in a player action or fallback. The newest notice replaces
the previous one. It lasts 60 ticks including the tick it appears on.
Walking and opening the menu leave it visible. Taking another action or
entering another room clears it. It appears below any background caption
and never competes for the speaker or the Z button.

A test is exactly one of `FLAG`, `NAME is FRAME` or `has ITEM`. Nest
branches for multiple conditions. A playing animation does not affect
frame tests. A choice contains two or more distinct `option "TEXT"`
blocks. Run only the chosen block, then continue after the choice.

```text
  on talk porter
    choose
      option "any news of my luggage?"
        if has suitcase
          say porter "you're holding it."
        else
          say porter "i'll need your claim ticket."
      option "when is the next train?"
        say porter "which way are you facing?"
```

Falling off the end returns control to the caller. Keep `on leave`
immediate, allowing only flag updates, tests and `stop`. Allow `go`
only in player actions and fallbacks. This keeps room transitions
from recursively triggering other transitions.

Use `go riverbank at 50 100` when descending the stairs. The player
appears at their foot. Coming back across the bridge instead uses
`go riverbank at 94 100`. Leaving the boat uses `go riverbank` and
the room's original player position. Coordinates must be in 0–120
and the arrival must fit the destination's walk interval or rectangle.

## When a boat or train arrives

Use 30 story ticks per second. Durations and timer intervals are positive
integers. Both timers count from the end of foreground entry. Use
`every N ticks emit EVENT` for a recurring event and `after N ticks emit EVENT`
for one occurrence per visit. Each event needs exactly one timer and one
handler in its room. Leaving the room cancels outstanding timers.

The knight challenges the dragon once per boat trip. This timer runs
alongside the moving window and any conversation with the child.

```text
  after 30 ticks emit challenge

  on event challenge background
    unless guest
      say knight "none shall pass!"
```

Choose one mode per event. For example, the station uses this script.

```text
  every 300 ticks emit arrival

  on event arrival background
    say announcer "the 9 o'clock is on time."
    say announcer "we don't know which day."
```

**Background.** Each timer can run one independent handler. A move,
animation wait or caption pauses only that handler. Keep walking, use an
item or select an answer while the event runs. Background handlers can
test and set flags, stage other characters and show captions. They cannot
use `choose`, `go`, `give` or `remove`, or move, show, hide or animate the
player. Give each moving actor one script at a time.

A background `say` displays the speaker and text at the top of the screen
for 60 ticks plus 15 per row on each page. Other speakers wait for that
caption to finish. Z always belongs to the foreground. The porter can
hand over the suitcase while the second announcement line is still visible.

For a one-time entrance, choose either `on enter` or `on enter background`
in a room. The latter starts on the first interactive tick before other background
timers run. It follows the same limits as background events.
The Ride keeps the passengers in view as the house slides past. Its
art template draws the street relative to the moving window.

```text
  on enter background
    move window to 44 29 over 105 ticks
    show dock idle
    show guide idle
    say guide "ride stopped. exit at dock."
```

**Cutscene.** Use `on event EVENT cutscene` for a performance that needs
control. Existing `on event EVENT` scripts keep this behavior. A cutscene
waits for the current line, movement or animation wait to finish. It can
suspend a choice immediately. When it ends, resume the handler or restore
the highlighted choice without reusing the dismissal press. Cutscenes
run one at a time.

**Tick order.** Advance animations and timers. Run the foreground,
servicing due cutscenes in declaration order at safe points. Then advance
background handlers in timer declaration order. A wave on the tick the
boat reaches the window counts for that pass. Each timer keeps its cadence
and ignores repeats while pending or running. Leaving a room cancels its
timers, pending events, background handlers and caption.

## Writing a life

Keep [Monkey Lives](../../docs/engines/SPIELER.md#monkey-lives) in a separate
`.lives.spiel` file. The test runner reads these files. The story
compiler rejects test instructions so they cannot ship with a game.

```text
life upstairs
  wait 106 ticks
  tap right
  expect target dock
  tap z
  expect room riverbank
  hold right 30 ticks
  expect target stairs
  tap z
  expect room kitchen
  wait 177 ticks
  expect visible kid false
  wait 2 ticks
  expect visible kid true
```

Each `life NAME` starts a fresh game. Give it a unique name other than
`monkey`, at least one expectation and at most 4096 ticks.

- `tap BUTTON ...` presses all listed buttons together for one tick
  and releases them for one tick. Use `left`, `right`, `up`, `down`, `z` or `x`.
- `hold BUTTON ... N ticks` holds the buttons together for N ticks and
  releases them for one tick. The release counts toward the life limit.
- `press BUTTON ...` sets the buttons for one tick with no release tick.
  Add `N ticks` to set them for exactly N ticks. Each line specifies all
  buttons for its ticks. For example, `press x right` followed by
  `tap x z` selects the first item and confirms it without releasing X
  in between.
- `wait N ticks` advances the game with all buttons released.
- `expect FIELD VALUE` checks the last completed tick without advancing
  time. Try `room`, `target`, `verb`, `item`, `speaker`, `page`, `choice`
  or `saved_choice`. Use `ambient_speaker`, `ambient_page` and `ambient_age`
  for the caption. Choice and page numbers start at 1. Use
  `expect picker true` to check that options are open in any room.
  `expect notice_left 60` checks the first tick of an action notice.
  After a `tap`, its release tick has already reduced that count to 59.
- `expect FIELD NAME VALUE` checks a named property. Use `frame` with
  a pose name, or `visible`, `has`, `taken` and `flag` with `true` or
  `false`. Flags used by the story start out false. An unknown name
  or absent field fails the check.
- `expect at NAME X Y` compares an entity's exact position with a pair
  of integer pixel coordinates from 0 through 120. Hidden entities
  retain their position. Check `visible` separately when it matters.
- `expect absent FIELD` checks for an empty `target`, `verb`, `item`,
  `speaker`, `choice`, `saved_choice`, `notice_left` or `ambient_speaker`. The compiler
  rejects other field names so a spelling mistake cannot pass the test.

In [the bridge life](../../src/spiel/examples/ride/ride.lives.spiel)
the child is already visible one pixel before Wave comes into reach.

```spiel
  expect visible kid true
  expect at kid 37 89
  expect at player 54 69
  expect absent target
  tap down
  expect at player 54 70
  expect target kid
  expect verb wave
```

## Checks for the first implementation

Report errors with source file, line, offending name and reason. Check
references across files, including placement in the handler's room,
entity kinds, frame names and timer pairs. Reject duplicate definitions,
unknown actions, invalid nesting and out-of-range values before writing.

| Try this | Expected result |
| --- | --- |
| Build only the Feynjong example against the current cart | The same 26 deals, byte-for-byte identical cart, zero interpreter code. |
| Change `open` to `opne` in `show window open` | A diagnostic at that line names the unknown frame and its owner. Cart unchanged. |
| Wave with the window shut | A reflection joke. The next boat passes without a reply. |
| Open, wave twice before a boat, then let two boats pass | One reply on the first pass. The second passes quietly. |
| Wave, leave before the boat arrives, return | The river view shows the open window. The kitchen starts a fresh timer with no greeting pending. |
| Change the porter's highlighted choice as the PA starts | The cursor moves immediately and Z selects the reply. |
| Give the porter a ticket during the announcement | Receive one suitcase and finish the conversation while the PA continues. |
| Mark the announcement `cutscene` instead | Restore the choice after both lines. The dismissal press does not pick an answer. |

Keep the compiled instruction encoding, art allocation and Lua integration
open until we measure a cart. The first draft leaves out arbitrary Lua,
loops and user-defined functions. Repeating scenes use room timers.

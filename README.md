# SPIEL

**Scripted PICO-8 Interactive Event Language**

How much creative freedom can fit inside a fantasy console cartridge?

Use one line of SPIEL to pack a table, or write a small adventure with
rooms, characters, dialogue and recurring events. The compiler runs on your
development machine. Players get a standalone PICO-8 cartridge.

## Get started

Use Python 3.10 or newer. In a fresh virtual environment, install the
[release wheel](https://github.com/inertia186/spiel/releases/tag/v0.1.0)
or install from source with Git.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "git+https://github.com/inertia186/spiel.git@v0.1.0"
spiel --version
spiel check lamp
spiel build lamp
```

Load `build/lamp.p8` in PICO-8. To launch it directly, use `spiel run lamp`.
Set `PICO8_BIN` to your PICO-8 executable if it lives outside
`/Applications/PICO-8.app/Contents/MacOS/pico8`. Building and checking
require only Python and the package. Playing and native replay require
your own copy of PICO-8.

**[Make your first adventure](docs/getting-started.md)** by lighting a lamp,
finding a hidden key and editing the ending.

## Explore the examples

| Game | Try it | What to watch for |
| --- | --- | --- |
| [The Last Boat](src/spiel/examples/lamp) | `spiel run lamp` | An item appears when the lamp lights up. |
| [The Ride](src/spiel/examples/ride) | `spiel run ride` | A child waves back from a passing boat. |
| [The Station](src/spiel/examples/station) | `spiel run station` | Talk to the porter while the station announcements play. |

In the [development checkout](CONTRIBUTING.md#local-checks), try
**[Moonpost](src/spiel/examples/moonpost)** with `spiel run moonpost`.
Deliver two letters to neighbors who work opposite shifts. Walk with
Left/Right and use Z to pick up a letter or talk. To hand over a letter,
stand near the recipient, hold X, select the letter with Left/Right and
press Z. Either delivery order works. Try `spiel example moonpost post`
to edit a copy. The Station and Moonpost share the
[inventory vocabulary](docs/language/SPIEL.md#reusable-item-actions).

In this checkout, The Ride
starts aboard a moving boat. Use **Left/Right** to look at the window
or talk to the kid, then **Z** to act. When the boat stops, select
**Dock** and press **Z** to step ashore. Now the arrows
[walk](docs/language/SPIEL.md#walking-and-reach). Walk right past the
moored boat and press **Z** at the stairs to climb. Upstairs,
walk right to the window and pie, or left to the stairs.

**Z** performs the action beside it. When you see **Hold X Menu**,
**hold X** to move the cursor into the menu. Use **Up/Down** for actions
and **Left/Right** for items. Press **Z** while holding **X** to confirm,
or let go of **X** to cancel. Try this at the window to wave. Examine
the pie for a clue, then try a tool. Go back downstairs and board
again to see what changed from the water.

Walk past the stairs to the bridge. Here the four arrows let you walk
up to the performers or down to the rail. Follow the dock sign left
and press **Z** at **Return** to get back to the riverbank.
Someone up here has been waiting thirty years to see the end of the ride.
Watch for **Wave sent** in the kitchen. **2 rows saved** means the child
answered. When the dragon can leave, the bridge sign says **Board now**
and a yellow arrow marks the boat on the riverbank.
See if you can get him aboard.
The [walkthrough](docs/engines/SPIELER.md#two-rows) includes spoilers.
The released 0.1.0 package starts on the bank and uses target selection
in both rooms.

In the development checkout, follow a single
[Monkey Life](docs/testing/inspect.md) from the first boat to the ride
photo. Choose a new recording directory each time.

```sh
spiel test --demo ride --life two_rows --trace --output .tmp/ride
spiel inspect .tmp/ride/ride-two_rows-1.json --trace --watch flag.guest has.photo
```

The [source trace](docs/testing/inspect.md#why-did-the-dragon-stay-behind)
shows each decision the script made on those ticks.
Try `--life hollow_arch` for a second solution or `--life rail_wave` to
wave from the bridge instead of the kitchen window. Run
`spiel budget ride --native` to compare both build formats. Use
`spiel build ride --compact` to [spend fewer Lua tokens](docs/compiler/PRECOMPILER.md#compact-stories)
on a larger adventure. Run `spiel budget ride --replay --native` to
include tracing and screenshots. The default build keeps the story readable in the
generated Lua.

Run `spiel test --demo station` to record a scripted playthrough and a
seeded random one. Monkey Lives replays each life in a fresh PICO-8
process and checks every tick. Use `spiel test --help` for custom carts
and replay options. Only run trusted cartridges and templates. Templates
contain executable Lua.

## What ships in 0.1.0

- [SPIEL syntax](docs/language/SPIEL.md) and the [Python table packer](docs/compiler/PRECOMPILER.md)
- [Spieler](docs/engines/SPIELER.md), the adventure runtime and scene compiler
- [Monkey Lives](docs/engines/SPIELER.md#monkey-lives) for Spieler
- [Three editable examples](src/spiel/examples) with art and tests

[Cartport](https://github.com/inertia186/cartport) hosts all three
demos and uses SPIEL to pack Feynjong and Oscillarium. Those games supply
their own packers and play without Spieler.

## Where we're going

Read the [vision](VISION.md), [roadmap](ROADMAP.md), [founding interview](docs/design/README.md)
and [extraction decision](docs/decisions/0001-independent-package.md).
The interview records design goals, including Backstage. Its hypothetical
examples extend beyond today's grammar.

[Contributing and testing](CONTRIBUTING.md) · [MIT license](LICENSE)

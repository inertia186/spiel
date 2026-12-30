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

The [development checkout](CONTRIBUTING.md#local-checks) adds experimental
[walking and reach](docs/language/SPIEL.md#walking-and-reach)
to both rooms in The Ride. Walk right and press **Z** to climb. Upstairs,
walk right to the window and pie, or left to the stairs. Use **Up/Down**
to change actions and **Z** to act. Examine the pie for a clue, then
try **X** to select a tool from your inventory. The released 0.1.0 package still uses
target selection in both rooms.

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

[Cartport](https://github.com/inertia186/cartport) hosts the two original
demos and uses SPIEL to pack Feynjong and Oscillarium. Those games supply
their own packers and play without Spieler.

## Where we're going

Read the [vision](VISION.md), [roadmap](ROADMAP.md), [founding interview](docs/design/README.md)
and [extraction decision](docs/decisions/0001-independent-package.md).
The interview records design goals, including Backstage. Its hypothetical
examples extend beyond today's grammar.

[Contributing and testing](CONTRIBUTING.md) · [MIT license](LICENSE)

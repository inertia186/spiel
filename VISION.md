# SPIEL

SPIEL is an open-source language and framework for creating games and interactive worlds.
It gives authors an expressive vocabulary for describing what they imagine,
while its development tools find efficient ways to bring those worlds to life
on constrained machines.

Beginning with PICO-8, SPIEL explores how much creative freedom can fit
inside a fantasy console cartridge.

## Principles

Make creation approachable. Respect the author's choices. Let each game
take only the capabilities it needs. Keep source readable, move work to
the build where it helps, and make behavior observable and reproducible.
Learn from playable games. Testing is a creative tool. Core authoring
should work offline after installation. Respect each target's character.

The [founding interview](docs/design/README.md) records all 384 decisions.
[Backstage](docs/design/14-debugging-and-the-development-environment.md)
is the intended development environment. Our first adventure follows a
visitor who steps off a ride and helps the dragon see how it ends.

## Scope

SPIEL (Scripted PICO-8 Interactive Event Language) is a language and
framework for building PICO-8 games. A game can use one line of SPIEL
to pack a table or a whole set of scripts to run an adventure.

Each cartridge should pay only for what it uses. Keep the parser and
build tools on the development machine. Include the adventure engine
when the game needs to interpret scenes during play.

## Where to start

- [SPIEL language](docs/language/SPIEL.md) describes what authors can write in a
  `.spiel` file, from a pack request to a conversation.
- [Precompiler](docs/compiler/PRECOMPILER.md) explains how the build prepares
  cartridge data and which parts of a cart each tool can change.
- [Spieler](docs/engines/SPIELER.md) describes the optional runtime, including
  how it remembers a room, interrupts dialogue and resumes a script.
- [Monkey Lives](docs/engines/SPIELER.md#monkey-lives) tests Spieler stories with
  seeded button presses and playthroughs written in SPIEL. Each life
  gets a recording that can be replayed in native PICO-8.
  [Inspect a recording](docs/testing/inspect.md) to follow a puzzle across
  rooms, check a control selection or capture a frame from a replay.

## Examples

**Feynjong** uses [one line](docs/compiler/feynjong.spiel) to pack 26 deals.
The [game's own Lua](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/feynjong/feynjong.p8) handles tile
selection, matching and undo. The cartridge contains no Spieler code.

**Oscillarium** uses [two pack requests](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/oscillarium/oscillarium.spiel)
for its wave cards and exhibits. Authors pair waves by name. The build
turns those names into the card numbers the game already uses.

**The Ride** shows you a window from a moving boat. Step onto the
[riverbank](src/spiel/examples/ride/riverbank.spiel), climb to the
[kitchen](src/spiel/examples/ride/kitchen.spiel) and open it. Board
again to see the open window from the water. On the
[bridge](src/spiel/examples/ride/bridge.spiel), the dragon needs a
stand-in and two rows to himself. A knight who knows the routine or an
echo in the arch can take care of the roar. Both routes lead to the
dragon's first ride photo.

**The Station** uses the same engine for a [different story](src/spiel/examples/station/station.spiel).
The player can finish a conversation with the porter and collect a
suitcase while an announcement plays overhead.

[Try both demos](docs/engines/SPIELER.md#try-the-first-two-sketches) in Cartport's
**SPIEL** section or run them in native PICO-8.

## Procedural generation

**SPIEL should let authors describe generators as well as their output.**
An author could specify that every room must have a route back to the
farm, then choose a shared generator or supply one for that game.
Generator directives are a proposal for a future version of SPIEL.

Choose when to generate content based on what should vary between plays.

- **At build time**, the precompiler could generate hundreds of candidate
  Feynjong deals, check which ones have a solution and pack the author's
  favorites. Only the chosen deals would take up cartridge space.
- **During play**, Aggreculture could use the player's seed to generate
  a connected world. The precompiler could translate SPIEL rules into
  settings for the game's Lua generator or emit specialized Lua directly.
- **In a hybrid approach**, Oubliette could build a library of rooms
  ahead of time and verify that each room's doorways connect. During
  play, the game could use a seed to assemble a floor, place encounters
  and check that the player can reach the exit.

Games could share generators for terrain, puzzles or encounters and
still supply their own rules. Ship only the generators that run during
play. Procedural generation alone should never require Spieler.

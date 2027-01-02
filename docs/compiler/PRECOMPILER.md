# SPIEL precompiler

The [SPIEL framework](../../VISION.md) lets a game prepare content at build
time and ship a standalone PICO-8 cartridge. The precompiler handles
work the author can settle in advance. The game handles player decisions.

## What goes in a `.spiel` file

A `.spiel` file is editable source written in [SPIEL](../../docs/language/SPIEL.md).
The [Feynjong build](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/feynjong/feynjong.spiel) takes
one line to request the game's deal packer.

```text
pack "deals.json" as deals
```

The boards stay in JSON. The packer produces the existing `deals` table
and the build ends there.

## Implemented so far

The [SPIEL precompiler](../../src/spiel/pack.py) handles top-level `pack` statements,
blank lines and comments. [Feynjong's build script](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/feynjong_deals.py)
supplies the cart root, an explicit list of source files and a dictionary
of output names to packers. Each packer takes an asset path and yields
Lua table entries without separating commas. The precompiler finds the matching
table inside `__lua__` and supplies the commas and line breaks.

For an output called `deals`, keep these three marker lines in the cart.

```lua
deals={
}
-- end deals
```

Only the lines between the braces belong to the precompiler. It checks
all statements before replacing the cart, skips identical writes and
offers a read-only `--check`. It checks Lua source length. Native PICO-8
still determines token and compressed size limits.

In Cartport, run `python3 -B scripts/check-spiel.py` for disposable build tests and
`python3 -B scripts/feynjong_deals.py --check` to verify the local cart.

## Python interface

Use `spiel.pack_tables(source, root, programs, packers, require_all=False)`
with cartridge text, a root Path, a list of program Paths, and a dictionary
mapping each output name to a function. It returns updated text. Set
`require_all=True` to require every registered output. Use
`spiel.pack_main(cart_path, compile_cart)` in your game's Python entry point
for atomic file replacement and `--check`. The callback receives a string
and returns the proposed cartridge as a string.

For scenes, use `spiel.compile_story(paths)` to inspect compiled data,
`spiel.assemble(template_text, paths)` to produce cartridge text, or
`spiel.cartridge("ride")` to build a packaged example.

## Tables that refer to each other

[Oscillarium](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/oscillarium/oscillarium.spiel) packs eight
wave cards and eight exhibits. The [game's packer](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/oscillarium_exhibits.py)
registers `waves` before `puzzles` and requires both outputs. SPIEL runs
the packers in registration order, so either directive can appear first
in the source. The wave packer assigns a number to each name. The
puzzle packer uses those numbers to translate pairs such as
`["low", "wide"]` into `{1,4}`.

An unknown wave prevents both writes. See [Authoring exhibits](https://github.com/inertia186/cartport/blob/4bbdeaa/game-specs/oscillarium/README.md#authoring-exhibits)
for the inputs and build commands.

## Compiling scenes

The [Spieler sketches](../../docs/engines/SPIELER.md#try-the-first-two-sketches) use a separate
[scene compiler](../../src/spiel/scene.py). The kitchen script describes
where a window goes and what happens when someone waves. The compiler resolves placement
at build time and emits instructions for the wave. The cart only needs
the compiled output and the code to use it. The source files and parser
stay on the development machine.

## Compact stories

When you need more Lua tokens, try `--compact` in the development checkout.

```sh
spiel budget ride --native
spiel budget ride --replay --native
spiel build ride -o build/ride.p8
spiel build ride --compact -o build/river.p8
spiel run ride --compact
spiel test --demo ride --compact --life two_rows
```

Run `spiel budget ride` to compare Lua source lengths using Python
alone. The same command accepts your ordered story files and `--template`.
Add `--native` for measured tokens, remaining tokens and compressed code
bytes. It uses temporary copies and your own PICO-8 executable. A
token-limit diagnostic on a padded cart supplies the token count after
subtracting the known padding. A separate HTML export supplies the PXA
compressed code size. An unlabeled template gets a temporary label.
The command leaves both the game and the build directory alone.

To check whether a story leaves room for tests, add `--replay`. The
measurement includes the Monkey Lives driver, instruction tracing and
frame capture in the same temporary cartridge. It uses seed 1 and one
idle tick. Longer tapes occupy the same number of tokens, adding two
source characters per extra tick. Compressed size varies with the tape.
If a build exceeds 8,192 tokens, the native report shows the shortfall
and skips that export. Check the compact row before adding more code.

You can use the same `--compact` option for `check`, `build` or `run` with your
own source files. In Python, pass `compact=True` to `assemble` or
`cartridge`. The default output exposes the compiled Lua tables directly.
A compact cart reconstructs those tables once at startup. Both builds
have the same room scripts, sprites and interpreter.

A lower token count can cost more startup work, temporary memory or
compressed bytes. Test the version you plan to ship. The compact story
must fit in a single string of at most 32,767 characters. The two builds
have separate fingerprints, so keep recordings with their own carts.
See [the design decision and measured trade-offs](../decisions/0005-compact-stories.md).

## Let each game choose how much to use

Make two decisions independently. What should the tools generate at
build time? What shared code, if any, should run inside the cartridge?

- **Light use.** Oubliette could use just the landmark generator. It
  would get finished pixels in its sprite sheet and keep its existing
  drawing code, sound tools and game loop.
- **Extensive use at build time.** Feynjong could compile every deal,
  hint and rule selection and still run entirely on its own Lua code.
- **Extensive use during play.** The ride adventure could compile
  whole rooms and use Spieler to run conversations, move
  actors and respond to the player.

A game can mix these approaches scene by scene. For instance, Feynjong
could add a scripted lesson before the first deal, then hand control
back to its existing board. The other deals would need no changes.

Choose each capability separately. A tool that only produces pixels
should add zero Lua tokens. If a game needs a playback routine for one
scene, measure its cost against the whole cart. Even code that runs
only once takes up space.

## Start with a deal we already ship

In [Feynjong’s first deal](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/feynjong/deals.json), the author
lays out two rows of tiles.

```text
A+ B+ B- A+
A- A- B+ B-
```

The [deal packer](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/feynjong_deals.py) checks the layout,
encodes the tile faces and directions, and adds the starting position
and rules. The result takes one line in the cartridge.

```text
opposite flow,-,1,4,0,0,0,0,8,16,-16,8,0,-8,-8,16,-16
```

[Feynjong](https://github.com/inertia186/cartport/blob/4bbdeaa/pico8/feynjong/feynjong.p8) reads that line when a
deal starts. It still draws the tiles, decides which pairs cancel and
handles undo. Keep this format and the existing rules. A game that
only wants to compile boards pays no cartridge space for dialogue,
actors or an interpreter.

## Build two scenes from one window

In the [ride adventure](https://github.com/inertia186/cartport/blob/4bbdeaa/game-specs/untitled-adventure/VISION.md), draw the
kitchen window once, with open and closed frames. Place it high on the
riverbank and again in the kitchen. Give the kitchen view a place to
stand and an area the player can select. Both views refer to the same
window frame.

The precompiler can assign sprite slots, lay out the fixed scenery,
resolve each reference to the window and turn named actions into compact
instructions for [Spieler](../../docs/engines/SPIELER.md).
Keep the window separate from the fixed background. Which frame to
show depends on what the player did.

This gives us a practical test for reusable assets. Change the drawing
once and rebuild. Both views should change, their placements should stay
put and the story should still work.

## What games share

Start with the part several tools already do. Take the editable cart
and its inputs, compute the proposed changes in memory, check them and
apply them together.

- Each game supplies the rules for turning its source into content.
  Feynjong knows what `A+` means. An adventure knows which actions a
  character can perform.
- Each output names the part of the cart it owns, such as a marked
  Lua block, a rectangle of sprite pixels or a set of sound slots.
  Reject overlapping writes, missing destinations and content that
  won't fit. Identify the source asset or scene in the error.
- A check compares the proposed cart with the current one without
  writing. A build changes only the owned regions after all checks
  pass. Building twice from the same inputs should give identical bytes.

[Oubliette’s landmarks](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/oubliette-landmarks.py) and
[sound effects](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/oubliette-audio.py) give us examples of
partial ownership. Its sound generator reads artwork and writes selected
sound slots. The hand-authored sounds in slots 1 and 16 must survive.

## Adoption checks

For Feynjong, require byte-for-byte agreement across all 26 deals, an
unchanged cart on a bad deal, and a clean second build. Keep the existing
stale-data check and run the [native regression](https://github.com/inertia186/cartport/blob/4bbdeaa/scripts/check-feynjong.py).

Then try the two window views. That exercise should tell us which asset
and scene operations are worth sharing beyond the basic cart writer.
Keep adoption per game through the existing [Makefile](https://github.com/inertia186/cartport/blob/4bbdeaa/Makefile).
Feynjong and Oscillarium repack on run and export. Oubliette checks its assets
on export. Other carts can keep their current workflow.

# 0005 · Compact stories

**Experimental for 0.2** · [Compilation strategies](../design/08-the-precompiler-and-the-cartridge.md)

Before the bridge gained four-direction movement, the two dragon
routes used 6,876 tokens with literal story tables. A temporary build
with Monkey Lives and frame capture used 7,549. That left 643 tokens
to extend a testable adventure.

The optional compact build serializes the existing tables in order
and [reads them once](../../src/spiel/runtime/pico8/spieler-data.lua)
before the game starts. Arrays and maps carry their element counts.
Strings carry a type marker so text such as `001` stays text. The compiler
picks a separator absent from every field. Dialogue is printable ASCII,
so it can always fall back to a newline. The payload is quoted as data.
The runtime executes the same instructions as before.

Keep literal tables as the default. They remain easy to inspect and
avoid startup decoding. The pack-only interface is independent of
either scene format. No parser or test driver ships with the game.

## Native measurements

Run `spiel budget ride --native` to compare both formats. Repeat for
`station` and `lamp`. The token probe follows Cartport's Oubliette
measurement technique. No padded code goes into a playable cart.

The table includes the hollow-arch route, four-direction bridge and
hold-X menu with action notices and boarding signs. Table counts exclude
test code. The literal writer emits known fields such as `frames=` using
bare keys. This saves 80 tokens on The Ride. Other keys stay quoted so
names like `end` and item/target pairs are always data. The compressed sizes
come from the cartridge headers in native PICO-8 HTML exports.

| Demo | Literal tokens | Compact tokens | Literal compressed bytes | Compact compressed bytes |
| --- | ---: | ---: | ---: | ---: |
| The Ride | 7,344 | 5,587 | 10,684 | 10,871 |
| The Station | 3,347 | 3,192 | 5,126 | 5,305 |
| The Last Boat | 3,151 | 3,052 | 4,813 | 4,994 |
| Moonpost | 3,637 | 3,325 | 5,522 | 5,691 |

The Ride with capture alone uses 8,034 tokens in regular form and
6,277 in compact form. That leaves 158 and 1,915 tokens respectively.
Tracing instructions at the same time costs another 78 tokens.
Use `spiel budget ride --replay --native` to reproduce the combined
measurement of 8,112 or 6,355 tokens. The [native tests](../../tests/test_spieler.py)
compare observed state at every tick across the two builds. Startup
time and peak memory have not been measured.

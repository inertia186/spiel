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

The table includes the hollow-arch route and four-direction bridge.
Token counts exclude test code. The compressed sizes come from native
PICO-8 PNG exports and were checked against their HTML counterparts.

| Demo | Literal tokens | Compact tokens | Literal compressed bytes | Compact compressed bytes |
| --- | ---: | ---: | ---: | ---: |
| The Ride | 7,231 | 5,397 | 10,254 | 10,439 |
| The Station | 3,300 | 3,122 | 4,906 | 5,090 |
| The Last Boat | 3,104 | 2,982 | 4,597 | 4,780 |

The Ride with capture enabled uses 7,922 tokens in regular form and
6,088 in compact form. That leaves 270 and 2,104 tokens respectively. The [native tests](../../tests/test_spieler.py)
compare observed state at every tick across the two builds. Startup
time and peak memory have not been measured.

# Round 11 — Libraries, modules and extensions

[Design record](README.md) · Q134–Q150 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Organizing a project

### Q134 — Starting small


Should it be possible to create a complete SPIEL project using a single file, without a project manifest, directory structure or configuration file?

Imagine a newcomer creating `hello.spiel`.

```spiel
game "Hello, World"

room meadow
  background green

  when player enters
    say "Well, here we are."
```

Then running:

```sh
spiel run hello.spiel
```

➡️ **Yes.** I'd provide sensible defaults for a minimal PICO-8 project. Authors should encounter additional project organization only when their game needs it.

---

### Q135 — Growing into a larger project


Should SPIEL support organizing a larger game into independently maintained source files?

For example:

```text
the-unexpected-exit/
├── game.spiel
├── rooms/
│   ├── riverbank.spiel
│   ├── kitchen.spiel
│   └── theatre.spiel
├── characters/
│   ├── dragon.spiel
│   ├── knight.spiel
│   └── baker.spiel
├── objects/
├── conversations/
├── artwork/
├── sounds/
├── generators/
└── tests/
```

➡️ **Yes.** I'd make organization flexible. The compiler should understand references across files and allow authors to organize their projects according to how they think about their games.

---

### Q136 — Extending existing definitions


Should an entity's definition be allowed to span multiple files?

For example, `dragon.spiel` might establish the character.

```spiel
actor dragon
  name "Ferdinand"
  occupation performer
```

Meanwhile, `kitchen.spiel` could describe his involvement in that particular room.

```spiel
extend dragon
  when entering kitchen
    duck beneath doorway
```

➡️ **Yes.** I'd require an explicit extension declaration to distinguish intentional additions from accidental duplicate definitions. The development tools should be able to show the complete assembled definition of any entity.

---

## Sharing vocabulary

### Q137 — Importable libraries


Should an author be able to import functionality written by other SPIEL authors?

```spiel
import adventure
import navigation
import weather
import agriculture
import railway
```

➡️ **Yes.** I'd make libraries one of the primary ways the SPIEL ecosystem grows. A library could supply vocabulary, rules, entity characteristics, generators, assets, tests and runtime capabilities.

---

### Q138 — Libraries written entirely in SPIEL


Should authors be able to produce reusable libraries without understanding the underlying compiler or writing any Lua?

For example:

```spiel
library agriculture

define plantable
  property moisture
  property growth

define water (plantable crop)
  increase moisture of crop by 10

define whether (plantable crop) is mature
  answer growth of crop >= 100
```

Another game could then write:

```spiel
import agriculture

object tomato
  is plantable

when player waters tomato
  water tomato
```

➡️ **Yes.** I'd like the standard library itself to be written in SPIEL wherever practical. This would also force us to continually evaluate whether the language is expressive enough.

---

### Q139 — Namespaces and conflicting vocabulary


Suppose an author imports two libraries.

- A railway library defines `train` as a locomotive.
- A character-development library defines `train` as an action that improves a skill.

Should SPIEL allow both definitions to coexist?

➡️ **Yes.** I'd resolve vocabulary through grammatical context where possible and provide explicit qualification when necessary.

```spiel
import railway as rail
import character development as skills
```

The author should have a straightforward way to resolve genuine ambiguity. Import order should never silently change the meaning of an existing instruction.

---

### Q140 — Selective imports


Should authors be able to import individual capabilities from a library?

```spiel
from agriculture import growth
from weather import rainfall
from adventure import inventory
```

➡️ **Yes.** This would help authors understand which capabilities their project depends upon. On PICO-8, the compiler should still eliminate unused runtime functionality even when an entire library is imported.

---

### Q141 — Public and private definitions


Should library authors be able to decide which parts of their vocabulary are available to consumers?

```spiel
library agriculture

public action water
public question is mature

private action calculate evaporation
```

➡️ **Yes.** A library author should be able to improve the internal implementation of evaporation without breaking games that use the public `water` action.

---

## Extending existing behavior

### Q142 — Customizing a library


Should a game be able to override or extend standard library behavior without maintaining its own modified copy of the library?

For example, a game about supernatural farming might establish that moonlight causes crops to grow.

```spiel
extend agriculture

  when moon rises
    for each enchanted crop
      increase growth by 20
```

➡️ **Yes.** I'd provide explicit extension and replacement mechanisms. Authors should be able to distinguish between adding behavior, running something before or after existing behavior, and completely replacing it.

---

### Q143 — Configurable libraries


Should library authors be able to expose settings that consumers can adjust without changing the library's source?

```spiel
import agriculture
  growing season 90 days
  rainfall moderate
  enable pests
  disable soil depletion
```

➡️ **Yes.** I'd support declared settings, defaults, validation and documentation. Settings known at build time could remove unnecessary functionality from the finished cartridge.

---

### Q144 — Libraries with their own Monkey Lives


Should every reusable library be capable of shipping with its own automated tests?

For example, an inventory library might include tests proving that:

- An item cannot be taken twice.
- Dropping an item returns it to the world.
- A full inventory behaves correctly.
- Transferring an item preserves its identity.
- Removing a container handles its contents correctly.

➡️ **Yes.** I'd allow those tests to run against the library independently and, where applicable, against the game consuming it. A game that overrides standard behavior could explicitly replace the corresponding expectations.

---

## The SPIEL ecosystem

### Q145 — A standard library


Should SPIEL maintain an official collection of well-tested libraries distributed alongside the compiler?

I'd envision something resembling the following over time.

| Library | Responsibility |
|---|---|
| `core` | Fundamental language operations |
| `world` | Entities, properties and relationships |
| `time` | Clocks, schedules and timers |
| `random` | Seeded randomness and selection |
| `graphics` | Drawing and visual effects |
| `animation` | Movement and animation |
| `audio` | Sound and playback |
| `input` | Controls and input mapping |
| `navigation` | Movement, collision and pathfinding |
| `conversation` | Dialogue and topics |
| `inventory` | Possessions and transfers |
| `knowledge` | Memory, information and beliefs |
| `generation` | Procedural generation |
| `persistence` | Saving and restoring state |
| `testing` | Monkey Lives and assertions |

➡️ **Yes.** I'd establish a small initial standard library and grow it through demonstrated needs. This table describes possible destinations rather than an obligation to implement everything immediately.

---

### Q146 — Community libraries


Should SPIEL eventually support discovering and installing libraries maintained outside the official project?

Hypothetically:

```sh
spiel add railway
spiel add dungeon-generator
spiel add particle-physics
```

➡️ **Yes.** I'd initially support local directories, versioned archives and Git repositories. A centralized registry could follow if the community grows enough to justify maintaining one.

---

### Q147 — Dependency locking


Should SPIEL record the exact versions of all dependencies used to build a project, including indirect dependencies?

For example:

```text
spiel.lock
```

This would allow someone to rebuild a game using the same library versions years later.

➡️ **Yes.** I'd distinguish the author's requested version range from the exact versions selected for a particular build. Upgrades should be deliberate and testable.

---

### Q148 — Trust and executable extensions


Should SPIEL distinguish between importing ordinary SPIEL source and installing an extension that can execute arbitrary code on the author's development machine?

A library containing dialogue and rules is quite different from a compiler plugin that runs Python, accesses the filesystem or invokes external programs.

➡️ **Yes.** I'd require explicit trust for native development extensions and make their capabilities visible. Opening or inspecting an unfamiliar SPIEL project should never automatically grant it permission to execute arbitrary host code.

---

### Q149 — Compatibility guarantees


Should SPIEL adopt semantic versioning and provide a documented deprecation process once its public interfaces stabilize?

➡️ **Yes.** During early development, we should retain considerable freedom to improve the language. Once we declare a stable release, authors should have reasonable assurances that minor upgrades won't invalidate their existing games.

I'd also eventually provide migration tools for changes to language syntax and library interfaces.

---

### Q150 — Learning from Cartport


Should we treat the existing Cartport games as a source of potential standard-library capabilities, systematically identifying functionality that could be extracted and generalized?

For example:

| Existing game | Potential contribution |
|---|---|
| Feynjong | Tile layouts, matching rules and puzzle validation |
| Oscillarium | Waveform definitions and signal operations |
| Oubliette | Dungeon generation, visibility and encounters |
| Pixel's Progress | Platform movement, collision and automated pilots |
| Aggreculture | Terrain, agriculture and harvesting |
| Undertow | Timed objectives and resource management |
| The Ride | Persistent objects and recurring performances |
| The Station | Conversation interruption and resumption |

➡️ **Yes.** I'd use these games as practical research material. We could gradually recreate selected mechanics in SPIEL, measure the resulting cartridges and promote genuinely reusable functionality into the framework. Existing games would retain their working implementations until replacements demonstrate equivalent behavior.

---

## A possible future

Imagine somebody publishing a SPIEL library called `railway`, containing tracks, switches, signals, locomotives, timetables and passenger behavior.

One author imports it to create a railway management simulation. Another uses it to generate a model railroad. A third uses it for a single scene in a detective adventure.

And our own dragon could finally discover an alternative form of transportation.

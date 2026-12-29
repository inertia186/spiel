# Round 2 — The authoring experience

[Design record](README.md) · Q9–Q18 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

### Q9 — The source of truth


Should it eventually be possible to delete a generated cartridge entirely and reconstruct it from its SPIEL project and source assets?

➡️ **Yes.** For games that fully adopt SPIEL, I would treat the cartridge as a build artifact. Games that partially adopt SPIEL could continue maintaining an editable cartridge with designated generated regions, as Feynjong and Oscillarium do today.

---

### Q10 — Describing behavior


Should SPIEL generally read like instructions an author might give another person?

For example, imagine this hypothetical syntax.

```spiel
when the player opens the window
  if the dragon is breathing fire
    extinguish the pilot_light
    say woman "oh, for heaven's sake."
  otherwise
    play window opening
```

➡️ **Yes.** I'd pursue a controlled English vocabulary with precise grammar. Authors should be able to read a script aloud and understand what the game will do. The compiler should reject ambiguous instructions.

---

### Q11 — Inventing new mechanics


Should an author be able to invent an entirely new game mechanic within SPIEL, even when the framework has no prior knowledge of that mechanic?

Consider Feynjong. Could an author describe the rules governing particle cancellation using SPIEL itself?

```spiel
rule annihilation
  requires two selected tiles
  requires opposite charges
  requires matching particles
  remove both tiles
  release photon
```

➡️ **Yes.** I'd eventually give authors the ability to define rules, conditions, actions and reusable behaviors in the language itself. Otherwise, every novel game mechanic would require extending the underlying framework.

---

### Q12 — Teaching SPIEL new words


Should authors be able to extend the vocabulary of SPIEL with their own verbs and concepts?

For instance, an adventure author might define what it means to `distract` someone. A farming game author might define `irrigate`. A physics puzzle author might define `annihilate`.

➡️ **Yes.** I'd allow game-specific vocabulary built from existing capabilities, with definitions that can be shared across projects. This could become one of SPIEL's most distinctive features.

---

### Q13 — Mixing genres


Should a single game be able to use multiple specialized engines or portions of them?

Imagine our adventure contains a carnival midway. The player walks up to a booth, talks to the attendant, pays a coin and plays a small arcade game. Winning earns an inventory item that matters later in the adventure.

➡️ **Yes.** I'd allow games to transfer control between different experiences while preserving a shared game state. An arcade sequence, board game or puzzle should be able to exist naturally inside an adventure.

---

### Q14 — First-class assets


Should SPIEL be capable of defining the assets themselves, in addition to importing externally created assets?

For example, an author might draw a sprite directly in a SPIEL source file.

```spiel
sprite lantern
  ........
  ...55...
  ..5555..
  ..5aa5..
  ..5aa5..
  ..5555..
  ........
  ........
```

The same principle could apply to animation, scenery, fonts, sound effects, palettes and maps.

➡️ **Yes.** I'd support both inline definitions and external source assets. A small game could conceivably be distributed as a single human-readable `.spiel` file.

---

### Q15 — The programming escape hatch


Should an experienced developer be able to introduce handwritten Lua functionality that SPIEL scripts can invoke?

For example, a developer might implement a particularly expensive fluid simulation in Lua and expose a simple instruction to the author.

```spiel
flood basement over 10 seconds
```

➡️ **Yes.** I'd provide an explicit extension mechanism. Authors could use the new instruction without knowing how the simulation works. The extension would declare which platforms it supports.

---

### Q16 — Cartridge boundaries


Should SPIEL support games that exceed the capacity of a single PICO-8 cartridge?

Our adventure could eventually have enough rooms, dialogue, artwork and animation to require several cartridges.

➡️ **Yes.** I'd make single-cartridge games the preferred outcome, while allowing larger projects to be organized into chapters or regions with persistent state across cartridge transitions. The author should receive clear information about what fits and where.

---

### Q17 — The identity of a SPIEL project


Should a complete SPIEL game be something another person can download, inspect, modify and rebuild without needing the Cartport repository?

➡️ **Yes.** I'd eventually like SPIEL to be independently usable. Cartport could remain its home, development laboratory and showcase. Someone elsewhere could download the tools and build an original game of their own.

---

### Q18 — The author as a playtester


Should Monkey Lives allow authors to describe what a player intends to accomplish, in addition to recording the exact buttons they press?

Compare our existing approach:

```spiel
tap right
tap z
tap z
tap down
tap z
```

With a hypothetical alternative:

```spiel
life friendly_passenger
  climb stairs
  open window
  wave at boat
  expect kid waves_back
```

➡️ **Yes.** I'd support both. The first tests the physical interface. The second expresses the experience the author expects to be possible. Ideally, Monkey Lives would figure out how to accomplish those intentions through the game's actual controls, exposing situations where the author has described something the player cannot do.

---

I'm particularly interested in **Q11, Q12 and Q18**. Together, they could lead to something quite powerful. The same vocabulary that an author uses to define a game could also become the vocabulary an automated player uses to explore it.

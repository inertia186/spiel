# Round 8 — The precompiler and the cartridge

[Design record](README.md) · Q87–Q103 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## The division of labor

### Q87 — Do as much work as possible before shipping


Should SPIEL operate under the general principle that anything which can be determined at build time should be determined at build time, provided doing so improves the resulting cartridge?

For example:

- Resolve references between characters and objects.
- Calculate navigation routes through fixed scenery.
- Validate puzzle solutions.
- Convert artwork into sprite data.
- Precalculate animation sequences.
- Evaluate conditions that can never change.
- Determine which rooms can be reached.

➡️ **Yes.** I'd make this a guiding principle of the precompiler. The player's machine should spend its resources on playing the game.

---

### Q88 — Multiple compilation strategies


Should SPIEL be capable of producing different kinds of executable output depending on the needs of the game?

| Strategy | Example |
|---|---|
| Static data | Feynjong deals |
| Generated Lua | Collision detection or scoring rules |
| Interpreted instructions | Dialogue and adventure sequences |
| Precalculated tables | Waveforms or movement patterns |
| Native cartridge assets | Sprites, maps and sound effects |

➡️ **Yes.** The author should generally be able to describe the intended behavior once. The precompiler could choose an appropriate representation for the target platform, with an option for experienced authors to override that decision.

---

### Q89 — Spieler as a customizable runtime


Should Spieler itself be assembled specifically for each game?

Imagine three games that use different capabilities.

| Capability | The Ride | A detective game | A visual novel |
|---|---|---|---|
| Dialogue | ✓ | ✓ | ✓ |
| Walking | ✓ | ✓ | |
| Inventory | ✓ | ✓ | |
| Scheduled performances | ✓ | | |
| Character knowledge | ✓ | ✓ | ✓ |
| Pathfinding | ✓ | ✓ | |
| Portrait transitions | | ✓ | ✓ |

➡️ **Yes.** I'd maintain one shared Spieler codebase while allowing the precompiler to assemble a runtime containing only the required capabilities. Even a game that uses Spieler extensively shouldn't have to carry every feature Spieler supports.

---

### Q90 — Removing unused content


Should the precompiler automatically eliminate unused code, assets, dialogue, definitions and other resources when it can establish that they are unnecessary?

Suppose the author imports a library containing 60 animations but uses only three.

➡️ **Yes.** I'd support automatic removal of unused content, accompanied by a report explaining what was removed. Authors should be able to explicitly retain resources that are accessed through mechanisms the compiler cannot analyze.

---

## Managing PICO-8's limitations

### Q91 — Automatic resource allocation


Should authors ordinarily work with meaningful names instead of manually assigning sprite numbers, sound slots, map locations and memory addresses?

For example:

```spiel
actor dragon
  appearance dragon_idle
  animation breathing_fire
  sound tremendous_roar
```

The precompiler would decide where those resources belong in the cartridge.

➡️ **Yes.** I'd make automatic allocation the default for fully managed projects. Authors adopting SPIEL in an existing cartridge could reserve specific regions or explicitly assign resources to particular locations.

---

### Q92 — A cartridge budget report


Should every build provide a detailed accounting of the resources consumed by the game?

An illustrative report might look like this.

```text
SPIEL BUILD — The Unexpected Exit

Lua tokens      7,412 / 8,192    90%
Sprites           187 / 256      73%
Sound effects      42 / 64       66%

Token consumption
  Spieler core                1,280
  Navigation                    690
  Dialogue                      544
  Inventory                     316
  Scheduled events              382
  Game-specific behavior      2,840
  Other                       1,360
```

➡️ **Yes.** I'd want to know both the total cost and which features, rooms, assets and instructions are responsible for it. The development tools should distinguish measured costs from estimates.

---

### Q93 — Understanding the cost of a change


Should SPIEL also be able to explain the difference between two builds?

```text
Since previous build

  +182 tokens    Added pathfinding
   +34 tokens    Added bakery interaction
   -67 tokens    Consolidated repeated dialogue
    +8 sprites   Added dragon animation

  Net change     +149 tokens
```

➡️ **Yes.** This would be especially useful as a game approaches the cartridge limits. It could also make optimization a deliberate, measurable process rather than a guessing exercise.

---

### Q94 — Author-defined optimization priorities


Should an author be able to tell SPIEL which resources matter most for a particular project?

```spiel
optimize
  prefer fewer tokens
  prefer faster execution
  preserve dialogue
  preserve artwork
```

For one game, spending more memory to save CPU time might be desirable. Another might benefit from slower initialization in exchange for a smaller cartridge.

➡️ **Yes.** I'd support named optimization profiles and individual preferences. The compiler should explain material trade-offs and preserve game behavior unless the author explicitly permits a change.

---

### Q95 — Graceful degradation


Should authors be able to designate optional content that SPIEL may sacrifice when a cartridge exceeds its budget?

```spiel
optional decorative_clouds
optional alternate_idle_animations
optional additional_greetings

required dragon_dialogue
required puzzle_solutions
```

➡️ **Yes, with explicit author permission.** The compiler could propose a smaller build or apply an approved reduction policy. It should clearly identify every omission. Essential content should never silently disappear to make a cartridge fit.

---

## Building larger games

### Q96 — Automatic cartridge partitioning


We previously agreed to support games spanning multiple cartridges. Should SPIEL also help determine how to divide a game between them?

For example:

```text
Cartridge 1   The river and the bridge
Cartridge 2   The hillside village
Cartridge 3   The Royal Theatre
Cartridge 4   The final performance
```

➡️ **Yes.** I'd let authors establish logical boundaries and have the precompiler suggest arrangements based on resource consumption, shared assets and how frequently the player moves between locations. Authors should retain final control over transitions.

---

### Q97 — Shared resources across cartridges


Should SPIEL manage resources and persistent state across cartridge boundaries automatically where the target platform permits it?

The dragon might appear in every chapter. The player might acquire a lantern in the first cartridge and use it in the fourth.

➡️ **Yes.** I'd give entities stable identities across the project. The precompiler should determine which definitions, assets and state need to accompany each cartridge and warn when the intended persistence exceeds the platform's capabilities.

---

## The development workflow

### Q98 — Several kinds of builds


Should SPIEL support different build configurations for different purposes?

| Build | Purpose |
|---|---|
| Development | Diagnostics, inspection and rapid iteration |
| Playtest | Recording, replay and optional testing controls |
| Validation | Automated checks and resource measurements |
| Release | Optimized, distributable cartridge |

➡️ **Yes.** I'd make the same game source produce all four. Test and diagnostic machinery should ordinarily disappear from release builds. We should also verify that removing it hasn't changed gameplay.

---

### Q99 — Incremental compilation


Should SPIEL understand dependencies well enough to rebuild only the portions of a project affected by a change?

If I change one of the knight's jokes, should I have to regenerate the entire town, solve every procedural puzzle and repack every sprite?

➡️ **No.** I'd recommend incremental compilation with automatic dependency tracking. A clean build should always remain available, and its output should match the incremental build when given identical inputs.

---

### Q100 — Watching for changes


Should SPIEL support a development mode that automatically recompiles a project when the author saves a source file?

Eventually, an author might edit a conversation and immediately see the revised exchange in a running preview, possibly preserving their current position in the game.

➡️ **Yes.** I'd start with automatic rebuilding and restarting. Where the platform and compatibility of the changed data permit it, we could preserve game state and reload individual resources.

---

### Q101 — Source-level debugging


Should errors encountered inside a generated cartridge be traceable back to the original SPIEL source?

For example, instead of receiving a confusing error in a generated Lua table, the author might see:

```text
kitchen.spiel, line 47

The baker attempted to give the player
an item she no longer possesses.

  give pie to player
       ^^^

The pie was removed by:
  bakery.spiel, line 82

Current room: kitchen
Current event: boat_passes
```

➡️ **Yes.** I'd have the precompiler retain source mappings on the development machine. Monkey Lives recordings, runtime diagnostics and compiler messages could all use those mappings to explain problems in terms the author understands.

---

### Q102 — Inspectable generated code


Should authors always be able to examine the Lua, encoded instructions, tables and other assets SPIEL produces?

➡️ **Yes.** Even if the release cartridge uses highly compressed data, the development tools should be capable of explaining it. An experienced developer should be able to understand what SPIEL has done, investigate performance problems and learn from its output.

---

### Q103 — Reproducible builds


Should we require that the same source files, assets, generator seeds, compiler version and build settings produce byte-for-byte identical cartridges?

➡️ **Yes.** I'd make reproducible builds a foundational requirement. That supports version control, regression testing, preservation, debugging and reliable comparisons between releases.

---

We've crossed the hundred-question mark, and a fairly distinctive philosophy is emerging.

**An author should be able to describe a world more elaborate than the target machine could afford to simulate directly. The precompiler's job is to find an efficient way to make that world playable.**

The next major branch I'd like to explore is the language itself. We've been writing hypothetical SPIEL statements throughout this interview. We should decide which characteristics of those examples we actually want to make part of the language, including grammar, vocabulary, expressions, reusable definitions and how much conventional programming we want to expose to authors.

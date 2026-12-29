# Round 14 — Debugging and the development environment

[Design record](README.md) · Q191–Q210 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Inspecting a running game

### Q191 — An interactive debugger


Should SPIEL provide an interactive debugger that understands the language and the game world?

Imagine pausing an adventure and asking:

```spiel
inspect dragon
```

Receiving something like:

```text
Ferdinand
  Type          Actor
  Location      Bakery
  Activity      Eating pie
  Mood          Content
  Inventory     Royal Theatre ticket
  Objective     Experience ride
  Next event    Perform show in 42 seconds

Defined in characters/dragon.spiel
```

➡️ **Yes.** I'd make the game world's vocabulary the primary debugging interface. Authors should be able to investigate their creations without understanding the generated Lua or internal memory representation.

---

### Q192 — A development console


Should development builds support an interactive console accepting ordinary SPIEL instructions?

```spiel
move player to theatre
give player lantern
set time to midnight
make dragon angry
begin final_performance
```

➡️ **Yes.** I'd allow the author to experiment with the game while it runs, using the same vocabulary they use to write it. Changes made through the console should be distinguishable from ordinary gameplay in recordings and diagnostics.

---

### Q193 — Source-level breakpoints


Should authors be able to pause execution at a particular SPIEL instruction, event or change in world state?

```spiel
break when dragon enters bakery
break when player loses lantern
break when score < 0
break before final_performance
```

➡️ **Yes.** I'd support conventional source-line breakpoints alongside conditions expressed in the language of the game. The debugger should identify which script was responsible for satisfying the breakpoint.

---

### Q194 — Stepping through execution


Should the debugger support several different meanings of advancing one step?

| Step | Advances to |
|---|---|
| Frame | The next rendered frame |
| Tick | The next simulation update |
| Instruction | The next SPIEL instruction |
| Action | The next completed action |
| Event | The next dispatched event |
| Turn | The next player turn |
| Decision | The next monkey decision |

➡️ **Yes.** Somebody investigating a platforming collision needs a different level of precision from somebody investigating why the knight changed his mind during a conversation.

---

### Q195 — Time-travel debugging


Should an author be able to move backward through a recorded game, inspect an earlier state and resume from that point?

Imagine discovering that the dragon is inexplicably carrying a pie. The author could rewind until the pie entered his inventory and inspect the responsible instruction.

➡️ **Yes.** I'd build this around deterministic replay, periodic snapshots and branching recordings. The development machine could shoulder the storage and computation costs.

---

## Understanding cause and effect

### Q196 — Explaining why something happened


Should SPIEL record the causal relationships between events, actions and changes to the world?

For example:

```text
Why is the kitchen window closed?

  The baker closed it.
    Because the dragon breathed fire.
      Because a boat approached the bridge.
        Because the ride resumed operation.
          Because the player repaired the pump.
```

➡️ **Yes.** I'd make causal tracing an optional development capability. Authors should be able to follow an outcome backward through the chain of events that produced it, including events occurring in other rooms.

---

### Q197 — Explaining why something didn't happen


Should SPIEL also be able to explain why an expected action failed to occur?

```text
Why didn't the dragon board the boat?

  Requirement failed:
    dragon is free

  Because:
    substitute is ready       true
    knight is present         true
    dragon is off duty        false

  Duty ends at 18:00.
  Current time is 17:42.
```

➡️ **Yes.** I think this could be one of SPIEL's most valuable debugging features. Authors often know what they expected their game to do. Identifying the condition that prevented it can be considerably more difficult.

---

### Q198 — Watching properties and expressions


Should authors be able to maintain a live list of values and expressions they want to monitor?

```spiel
watch dragon location
watch player inventory
watch number of remaining enemies
watch whether bridge is passable
watch next boat arrival
```

➡️ **Yes.** I'd support watching individual properties, relationships, collections and compound questions. The debugger should highlight changes and allow the author to inspect their history.

---

### Q199 — Visual debugging overlays


Should the development environment be able to superimpose information directly on the game display?

Potential overlays include:

- Collision boundaries.
- Walkable areas.
- Navigation paths.
- Interaction regions.
- Sprite attachment points.
- Actor destinations.
- Fields of vision.
- Invisible triggers.
- Camera boundaries.
- Active particle counts.

➡️ **Yes.** I'd make overlays independently selectable, with capabilities supplied by the relevant engines and libraries.

An author should be able to immediately see why a character cannot walk through a doorway.

---

## Understanding the entire game

### Q200 — A world map generated from the source


Should SPIEL automatically construct a navigable representation of the game's world?

For example:

```text
                   Royal Theatre
                         |
Bakery ─────────── Town Square ─────── Clock Tower
   |                     |
Kitchen              Main Street
   |                     |
Riverbank ──────────── Bridge ───────── Exit
                         |
                     Dragon's Den
```

➡️ **Yes.** I'd derive this from declared rooms, exits, relationships and transitions. Authors could identify disconnected areas, one-way passages, conditional routes and locations that no monkey has visited.

Procedurally generated worlds could also be inspected for individual seeds.

---

### Q201 — Conversation and narrative diagrams


Should SPIEL automatically generate diagrams of conversations, objectives, puzzle dependencies and narrative branches?

Imagine selecting the objective **Give the dragon a ride** and seeing every known prerequisite, alternate solution and dependent conversation.

➡️ **Yes.** I'd provide several views of the same underlying program. These diagrams could reveal inaccessible dialogue, circular dependencies, missing transitions and story branches that receive little attention.

---

### Q202 — A searchable encyclopedia


Should every SPIEL project be capable of generating its own searchable reference manual?

Imagine opening the entry for the **brass tray** and finding:

- Its definition and artwork.
- Its original location.
- Every action that accepts it.
- Every conversation that mentions it.
- Every puzzle in which it participates.
- Every script capable of moving or destroying it.
- Every Monkey Lives test involving it.

➡️ **Yes.** I'd generate this from the project's source and compiler knowledge. It would be especially useful when returning to a game after several months or collaborating with another author.

---

## Editing and experimentation

### Q203 — A dedicated SPIEL editor


Should SPIEL eventually provide its own graphical authoring environment?

I'm imagining an application with a source editor, vocabulary browser, asset inspector, running preview, debugger and Monkey Lives laboratory.

➡️ **Yes.** I'd make it an optional application built around the same compiler and public interfaces used by command-line tools. Authors should remain free to work entirely in their preferred text editor.

---

### Q204 — Standard editor integration


Should SPIEL support existing development environments through standard protocols such as the Language Server Protocol?

This could provide:

- Syntax highlighting.
- Context-sensitive completion.
- Inline diagnostics.
- Go to definition.
- Find references.
- Safe renaming.
- Documentation on hover.
- Suggested corrections.

➡️ **Yes.** I'd prioritize this ahead of building a comprehensive dedicated editor. It could give authors a comfortable development experience while keeping the compiler independent of any particular application.

---

### Q205 — Visual scene editing


Should authors eventually be able to construct a scene by dragging objects into position, drawing boundaries and connecting exits?

For example, an author could position the knight on the bridge visually, and the editor would update the corresponding SPIEL declaration.

➡️ **Yes.** I'd make visual editing another way of manipulating ordinary SPIEL source. An author should be able to switch between the visual editor and a text editor without losing information, comments or intentional organization.

---

### Q206 — An interactive scratchpad


Should SPIEL include a place to experiment with individual instructions, expressions, artwork and generators without creating an entire game?

For example:

```spiel
draw cottage
  width 40
  windows 3
  chimney true
```

Or:

```spiel
generate dungeon
  seed 186
  rooms 12
```

➡️ **Yes.** I'd like authors to see immediate results, adjust parameters and promote successful experiments into their actual projects. This could also make the documentation interactive.

---

### Q207 — Debugging the precompiler itself


Should SPIEL allow authors to inspect the individual stages of compilation?

For instance, an author could examine:

1. The original SPIEL source.
2. The resolved vocabulary and definitions.
3. The expanded library instructions.
4. Generated entities and assets.
5. Optimizations and eliminated content.
6. Resource allocation.
7. The resulting cartridge.

➡️ **Yes.** I'd make each meaningful transformation inspectable. If a generator produces something unexpected or a feature consumes too many tokens, the author should be able to determine where that happened.

---

## Beyond PICO-8

### Q208 — A reference runtime on the development machine


Should SPIEL eventually include a native development-machine runtime capable of executing SPIEL projects independently of PICO-8?

This could allow us to:

- Run thousands of Monkey Lives without rendering graphics.
- Inspect game state without cartridge limitations.
- Execute individual rules and scenes.
- Experiment with games before optimizing them.
- Run automated tests on machines without PICO-8 installed.
- Provide immediate previews within an editor.

➡️ **Yes.** I'd make this a long-term architectural goal. It could become the reference implementation of SPIEL's execution semantics.

We would still need conformance testing against actual target platforms. A successful simulation on a development machine cannot establish that a cartridge fits, performs adequately or behaves identically on PICO-8.

---

### Q209 — Target comparison


Should SPIEL be able to execute the same recorded playthrough on two different runtime implementations and compare the results?

For example:

```text
Reference runtime       PICO-8 runtime

Tick 1,240              Match
Tick 1,241              Match
Tick 1,242              Divergence

Expected dragon.x       47
Observed dragon.x       48
```

➡️ **Yes.** I'd make cross-runtime comparison part of our compatibility testing. The framework should identify the first meaningful divergence and account for explicitly permitted platform differences.

---

### Q210 — An integrated development workbench


Should all these capabilities eventually be brought together into a unified graphical environment with its own identity?

Perhaps something along the lines of:

- **SPIEL Studio**
- **The Playhouse**
- **Backstage**
- **The Workshop**
- **Spielwright**

➡️ **Yes.** My current favorite is **Backstage**. It fits the theatrical and attraction-inspired terminology we've developed, and it describes precisely where an author goes to see how the performance works.

I would reserve the name for now and let the development tools mature before committing to building the application.

---

There is a particularly interesting possibility behind Q208.

We may eventually have three complementary environments:

| Environment | Purpose |
|---|---|
| **SPIEL** | Write and compile the game. |
| **Spieler** | Run an adventure on the target platform. |
| **Backstage** | Observe, experiment with and debug the game. |

Monkey Lives could operate across all three.

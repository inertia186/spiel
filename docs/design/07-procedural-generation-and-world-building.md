# Round 7 — Procedural generation and world building

[Design record](README.md) · Q71–Q86 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Describing what should exist

### Q71 — Declarative generation


Should authors be able to describe what they want a generator to produce without specifying the algorithm that produces it?

```spiel
generate dungeon
  floors 10
  rooms per floor 8 to 16
  require connected rooms
  require reachable exit
  require treasure room
  forbid isolated corridors
```

➡️ **Yes.** SPIEL should understand constraints, requirements and preferences. A suitable generator could determine how to satisfy them. An author shouldn't need to understand dungeon-generation algorithms to create a dungeon.

---

### Q72 — Reusable generator libraries


Should SPIEL provide a library of reusable generators that authors can incorporate into their games?

For example:

| Generator | Potential applications |
|---|---|
| Terrain | Aggreculture, exploration games |
| Dungeons | Oubliette, adventures |
| Platform layouts | Pixel's Progress |
| Puzzle arrangements | Feynjong, Oscillarium |
| Towns and buildings | Adventures, simulations |
| Encounters | RPGs, survival games |
| Characters | Adventures, simulations |
| Weather | Farming, exploration games |
| Dialogue variations | Adventures, comedy games |

➡️ **Yes.** I'd allow generators to be independently developed, imported, configured and shared. A generator developed for one game could become part of the standard library once its usefulness has been demonstrated elsewhere.

---

### Q73 — Generating other SPIEL


Should a generator be capable of producing ordinary, human-readable SPIEL source?

For example, an author could request a village with twelve buildings. SPIEL generates the village, including its inhabitants, streets, interiors and relationships. The author can then open those generated files and begin editing.

➡️ **Yes.** This would give SPIEL a particularly useful role as a creative tool. An author could generate the starting point for a game, take ownership of it and never invoke that generator again.

---

### Q74 — Selective regeneration


Should an author be able to preserve individual parts of a generated world while regenerating everything else?

```spiel
generate village
  buildings 12
  inhabitants 30

  preserve bakery
  preserve town_square
  preserve dragon
```

Perhaps the author likes the bakery and its proprietor but is dissatisfied with the surrounding streets.

➡️ **Yes.** I'd support locking individual entities, regions, relationships and other generated results. Regeneration should respect those decisions and report when the remaining constraints cannot be satisfied.

---

## When things are generated

### Q75 — Multiple generation stages


Should authors be able to specify when something is generated?

```spiel
generate terrain at build
generate village at new_game
generate dungeon upon first_visit
generate encounter upon entry
generate weather every morning
```

➡️ **Yes.** I'd support build-time, initialization-time, on-demand and recurring generation. A single game could use all four. The precompiler should help authors understand the cartridge space and runtime costs of each choice.

---

### Q76 — The existence of unexplored territory


Should a procedurally generated world be capable of existing consistently before the player has actually visited it?

Suppose a player starts a new game, travels north, then east. Another player starts with the same seed, travels east, then north. Should they discover the same village when they reach the same location?

➡️ **Yes, by default.** I'd derive locations from stable world coordinates and seeds wherever practical. Authors could deliberately choose a world that changes according to the route taken when that behavior is part of the design.

---

### Q77 — Persistent changes to generated worlds


Should Spieler and the wider SPIEL framework distinguish between the original generated world and the changes made by the player?

Imagine a forest containing 300 trees. The player cuts down seven, builds a fence and plants three tomatoes.

➡️ **Yes.** Where practical, the game should be able to regenerate the original forest from its seed and remember only the changes. This could make substantially larger persistent worlds possible within constrained storage.

---

## Randomness and control

### Q78 — Independent sources of randomness


Should separate systems have independent random number sequences?

Consider a game that generates terrain, weather, enemy movement and decorative butterflies.

Adding another butterfly shouldn't accidentally change the layout of the dungeon or determine whether the next enemy attacks.

➡️ **Yes.** I'd give authors named sources of randomness, derived from a common game seed. Monkey Lives should be able to reproduce each one.

---

### Q79 — More than uniform randomness


Should SPIEL provide sophisticated but approachable ways to describe randomness?

```spiel
choose weather
  sunny weight 60
  cloudy weight 25
  rain weight 12
  storm weight 3
```

```spiel
choose greeting
  avoid last 3
```

```spiel
deal encounter
  shuffle before first use
  reshuffle when exhausted
```

➡️ **Yes.** Weighted selection, shuffled collections, repetition limits, guaranteed occurrences and probability that changes over time would all be useful. Authors should be able to distinguish between something being unlikely and something being prohibited.

---

### Q80 — Player-accessible seeds


Should SPIEL provide optional facilities for players to enter, discover and share world seeds?

A player might discover a particularly interesting Oubliette dungeon or an unusually challenging Feynjong deal and want somebody else to experience it.

➡️ **Yes.** I'd support human-friendly seed codes, reproducible daily challenges and identification of the generator version used to produce a particular world. Individual games could decide whether to expose these features.

---

## Generating playable content

### Q81 — Solvability as a requirement


Should an author be able to declare that generated content must have a solution?

```spiel
generate deal
  require solvable
  require minimum 6 moves
  require maximum 2 initial matches
```

```spiel
generate dungeon
  require path from entrance to exit
  require key before locked_door
```

➡️ **Yes.** SPIEL should support validators and solvers appropriate to each kind of content. When an author requires a guarantee, the framework should distinguish a proven solution from a successful sample of automated playthroughs.

---

### Q82 — Failure to generate


What should happen when a generator cannot satisfy the author's requirements within its available time or memory?

Should SPIEL provide explicit fallback behavior?

```spiel
generate dungeon
  attempts 20
  require reachable exit

  on failure
    use emergency_dungeon
```

➡️ **Yes.** A build-time generator should provide a useful diagnostic. A runtime generator should have a bounded amount of work and a defined recovery strategy. Players should never be stranded on an endless generation screen.

---

### Q83 — Generated difficulty


Should authors be able to specify desired difficulty through measurable characteristics of generated content?

```spiel
difficulty beginner
  minimum available_moves 4
  maximum solution_length 8
  forbid required_backtracking
```

```spiel
difficulty expert
  minimum solution_length 20
  allow misleading_choices
```

➡️ **Yes.** I'd allow each game to define what difficulty means. Monkey Lives could measure candidate content against different playing strategies. Human playtesting would still be necessary to determine whether those measurements correspond to an enjoyable challenge.

---

## Procedural storytelling

### Q84 — Generating puzzles from world rules


Should SPIEL eventually be capable of constructing puzzles by working backward from a desired outcome?

Suppose the author establishes the following objective.

```spiel
objective
  dragon experiences ride
```

The generator discovers that the dragon cannot leave his post without a replacement. The replacement needs a convincing roar, a pair of glowing eyes and somebody willing to operate it.

Could SPIEL assemble a chain of obstacles and solutions using the objects, characters and rules already present in the world?

➡️ **Yes, as a long-term ambition.** I'd begin with constrained puzzle templates and explicit relationships between prerequisites and outcomes. Build-time generation would give us room to experiment with more expensive planning and validation.

---

### Q85 — Generating entire adventures


Should an author eventually be able to describe the ingredients of an adventure and ask SPIEL to assemble a playable story from them?

```spiel
generate mystery
  setting seaside_hotel
  suspects 6
  witnesses 3
  culprit 1

  require discoverable_motive
  require consistent_alibis
  require unique_solution

  preserve opening_scene
  preserve final_confrontation
```

➡️ **Yes.** I'd let authors supply the characters, dialogue, motivations, story fragments and rules governing how they can be combined. SPIEL could arrange them into different internally consistent adventures, potentially giving each playthrough a different solution.

---

### Q86 — Human authorship of generated content


Should all of these procedural generation capabilities be achievable without depending on a generative AI service?

➡️ **Yes.** I'd make reproducible, algorithmic generation a core capability. AI could optionally assist authors during development, but a SPIEL project should be capable of building, generating content and running entirely offline with its declared tools and assets.

This would preserve reproducibility, portability and the ability to build games long after the original development environment has disappeared.

---

Something particularly appealing about this direction is that **SPIEL could generate games that contain no procedural generation machinery whatsoever.**

We could generate ten thousand Feynjong deals on a development machine, have Monkey Lives evaluate them, select the best 26 and compile those into a cartridge. The player receives a carefully curated puzzle game, and PICO-8 pays only for the finished deals.

That distinction between what the development machine can accomplish and what the cartridge must accomplish deserves an entire round of its own.

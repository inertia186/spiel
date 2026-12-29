# Round 3 — The world according to SPIEL

[Design record](README.md) · Q19–Q30 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Objects, identity and relationships

### Q19 — Everything is an entity


Should SPIEL have a common concept of an entity that can represent practically anything within a game?

A dragon, a window, a playing card, a waveform, a projectile, a room, even an invisible trigger could all be entities with different properties and capabilities.

➡️ **Yes.** I'd establish a common foundation for identity, properties and behavior. Specialized engines could supply additional capabilities appropriate to their genre. The compiler could optimize away anything an individual entity doesn't need.

---

### Q20 — Composition


Should authors be able to construct entities by combining reusable characteristics?

For example, using hypothetical syntax:

```spiel
object lantern
  is portable
  is breakable
  is flammable
  provides light
```

```spiel
actor dragon
  is intelligent
  is flammable
  provides light
  can fly
  can speak
```

➡️ **Yes.** Each characteristic could supply properties, behaviors and responses. A lantern and a dragon could share the ability to illuminate a room despite having very little else in common.

---

### Q21 — Properties beyond flags


Should SPIEL support author-defined properties with meaningful data types?

```spiel
actor dragon
  name "Ferdinand"
  age 312
  temperament friendly
  hungry true
  favorite_food pie
  patience 85 percent
```

➡️ **Yes.** I'd support numbers, text, truth values, author-defined sets of possible values, references to other entities and collections. The precompiler should catch nonsensical operations before the game runs.

---

### Q22 — Relationships


Should relationships between entities be a first-class concept?

```spiel
the knight fears the dragon
the dragon trusts the baker
the baker owns the lantern
the lantern is inside the cupboard
the cupboard is in the kitchen
```

This could apply equally to other genres.

```spiel
the farmer owns the field
the field borders the river
the goblin belongs to the red faction
```

➡️ **Yes.** Authors should be able to describe, query and change relationships directly. This would make inventory, containment, ownership, geography and social interactions considerably easier to express.

---

## How the world behaves

### Q23 — Emergent behavior


Should SPIEL allow outcomes that the author never explicitly scripted, as long as they follow the established rules of the game?

Imagine the author defines these rules.

```spiel
when fire touches something flammable
  ignite it

when something burning enters water
  extinguish it
```

The player might discover that a burning wooden chair can be thrown into the river, even though the author never wrote a specific interaction between that chair and that river.

➡️ **Yes.** I'd make this an optional capability. An author could build a tightly scripted comedy adventure, a simulation full of unexpected interactions, or something between them.

---

### Q24 — Exceptions to general rules


When a general rule and a more specific rule both apply, should the specific rule ordinarily take precedence?

For instance:

```spiel
when fire touches something flammable
  ignite it
```

```spiel
when fire touches the dragon
  say dragon "a little to the left, please."
```

➡️ **Yes.** I'd let the specific rule override the general rule by default. Authors could explicitly request that both run. Equally applicable conflicting rules should produce a diagnostic instead of silently depending on their order in the source file.

---

### Q25 — Attempts versus outcomes


Should SPIEL distinguish between a character attempting an action and that action actually succeeding?

```spiel
before opening the door
  if the door is locked
    say player "that figures."
    prevent opening

after opening the door
  reveal the staircase
```

➡️ **Yes.** This distinction would allow authors to intercept actions, provide amusing failure responses, substitute alternate actions and react to successful outcomes. Monkey Lives could also verify that an attempted action failed for the intended reason.

---

### Q26 — The world beyond the screen


Should the game world be capable of continuing to exist and change when the player isn't looking at it?

Suppose the player leaves a pie in the oven, walks down to the river and spends ten minutes talking to the knight. Should SPIEL be capable of having the player return to a kitchen full of smoke?

➡️ **Yes.** Authors should be able to choose which processes continue elsewhere. The engine could remember when the pie needs to burn and calculate the result when necessary, avoiding the expense of continuously simulating every room.

---

### Q27 — Different concepts of time


Should SPIEL support multiple ways of measuring the passage of time?

```spiel
after 5 seconds
  close window

after 3 turns
  poison player

every morning
  open bakery

after the third boat passes
  begin fireworks
```

➡️ **Yes.** Real time, simulation time, turns and occurrences of events should all be expressible. A turn-based dungeon crawler and a continuously operating amusement ride have very different needs.

---

## Knowledge and perception

### Q28 — What a character knows


Should SPIEL distinguish between what is true in the game world and what an individual character believes or knows?

For example, the dragon might believe the ride ends in a spectacular castle. The knight might know it ends in a gift shop. The player might know neither.

```spiel
the dragon believes the ride ends at the castle
the knight knows the ride ends at the gift_shop
```

➡️ **Yes.** I'd make knowledge and belief optional capabilities. They could support deception, discoveries, rumors, misunderstandings, mysteries and characters who remember previous conversations.

---

### Q29 — Logical state versus appearance


Should an entity's underlying state be independent of how it is presented to the player?

Consider the kitchen window. Right now, Spieler can determine whether it's open by checking which artwork frame is displayed. Eventually, that same open window might appear differently from inside the kitchen, from the river, at night, during a storm or while partially obscured by smoke.

➡️ **Yes.** The window should know that it is open. Each view should decide how to depict that fact. A game could even have an object whose appearance deliberately conceals its actual state.

---

### Q30 — What the monkey knows


Should Monkey Lives support different levels of knowledge about the game world?

For example:

| Monkey | Knowledge |
|---|---|
| **Random** | Knows only which buttons it can press. |
| **Player** | Knows what the game has revealed to the player. |
| **Experienced** | Remembers discoveries from previous lives. |
| **Omniscient** | Can inspect the entire game state and authored rules. |

➡️ **Yes.** These would answer very different testing questions. An omniscient monkey could establish that a puzzle has a solution. A monkey limited to player knowledge could help uncover whether the game provides enough information to discover that solution.

---

The combination of **Q23, Q26 and Q28** has particularly interesting implications for our adventure. The dragon could have a life outside the player's immediate experience, form an opinion about the player, and change his behavior based on something the player did elsewhere.

And none of those capabilities would have to occupy a single token in a game that doesn't use them.

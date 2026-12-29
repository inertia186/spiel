# Round 6 — Characters, dialogue and storytelling

[Design record](README.md) · Q57–Q70 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

The dragon has been performing the same scene for thirty years. He knows exactly when to breathe fire. He has no idea what happens around the bend.

How much of that personality should SPIEL be able to express?

## Conversations

### Q57 — Screenplay-style dialogue


Should authors be able to write conversations in a format that resembles a screenplay, without repeatedly issuing instructions to display text?

```spiel
conversation around_the_bend

  dragon:
    What happens next?

  player:
    This is my first time.

  dragon:
    Mine too, if we can get
    somebody to cover for me.
```

➡️ **Yes.** I'd make this the simplest way to write dialogue. More elaborate instructions could be introduced whenever the author needs them.

---

### Q58 — Multiple conversation models


Should Spieler support several fundamentally different approaches to conversation?

- A branching dialogue tree.
- A list of subjects the player can ask about.
- Showing someone an inventory item.
- Contextual conversation based on recent events.
- A completely scripted exchange.
- Free-form text input where the platform permits it.

➡️ **Yes.** I'd allow authors to combine these approaches within a single conversation. A scripted greeting might lead to a selection of topics, followed by an opportunity to show the character something.

---

### Q59 — Conversations as knowledge


Should discovering something in one conversation naturally create opportunities in another?

For example:

```spiel
baker:
  The knight used to work
  at the Royal Theatre.

player learns knight_was_actor
```

Later:

```spiel
topic royal_theatre
  available when player knows knight_was_actor

  player:
    I understand you used to act.

  knight:
    Used to?
```

➡️ **Yes.** I'd connect dialogue directly to the knowledge system we established in Round 3. That would allow information itself to become a kind of inventory.

---

### Q60 — Remembering previous conversations


Should characters remember which subjects they've discussed, how often they've been asked, and what the player previously said?

```spiel
topic directions

  first time
    knight:
      Across the bridge and turn left.

  second time
    knight:
      Across the bridge. Left.

  afterward
    knight:
      Have you considered a career
      in cartography?
```

➡️ **Yes.** I'd make conversation history available automatically when requested. Authors could use it for jokes, evolving relationships, repeated hints and dialogue that acknowledges the player's persistence.

---

## Personality and autonomy

### Q61 — Character motivations


Should SPIEL allow authors to give characters objectives that they actively pursue?

```spiel
actor dragon
  wants to experience ride
  must perform show
  fears losing job
  refuses to disappoint children
```

The dragon might want to leave, but be unwilling to do so until the player has arranged a convincing substitute.

➡️ **Yes.** I'd support an optional system of authored goals, obligations and priorities. Characters could select from behaviors the author has provided, allowing them to respond to changing circumstances while retaining their intended personality.

---

### Q62 — Character routines


Should characters be able to follow schedules and routines independently of the player?

```spiel
routine baker
  at dawn
    prepare dough

  every morning
    bake pies

  during performance
    close window

  at sunset
    lock bakery
    go home
```

➡️ **Yes.** This could make a town feel inhabited, create opportunities for puzzles and support other genres such as farming games, simulations and role-playing games.

Authors could also use routines that follow recurring events instead of a conventional clock.

---

### Q63 — Characters interacting with one another


Should two or more non-player characters be able to have conversations, exchange possessions, share information and influence one another without the player's involvement?

Imagine the player tells the baker that the dragon wants to ride the attraction. Later, the knight confronts the dragon because the baker told him.

➡️ **Yes.** I'd allow characters to participate in many of the same actions available to the player. The author would decide whether information spreads, who can be trusted and what consequences follow.

---

### Q64 — Emotional state and expression


Should characters have optional emotional states that influence their dialogue, appearance, animations and decisions?

```spiel
when player insults knight
  knight becomes offended

when player apologizes
  if knight is offended
    knight becomes suspicious
```

➡️ **Yes.** I'd let authors define the emotions relevant to their particular game. A comedy adventure might need `embarrassed`, `indignant` and `smug`, while a survival game might need `afraid`, `exhausted` and `desperate`.

---

## Delivering the performance

### Q65 — Speech presentation


Should each character be capable of having an individual style of speech presentation?

```spiel
actor dragon
  speech color orange
  speech speed slow
  voice rumble
  portrait dragon_face

actor knight
  speech color silver
  speech speed brisk
  voice clatter
```

➡️ **Yes.** I'd support speech bubbles, text panels, portraits, character-specific sound effects, pacing and optional typewriter effects. Authors should be able to define a game's overall presentation and selectively override it for particular characters.

---

### Q66 — Comic timing


Should SPIEL provide explicit control over timing within a line of dialogue?

Imagine the knight examining the dragon's proposed disguise.

```spiel
knight:
  Well ...
  [pause 1 second]
  I suppose technically ...
  [look at dragon]
  [pause 2 seconds]
  those are wings.
```

➡️ **Yes.** Timing is particularly important in comedy. Pauses, gestures, expressions, interruptions and reactions should be easy to interleave with dialogue. The player should generally retain the ability to accelerate text and advance at their own reading pace.

---

### Q67 — Overheard conversations


Should dialogue be capable of occurring in the background without taking control away from the player?

For instance, as the player walks past the bakery:

> **Baker**
> He's done it again.
>
> **Apprentice**
> The dragon?
>
> **Baker**
> The piano teacher.

The player could stop to listen, continue walking or interrupt the conversation.

➡️ **Yes.** I'd distinguish conversations that engage the player from ambient dialogue that contributes to the world. Overheard information could become knowledge if the player was close enough to hear it.

---

## Narrative structure

### Q68 — Story progression


Should SPIEL provide explicit concepts for organizing a story into acts, chapters, scenes, objectives and milestones?

```spiel
act 1 "The Unexpected Exit"
  objective leave_boat
  objective explore_town
  objective meet_dragon

act 2 "A Suitable Replacement"
  objective find_roar
  objective provide_eyes
  objective arrange_seating
```

➡️ **Yes.** I'd make these organizational tools optional. An author could use them to manage a complex adventure, track progress, establish save points and organize automated tests without forcing every story into a linear structure.

---

### Q69 — Multiple endings


Should SPIEL explicitly support branching narratives, alternate endings and consequences that persist across chapters?

Perhaps the dragon gets to ride. Perhaps the player takes over his job. Perhaps the entire town decides it deserves a day off.

➡️ **Yes.** I'd let authors define several valid conclusions and make each one independently testable through Monkey Lives. A game could also have secret endings and conclusions that depend on decisions made much earlier.

---

### Q70 — Localization


Should we design SPIEL from the beginning so that dialogue, interface text, character names and other player-facing text can eventually be translated into other languages?

➡️ **Yes.** Authors should be able to write dialogue naturally in their preferred language. The precompiler could extract translatable text, preserve its context and produce separate language-specific builds when cartridge capacity requires it.

We should also account for text wrapping, different word lengths and the limitations of the target platform's character set.

---

There's a distinction I'd like to explore in the next round if these recommendations hold. **How much of a game's world should the author explicitly create, and how much should SPIEL be able to generate on the author's behalf?**

That takes us into procedural generation, reusable world-building tools, randomness and the possibility of generating entire *playable* adventures.

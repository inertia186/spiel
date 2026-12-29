# Round 4 — The Spieler execution model

[Design record](README.md) · Q31–Q42 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

Our original adventure provides an excellent example of the problem. The dragon has a job to do, the knight has a conversation to finish, the boats keep arriving, and the player has absolutely no obligation to cooperate with any of them.

## Simultaneous activity

### Q31 — Multiple independent scripts


Should Spieler be capable of running multiple scripts simultaneously?

Imagine all of these happening at once.

- The player is climbing the stairs.
- The baker is preparing a pie.
- The dragon is rehearsing his speech.
- A boat is approaching the bridge.
- A clock is counting down to the next performance.

➡️ **Yes.** I'd give each active script its own place in its instructions and its own conditions for continuing. Spieler could advance them cooperatively during each game update. Our current interpreter's ability to suspend one conversation for an announcement is an early version of this idea.

---

### Q32 — Explicit parallelism


Should an author be able to specify that several actions happen together, and that the script must wait for all of them to finish?

```spiel
together
  move knight to bridge
  move dragon to tower
  raise drawbridge
  dim lights

say announcer "and so our story begins."
```

➡️ **Yes.** This would be particularly valuable for staging scenes, choreography, elaborate puzzle mechanisms and transitions. Authors should also be able to start an action and continue without waiting for it.

---

### Q33 — Deterministic execution


Should Spieler guarantee that identical starting conditions, random seeds and player inputs produce identical game outcomes?

➡️ **Yes.** I'd make deterministic execution a fundamental requirement wherever the framework controls execution. This would underpin Monkey Lives, debugging, procedural generation, saved games and reproducible playtest reports.

An extension that introduces nondeterministic behavior should have to declare it.

---

## Events and interruptions

### Q34 — Events as a universal communication mechanism


Should any part of a game be able to announce that something happened, allowing other parts of the game to react independently?

```spiel
when dragon breathes fire
  emit tremendous_roar
```

Elsewhere:

```spiel
when tremendous_roar
  shake window
```

```spiel
when tremendous_roar
  wake sleeping_cat
```

```spiel
when tremendous_roar
  frighten passengers
```

➡️ **Yes.** The dragon's script shouldn't need to know about every window, cat and passenger in the game. Authors should be able to add reactions without modifying the original event.

---

### Q35 — Interruptibility


Should an author explicitly control which activities can be interrupted, and under what circumstances?

For instance, the knight could interrupt his conversation to perform his oath of vengeance. A juggler might need to finish catching his knives first.

```spiel
conversation sore_knees
  interruptible between lines
  resume afterward
```

```spiel
sequence juggling_knives
  uninterruptible
```

➡️ **Yes.** I'd support interruption at safe points, immediate interruption, deferred interruption and cancellation. The default should protect the integrity of an action and give the player time to finish reading a line.

---

### Q36 — Competing demands on an actor


Suppose the player asks the dragon a question at exactly the moment the dragon is scheduled to breathe fire. Should authors be able to establish priorities for competing activities?

```spiel
activity perform_show
  priority 80

activity converse
  priority 40

activity escape_fire
  priority 100
```

➡️ **Yes.** I'd provide named priority levels with optional numerical control. Authors should be able to decide whether a lower-priority activity waits, resumes later, or is abandoned.

---

### Q37 — Reconsidering interrupted actions


Suppose the player is talking to the baker about purchasing a pie. The conversation is interrupted by a performance. During that performance, somebody steals the pie.

Should Spieler reconsider whether the original transaction is still possible before completing it?

➡️ **Yes.** Actions that depend on changing world conditions should be able to recheck their requirements when they resume.

```spiel
on resume
  unless baker has pie
    say baker "well, that's inconvenient."
    cancel transaction
```

Otherwise, we risk selling nonexistent pies, duplicating inventory and completing impossible actions.

---

## Time and player agency

### Q38 — Reading time


Should the default behavior of a Spieler adventure protect players from missing opportunities because they read slowly?

Imagine the player is reading a particularly funny line of dialogue while the last boat of the evening approaches.

➡️ **Yes.** By default, I'd protect consequential opportunities during dialogue and menus while allowing ambient animation and recurring performances to continue. Authors could deliberately introduce time pressure when it serves the game.

---

### Q39 — Waiting as a player action


Should Spieler allow the player to deliberately advance time?

For example:

```spiel
wait until next boat
wait until sunset
wait for baker
wait 3 turns
```

➡️ **Yes.** I'd support waiting as an optional player capability, with the ability to advance directly to a meaningful event when the simulation permits it. Monkey Lives could use the same capability when available to a human player.

---

### Q40 — Skipping performances


Should authors be able to make scripted sequences skippable while guaranteeing that their essential consequences still occur?

Imagine the player has watched the knight's introduction twelve times and would rather get on with the adventure.

➡️ **Yes.** I'd distinguish essential changes to the world from their presentation. Skipping a sequence should still deliver a promised inventory item, advance the story and leave the actors in their intended positions.

The author could also make a sequence skippable only after its first viewing.

---

## Reliability

### Q41 — Impossible waits


What should happen if a script is waiting for an event that can no longer occur?

For example:

```spiel
wait until dragon arrives
```

Unfortunately, the dragon has already boarded a boat and left town.

Should SPIEL actively help detect these situations?

➡️ **Yes.** I'd have the precompiler identify provably impossible waits, Monkey Lives investigate potential ones, and development builds report scripts that appear stuck. Authors should also be able to provide explicit timeouts and alternative outcomes.

---

### Q42 — The cost of simulation


Should SPIEL allow authors to describe a sophisticated simulation while permitting the precompiler to simplify its execution wherever the observable result remains equivalent?

For example, a pie that takes ten minutes to bake doesn't necessarily need to be updated 18,000 times. The game could remember when it was put in the oven and when it will be ready.

➡️ **Yes.** Especially on PICO-8. I'd want authors to think about the behavior of their world while the precompiler handles as much of the bookkeeping and optimization as it safely can.

---

There is an interesting consequence to these decisions. We could eventually write the ride's entire recurring performance as a SPIEL script and allow the player to **step inside that performance while it is running**.

The show could continue with or without the player. And getting the dragon onto a boat would mean finding a way to keep that show running in his absence.

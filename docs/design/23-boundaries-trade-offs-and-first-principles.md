# Round 23 — Boundaries, trade-offs and first principles

[Design record](README.md) · Q365–Q384 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## What SPIEL should deliberately avoid becoming

### Q365 — A general-purpose programming language


Should we deliberately resist turning SPIEL into a general-purpose replacement for Python, Lua or other conventional programming languages?

For example, should somebody be able to write a database server, accounting application or operating system in SPIEL?

➡️ **Yes, we should resist that expansion.** SPIEL should remain concerned with creating games, interactive experiences, simulations and the tools that support them. Its expressiveness should serve those purposes.

---

### Q366 — A mandatory ecosystem


Should we guarantee that an author can use individual SPIEL capabilities without adopting the entire ecosystem?

Somebody might want only the sprite generator, table packer, testing framework or dialogue interpreter.

➡️ **Yes.** I consider partial adoption one of our most important architectural commitments. We should continually verify that it remains possible as the framework grows.

---

### Q367 — A replacement for native game development


Should we explicitly acknowledge that handwritten Lua will sometimes be the better solution for a particular game or mechanic?

➡️ **Yes.** We should evaluate SPIEL on whether it makes a game easier to create, maintain, understand or test. Achieving 100% SPIEL adoption at the expense of those benefits would be a poor result.

---

### Q368 — Compatibility with other languages


Should we avoid making compatibility with Inform, SCUMM or any other existing language a requirement for SPIEL's design?

➡️ **Yes.** We should study their successful ideas, learn from their limitations and remain free to develop our own solutions. Future importers could provide compatibility where useful.

---

## When our principles conflict

### Q369 — Readability versus efficiency


Suppose a readable SPIEL instruction costs substantially more cartridge space than a less intuitive alternative.

Should we preserve the readable source language and first investigate improvements to the compiler?

➡️ **Yes.** The author should ordinarily describe their intention clearly. If an optimization requires the author to change how something is expressed, the compiler should explain the cost and offer alternatives.

---

### Q370 — Portability versus platform identity


Suppose an exciting PICO-8 technique depends on a characteristic that would be difficult to reproduce on another platform.

Should we allow the technique even if it makes that particular game less portable?

➡️ **Yes.** The character of the target machine is part of the creative opportunity. Platform-specific capabilities should be explicitly identified so that authors understand the trade-off.

---

### Q371 — Convenience versus predictability


Suppose the compiler encounters an ambiguous instruction and can make a fairly convincing guess about what the author intended.

Should it refuse to compile that instruction until the ambiguity is resolved?

➡️ **Yes.** I'd prefer a helpful diagnostic over a silently incorrect game. Backstage could propose corrections, but the compiler should assign meaning deterministically.

---

### Q372 — Automatic optimization versus creative intent


If a game exceeds the cartridge budget, should the compiler ordinarily fail the build instead of independently deciding which creative elements to remove?

For example, it might be tempting to shorten dialogue, eliminate decorative characters or remove an alternative solution.

➡️ **Yes.** It should report the problem, identify potential savings and offer alternatives. Automatic reductions should be restricted to transformations that preserve behavior or policies the author has explicitly approved.

---

### Q373 — Simulation versus storytelling


Suppose the world's simulation produces a perfectly logical outcome that undermines the intended story.

Perhaps the dragon discovers how to arrange his own replacement, boards the boat and finishes the adventure before the player has left the bakery.

Should the author be able to establish narrative constraints that prevent otherwise valid emergent outcomes?

➡️ **Yes.** Authors should be able to decide which parts of the world are open to emergence and which events require particular narrative conditions. The framework should help identify conflicts between those rules.

---

### Q374 — Realism versus fun


Should SPIEL avoid imposing realistic physical, social or economic behavior as an inherent requirement of its world model?

A character might carry a piano in their pocket, enter a building that's larger on the inside or retrieve yesterday's newspaper from tomorrow.

➡️ **Yes.** Internal consistency with the author's rules matters more than consistency with the real world. Particularly if we're going to make comedy adventures.

---

### Q375 — Automation versus player discovery


Should game-authoring tools avoid automatically exposing puzzle solutions to human players simply because SPIEL understands how those puzzles work?

➡️ **Yes.** The development environment might know exactly how to complete an adventure. What the player learns, when they learn it and how much assistance they receive should remain creative decisions.

---

## Correctness and trust

### Q376 — Evidence versus guarantees


Should SPIEL explicitly distinguish between behavior that has been mathematically established, exhaustively checked, experimentally observed or merely inferred?

For example, a million successful Monkey Lives might provide compelling evidence that a dungeon generator works. They don't necessarily prove that every possible dungeon is solvable.

➡️ **Yes.** I'd require diagnostics and reports to distinguish these levels of confidence. The framework should never claim a stronger guarantee than its evidence supports.

---

### Q377 — The authoritative execution environment


If Backstage and the native PICO-8 cartridge disagree about the outcome of a scene, should the discrepancy be treated as a defect requiring investigation before we claim compatibility?

➡️ **Yes.** The specification establishes intended behavior. The physical target establishes what players actually experience. Either implementation might contain the defect, and neither should automatically be assumed correct.

---

### Q378 — Independent verification


Should SPIEL avoid relying exclusively on tests generated from the same rules that implement the behavior being tested?

For example, a defective definition of what constitutes a legal Feynjong match could cause both the game and an automatically generated test to agree on the wrong answer.

➡️ **Yes.** I'd preserve independently authored expectations, reference implementations, known solutions and human playtesting. Automated consistency checks are valuable, but agreement alone cannot establish correctness.

---

## Preserving our ability to change direction

### Q379 — The freedom to break compatibility before 1.0


Should we permit breaking changes to experimental SPIEL syntax and architecture during the 0.x releases, provided we document them and migrate our own examples and consumers?

➡️ **Yes.** I'd avoid making an unfortunate prototype decision permanent simply because we implemented it early. We'd still preserve tagged releases and provide migration assistance where practical.

---

### Q380 — Keeping the interview in perspective


Should we explicitly recognize that agreement on a capability during this interview establishes its desirability, without establishing its technical feasibility, final design or implementation priority?

➡️ **Yes.** This is especially important for advanced simulation, automatic optimization, procedural storytelling, cross-platform execution and AI-assisted development.

I'd like future contributors to understand which decisions express a goal and which have already been demonstrated by working software.

---

### Q381 — The right to remain small


If SPIEL becomes a delightful, useful PICO-8 game creation framework but never develops a desktop backend, graphical IDE, package registry or sophisticated AI integration, should we still consider it a successful project?

➡️ **Absolutely yes.** I think this is an essential safeguard against our own enthusiasm.

---

## The original dream

### Q382 — The purpose of the project


I'd like to propose the following mission statement.

> **SPIEL is an open-source language and framework for creating games and interactive worlds. It gives authors an expressive vocabulary for describing what they imagine, while its development tools find efficient ways to bring those worlds to life on constrained machines.**
>
> **Beginning with PICO-8, SPIEL explores how much creative freedom can fit inside a fantasy console cartridge.**

Should that become our foundational mission statement?

➡️ **Yes.** I think it captures the technical ambition, the creative motivation and the importance of the platform that started it all.

---

### Q383 — Our measure of creative success


Should we retain the following as a guiding question when making decisions about SPIEL?

> Does this make it easier for somebody to create something they previously could only imagine?

➡️ **Yes.** Performance, portability, testing and elegant architecture all matter. This is the reason for pursuing them.

---

### Q384 — The dragon


After everything we've discussed, should we consider the original adventure complete only when we can finally give the dragon his ride?

➡️ **Yes.**

I rather like the idea that, somewhere in SPIEL's eventual history, there will be a regression test resembling this:

```spiel
life the_long_awaited_ride

  arrange replacement for dragon
  prepare seat aboard boat
  invite dragon aboard
  ride beyond bridge

  expect dragon has seen the ending
  expect performance continues
  expect dragon is happy
```

That would be quite a satisfying test to watch pass.

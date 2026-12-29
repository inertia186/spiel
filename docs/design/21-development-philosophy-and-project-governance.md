# Round 21 — Development philosophy and project governance

[Design record](README.md) · Q325–Q344 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Protecting the vision

### Q325 — Vision versus commitment


Should everything we've agreed upon throughout this interview constitute the long-term vision for SPIEL, with individual capabilities becoming implementation commitments only when we deliberately schedule them?

➡️ **Yes.** I'd preserve every agreed decision while distinguishing between four states.

| State | Meaning |
|---|---|
| Envisioned | We agree that this belongs in SPIEL's future. |
| Planned | We've selected it for an upcoming milestone. |
| Experimental | An implementation exists and is being evaluated. |
| Supported | It's documented, tested and available for ordinary use. |

This would allow us to maintain an ambitious vision without creating an enormous immediate backlog.

---

### Q326 — A permanent project philosophy


Should SPIEL maintain a short set of foundational principles against which future design decisions are evaluated?

I'd propose the following.

1. Make creating games approachable.
2. Respect the author's creative freedom.
3. Make simple things simple and sophisticated things possible.
4. Let games pay only for what they use.
5. Move work to the development machine whenever practical.
6. Preserve readable, editable source.
7. Make behavior observable, explainable and reproducible.
8. Treat testing as a creative tool.
9. Remain useful without external services.
10. Respect the constraints and character of the target machine.
11. Learn from actual games.
12. Keep the framework independently usable.

➡️ **Yes.** I'd publish these prominently in the repository and revisit them when considering substantial architectural decisions.

---

### Q327 — The game comes first


Suppose we're working on our adventure and discover that implementing a particular puzzle requires either two hours of game-specific Lua or two weeks of work on a generalized SPIEL capability.

Should we ordinarily implement the game-specific solution first?

➡️ **Yes.** I'd get the puzzle working, learn from the implementation and decide afterward whether the underlying capability deserves to become part of SPIEL.

The framework should continually help us make games.

---

### Q328 — Evidence before generalization


Should we ordinarily look for a second independent use of a capability before promoting it into the shared framework?

Our two existing Spieler demonstrations are a good example. The Ride and The Station exercise similar runtime capabilities in different stories.

➡️ **Yes.** I'd use a second example as evidence that we understand the abstraction. Some foundational capabilities will justify themselves earlier, but I'd want us to demonstrate their generality somehow.

---

## Managing complexity

### Q329 — A small core


Should we establish a strong presumption against adding new language keywords when an existing language feature, library or vocabulary extension can accomplish the same thing?

For example, we could implement farming through ordinary SPIEL definitions without teaching the compiler the meaning of a tomato.

➡️ **Yes.** I'd require a clear explanation of why a proposed core language feature belongs there and which existing limitations it resolves.

---

### Q330 — Experimental features


Should SPIEL allow experimental language features to coexist with supported ones?

```spiel
enable experimental pathfinding
enable experimental procedural_story
```

➡️ **Yes.** This would allow us to investigate ambitious ideas without prematurely committing to their syntax or implementation. Experimental features should be identifiable in documentation and build reports.

---

### Q331 — Removing unsuccessful ideas


Should we explicitly permit ourselves to abandon or substantially redesign experimental capabilities when experience demonstrates that they aren't working?

➡️ **Yes.** I'd preserve the reasoning behind significant abandoned approaches so that future contributors understand what we tried and why we changed direction.

Even decisions from this interview should be open to reconsideration when we have better evidence.

---

### Q332 — Avoiding premature infrastructure


Should we deliberately postpone substantial infrastructure until its absence becomes a demonstrated obstacle?

Examples include:

- A centralized package registry.
- A comprehensive graphical IDE.
- A custom virtual machine.
- A native compiler rewrite.
- Multiple platform backends.
- A distributed Monkey Lives infrastructure.

➡️ **Yes.** I'd design interfaces that leave room for these possibilities while investing our immediate effort in capabilities that produce playable results.

---

## Documentation and transparency

### Q333 — Documentation as part of a feature


Should a feature ordinarily require documentation, an example and automated tests before we consider it supported?

➡️ **Yes.** I'd expect a language capability to include an explanation of what it does, a minimal working example, expected behavior, relevant limitations and regression coverage.

As the framework matures, many documentation examples could themselves become executable conformance tests.

---

### Q334 — Architecture decision records


Should SPIEL maintain a collection of short architecture decision records for consequential technical choices?

For example:

```text
decisions/
  0001-pico8-as-reference-target.md
  0002-independent-framework-repository.md
  0003-shared-intermediate-representation.md
  0004-deterministic-execution.md
```

➡️ **Yes.** I'd reserve these for decisions whose rationale might otherwise be difficult to recover. Each record would explain the circumstances, alternatives considered, chosen approach and consequences.

We wouldn't need 324 separate decision records.

---

### Q335 — Preserving this interview


Should we preserve the results of this entire interview as a permanent design document within the eventual SPIEL repository?

➡️ **Yes.** I'd organize the agreed decisions by subject, retain their numbering for traceability, and produce a shorter vision document alongside them.

I'd preserve the hypothetical examples as illustrations of intent, identifying which syntax has actually been implemented.

This conversation is effectively our original design workshop.

---

## Open-source development

### Q336 — Maintainer-led development


Should SPIEL initially operate as a maintainer-led open-source project, with you retaining final responsibility for its direction?

➡️ **Yes.** I'd welcome external contributions, proposals, libraries, documentation and target implementations while maintaining a clear project direction during its formative years.

Formal governance structures could develop if the contributor community grows.

---

### Q337 — A proposal process for significant changes


Should substantial language and architecture changes eventually go through a lightweight public proposal process?

For example, someone proposing an inheritance system, networking model or new language grammar could provide a written explanation, motivating examples and compatibility considerations.

➡️ **Yes.** I'd keep ordinary improvements straightforward while requiring larger decisions to demonstrate their benefits and acknowledge their trade-offs.

---

### Q338 — Contributions from AI agents


Should SPIEL explicitly welcome contributions developed with AI assistance, subject to the same quality expectations as other contributions?

➡️ **Yes.** I'd judge contributions on correctness, maintainability, originality, documentation and demonstrated behavior. Contributors should understand and take responsibility for what they submit.

Given how SPIEL itself is being conceived, this seems particularly appropriate.

---

### Q339 — No mandatory cloud dependency


Should SPIEL's official development infrastructure remain replaceable?

For example, GitHub could host our repository and releases, but the language, build process, package resolution and tests should remain usable independently of GitHub.

➡️ **Yes.** I'd favor ordinary files, open formats, reproducible commands and local development workflows. This aligns particularly well with the preservation goals we've already established.

---

## Measuring progress

### Q340 — Success measured through games


Should the project's principal measure of success be what people can actually create with SPIEL?

For example:

- Can somebody produce a small adventure in an afternoon?
- Can an existing game adopt one capability without changing its architecture?
- Can a generated game fit comfortably within PICO-8?
- Can somebody understand and modify a game they didn't originally write?
- Can Monkey Lives discover a meaningful defect?
- Can somebody make a second adventure without modifying Spieler?

➡️ **Yes.** I'd treat these as more meaningful measures than the number of supported directives, libraries or lines of compiler code.

---

### Q341 — Recreating existing Cartport games as benchmarks


Should the long-term effort to recreate existing Cartport games in SPIEL become an explicit research and benchmarking program?

We could measure several forms of adoption for each game.

| Level | Description |
|---|---|
| 0 | Original handwritten cartridge |
| 1 | SPIEL manages selected assets |
| 2 | SPIEL manages game content and configuration |
| 3 | SPIEL defines selected mechanics |
| 4 | SPIEL defines most gameplay behavior |
| 5 | Complete game expressed through SPIEL and reusable libraries |

For each level, we could compare token consumption, compressed size, CPU usage, behavior, readability and maintenance costs.

➡️ **Yes.** I'd preserve the original implementations as reference points and explore progressively deeper adoption. Reaching level 5 wouldn't automatically be the best outcome for every game.

---

### Q342 — Hill climbing SPIEL itself


Should SPIEL maintain its own collection of measurable optimization and capability hills?

Potential examples include:

- Maximum dialogue capacity within a cartridge.
- Number of simultaneously active actors.
- Runtime tokens required for a minimal adventure.
- Percentage of an existing game expressible through SPIEL.
- Size reduction achieved through optimization passes.
- Number of generated puzzles verified per second.
- Time required to rebuild a changed scene.

➡️ **Yes.** I'd adopt the same evidence-based approach we've been developing in Cartport. Every hill should have a meaningful measurement, a reproducible baseline and a way to protect improvements from regression.

---

## The original motivation

### Q343 — The flagship adventure


Should the untitled adventure about getting off the ride and helping the dragon experience it remain SPIEL's flagship game throughout development?

➡️ **Absolutely yes.**

It gives us a reason to develop almost everything we've discussed.

- A persistent world.
- Actors with competing obligations.
- Interruptible conversations.
- Recurring performances.
- Environmental puzzles.
- Multiple perspectives.
- Character motivations.
- Comedy and theatrical timing.
- Automated exploration.
- Creative resource management.

And most importantly, it's a game I would actually like to see completed.

---

### Q344 — A playable result at every milestone


Should we establish a principle that each substantial SPIEL development milestone must leave us with something playable, demonstrable or directly useful to a game author?

➡️ **Yes.** Even a milestone concerned primarily with compiler internals should demonstrate its benefit through a real program or measurable improvement.

That will help us resist the temptation to disappear into framework development indefinitely.

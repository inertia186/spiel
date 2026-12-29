# Round 9 — SPIEL as an independent open-source project

[Design record](README.md) · Q104–Q116 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

### Q104 — An independent repository


Should SPIEL become an independent public GitHub repository, with Cartport consuming it as an external dependency?

➡️ **Yes.** I'd recommend `inertia186/spiel`, assuming the name is available. SPIEL would have its own documentation, releases, examples, issue tracker and development lifecycle.

Cartport would become its first substantial consumer.

---

### Q105 — The identity of the project


Should **SPIEL** be the name of the entire project, with Spieler remaining the name of its adventure engine?

I envision a conceptual structure something like this.

```text
SPIEL
├── Language
├── Compiler
├── Standard library
├── Engines
│   └── Spieler
├── Generators
├── Monkey Lives
├── Development tools
└── Examples
```

➡️ **Yes.** SPIEL is broad enough to encompass everything we've discussed. Spieler retains its particular association with storytelling and the ride attraction that inspired it.

---

### Q106 — One repository for the framework


Should the language, compiler, Spieler, standard library and Monkey Lives all live together in the same repository?

➡️ **Yes.** I'd start with a single repository containing independently usable components. They can evolve together, share tests and follow a common release process.

We can separate individual components later if there is a compelling reason.

---

### Q107 — Open-source licensing


Should SPIEL use a permissive open-source license that allows people to create, distribute and sell their own games without requiring them to publish their game's source code?

➡️ **Yes.** I'd recommend exploring the MIT License as our starting point, with clear documentation covering the runtime code included in generated cartridges and the ownership of author-created content.

I'd want the framework to be equally welcoming to hobbyists, educators and commercial game developers.

---

### Q108 — Ownership of the example games


Should The Ride and The Station become official SPIEL example projects maintained in the SPIEL repository?

➡️ **Yes.** They're demonstrations of framework capabilities and useful regression fixtures.

I'd divide ownership along these lines.

| SPIEL repository | Cartport repository |
|---|---|
| The Ride demonstration | The complete untitled ride adventure |
| The Station demonstration | Feynjong |
| Minimal example projects | Oscillarium |
| Language tutorials | Oubliette |
| Framework regression fixtures | Pixel's Progress |
| Engine implementations | Aggreculture and other original games |

Cartport could continue hosting playable versions of the official SPIEL examples.

---

### Q109 — Game-specific extensions


Should the framework allow a game to supply its own compiler extensions, generators, runtime modules and testing capabilities without modifying the SPIEL repository?

For example, Feynjong currently has a specialized packer that understands particle tiles. Oscillarium has another that understands waveform exhibits.

➡️ **Yes.** Those particular packers should ordinarily remain in Cartport. SPIEL should provide the public interfaces that allow them to work.

A genuinely reusable extension could eventually graduate into SPIEL's standard library.

---

### Q110 — Versioned dependencies


Should each game be able to declare the particular version of SPIEL it was built with?

Hypothetically:

```spiel
project oscillarium
  requires spiel "0.3.0"
  target pico8

  import waves
  import exhibits
```

➡️ **Yes.** A game written five years ago should remain buildable even if SPIEL has evolved considerably. Cartport should be able to upgrade one game without immediately upgrading every other game.

---

### Q111 — How Cartport consumes SPIEL


Should we favor an explicitly versioned dependency over periodically copying SPIEL's source files into Cartport?

Potential approaches include:

| Approach | Advantage |
|---|---|
| Git submodule | Explicit commit and accessible source |
| Git subtree | Self-contained checkout |
| Versioned package | Conventional installation and upgrades |
| Downloadable executable | Simple author experience |
| Project-local tool installation | Different versions for different projects |

➡️ **Yes.** My initial preference would be a versioned installation with support for a local development checkout. That would let us work on SPIEL and Cartport side by side while keeping ordinary game builds reproducible.

I'd defer the precise distribution mechanism until we've decided what the compiler itself should become.

---

### Q112 — Standalone cartridges


Should a cartridge produced by SPIEL be completely independent of SPIEL once built?

In other words, someone downloading a finished game should need only the appropriate game platform. They shouldn't have to install SPIEL, Spieler, Python or any other development tools.

➡️ **Absolutely yes.** All required runtime capabilities should be embedded in the resulting cartridge or its declared companion cartridges. The framework should remain a development dependency.

---

### Q113 — Platform independence


Given your ScummVM observation, should SPIEL formally recognize the distinction between an **engine** and a **target platform**?

For example:

| | PICO-8 | Picotron | Browser |
|---|---|---|---|
| Spieler adventure engine | Supported first | Future | Future |
| Puzzle engine | Future | Future | Future |
| Platforming engine | Future | Future | Future |
| Custom game engine | Supported where implemented | Future | Future |

➡️ **Yes.** A game engine describes how a game behaves. A target platform determines how that behavior is implemented and delivered. I'd establish that architectural distinction now while concentrating our actual development on PICO-8.

---

### Q114 — Compatibility with existing adventure formats


Should we explicitly limit the initial project to running original SPIEL projects, leaving compatibility with existing SCUMM, Inform, Z-machine and other adventure formats outside our immediate scope?

➡️ **Yes.** I'd borrow ideas from those systems while establishing our own language and execution model. Importers and additional interpreters could be separate future projects if we discover a compelling use for them.

---

### Q115 — An openly documented specification


Should the SPIEL language and its execution semantics be documented independently of our particular compiler implementation?

In theory, somebody else could write a SPIEL compiler in Rust, C#, JavaScript or another language using our specification.

➡️ **Yes.** I'd publish a versioned language specification, examples and conformance tests. Our implementation would be the reference implementation, and Monkey Lives could eventually help verify that different implementations produce equivalent behavior.

---

### Q116 — A project people can learn from


Should we explicitly design SPIEL as an educational tool as well as a production game-creation framework?

Imagine a newcomer working through a progression like this.

1. Display a character.
2. Make the character speak.
3. Create a room.
4. Add an interactive object.
5. Introduce a puzzle.
6. Give an actor a routine.
7. Generate a location.
8. Write an automated playthrough.
9. Build and distribute a finished cartridge.

➡️ **Yes.** Inform's approachable authoring philosophy is particularly relevant here. I'd want someone to experience the satisfaction of making a small working game before they need to understand the more sophisticated capabilities we've discussed.

---

## One observation about our ambitions

The more we discuss this, the more I think PICO-8's limitations could become one of SPIEL's most distinctive advantages.

Inform demonstrates how expressive an interactive-fiction language can be. SCUMM demonstrates how effectively an interpreter can stage a graphical adventure.

**SPIEL could explore how much of that expressiveness we can retain when the finished game has to fit inside a fantasy console cartridge.**

That's an interesting open-source project in its own right.

I'll keep the repository separation as a design decision during our interview. We haven't authorized creating or moving anything yet.

# Round 22 — Establishing SPIEL as an independent project

[Design record](README.md) · Q345–Q364 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## The repository

### Q345 — Repository identity


Should we establish the project under the following identity?

| Property | Proposed value |
|---|---|
| Project | SPIEL |
| Full name | Scripted PICO-8 Interactive Event Language |
| GitHub | `inertia186/spiel` |
| Visibility | Public |
| License | MIT |
| Default branch | `main` |
| Adventure engine | Spieler |
| Development environment | Backstage |
| Testing framework | Monkey Lives |

➡️ **Yes.** I'd retain the original expansion of SPIEL even as additional platforms become available. It acknowledges the project's origins.

---

### Q346 — Local development location


Should SPIEL live alongside Cartport in your existing PICO-8 projects directory?

```text
~/Projects/pico-8/
├── cartport/
└── spiel/
```

➡️ **Yes.** This would make working on the framework and its first consumer straightforward. Neither repository should require the other to exist at that particular location.

---

### Q347 — Preserving Git history


Should we preserve the relevant development history when extracting SPIEL from Cartport?

The existing implementation has three particularly relevant commits covering the original framework, Oscillarium integration and Spieler Monkey Lives.

➡️ **Yes.** I'd preserve the framework's relevant history through a filtered extraction where practical, excluding unrelated Cartport content. Cartport would retain its original history as well.

---

### Q348 — Initial repository organization


Should we begin with a relatively straightforward repository structure?

```text
spiel/
├── README.md
├── LICENSE
├── VISION.md
├── ROADMAP.md
├── CONTRIBUTING.md
├── pyproject.toml
│
├── docs/
│   ├── language/
│   ├── compiler/
│   ├── engines/
│   ├── testing/
│   ├── decisions/
│   └── design/
│
├── src/
│   └── spiel/
│
├── runtime/
│   └── pico8/
│       └── spieler/
│
├── examples/
│   ├── ride/
│   └── station/
│
└── tests/
```

➡️ **Yes.** I'd begin with directories that have an actual purpose in the current implementation. Additional engines, backends, libraries and Backstage can acquire their own locations as development warrants.

---

## Migrating existing functionality

### Q349 — An extraction milestone


Should the first milestone concentrate exclusively on extracting, packaging and documenting what already works?

➡️ **Yes.** I'd resist the temptation to redesign the grammar, rewrite the compiler or introduce bytecode during the migration.

The first demonstration of success should be that SPIEL can stand on its own and still produce the games it produces today.

---

### Q350 — Dividing responsibility between repositories


Should we establish the following ownership boundary?

| SPIEL | Cartport |
|---|---|
| Generic table packer | Feynjong deal definitions and packer |
| Scene compiler | Oscillarium exhibit definitions and packer |
| Spieler runtime | Game-specific Lua |
| Spieler Monkey Lives | Game-specific monkeys |
| The Ride demonstration | Complete ride adventure |
| The Station demonstration | Other original games |
| Framework documentation | Game specifications |
| Framework regression tests | Game integration tests |
| Example source assets | Published browser exports |

➡️ **Yes.** I'd ensure the SPIEL repository can run its own tests using self-contained examples. Cartport would retain the tests proving that SPIEL works against its actual games, including all 26 Feynjong deals.

---

### Q351 — Existing demonstration compatibility


Should we require both existing Spieler demonstrations to compile into byte-for-byte identical cartridges immediately after extraction?

➡️ **Yes.** We have two functioning examples and known cartridge fingerprints. This gives us an unusually strong migration check. I'd also preserve their current controls, artwork, Monkey Lives recordings where compatible, and the announcer's prestigious position in the rafters.

---

### Q352 — Cartport's SPIEL area


Should Cartport retain its existing SPIEL section after the framework moves into its own repository?

➡️ **Yes.** I'd make it a showcase for the independent project, retaining the playable demonstrations, downloadable cartridges and readable source examples.

The documentation links would lead to the new repository. Cartport should continue hosting its published examples even when SPIEL's development tools aren't installed.

---

## Distribution and integration

### Q353 — An installable Python package


Should the first independent version of SPIEL be distributed as an installable Python package with a `spiel` command?

For example:

```sh
spiel --version
spiel build
spiel check
spiel run
spiel test
```

➡️ **Yes.** I'd use standard Python packaging and expose a public programming interface for Cartport's specialized packers.

We can initially distribute through GitHub without immediately claiming or publishing a package on PyPI.

---

### Q354 — How Cartport initially obtains SPIEL


Should Cartport initially reference a specific SPIEL Git release or commit through its Python dependency configuration?

For ordinary development, it would install a known version. For working on both repositories simultaneously, we could use an editable installation.

```sh
python3 -m pip install -e ../spiel
```

➡️ **Yes.** I prefer this approach over introducing a Git submodule at this stage. It would allow us to develop both projects together while keeping the ordinary Cartport build reproducible.

---

### Q355 — Preserving existing workflows


Should Cartport's familiar Makefile commands continue working after integration?

```sh
make run CART=spieler
make run CART=spieler-station
make spieler-lives
make pack-oscillarium CART=oscillarium
make export-html CART=oscillarium
```

➡️ **Yes.** I'd preserve these interfaces and change their underlying implementation to use the installed framework.

The existing static website publishing process should also remain independent of native PICO-8 execution.

---

### Q356 — Independent continuous integration


Should SPIEL establish its own automated checks from the first public release?

I'd initially divide them into two categories.

**Portable checks**

- Compiler and parser tests.
- Invalid source diagnostics.
- Deterministic generation.
- Example cartridge assembly.
- Resource checks where available.
- Packaging and installation.
- Documentation examples.

**Native PICO-8 checks**

- Actual cartridge execution.
- Spieler gameplay regressions.
- Monkey Lives recording and replay.
- Target-specific behavior.
- Native cartridge budget verification.

➡️ **Yes.** I'd run portable checks through ordinary GitHub Actions. Native checks could initially run on a development machine with PICO-8 installed, with their results clearly distinguished from hosted CI.

---

## The first release

### Q357 — Version numbering


Should the first independent release of SPIEL be **v0.1.0**?

➡️ **Yes.** It acknowledges that we already have useful functionality while leaving room for substantial language and architectural changes before declaring a stable public interface.

---

### Q358 — Release acceptance criteria


Should the following constitute our definition of a successful v0.1.0?

- SPIEL installs independently of Cartport.
- The `spiel` command works.
- Both existing demonstrations compile successfully.
- Both demonstrations retain their original behavior.
- Monkey Lives works independently.
- Cartport successfully consumes the external framework.
- Feynjong's 26 deals rebuild identically.
- Oscillarium's wave and exhibit tables rebuild identically.
- The Cartport website continues to build.
- The language and existing capabilities are documented.
- The long-term vision and interview decisions are preserved.
- A newcomer can follow a getting-started tutorial.

➡️ **Yes.** I'd consider that a meaningful release, even without introducing another language directive.

---

### Q359 — The first original SPIEL tutorial


Should v0.1.0 include a third, deliberately minimal example that teaches somebody how to create their first SPIEL game?

Something like:

```text
A room.
A lamp.
A door.
A key.
A reason to use them.
```

The Ride and The Station already demonstrate interesting engine behavior. This example would exist specifically to make the first ten minutes of using SPIEL approachable.

➡️ **Yes.** I'd use existing functionality wherever possible, with accompanying instructions explaining every line.

---

## What comes after extraction?

### Q360 — The next development milestone


Should v0.2.0 concentrate on making SPIEL more expressive for authors while advancing the original adventure?

My suggested priorities would be:

- Named properties and richer world state.
- Reusable action definitions.
- More natural language constructs.
- Direct character movement.
- Interaction points and proximity.
- Basic navigation.
- Intent-based Monkey Lives.
- A more developed version of the kitchen and riverbank sequence.

➡️ **Yes.** I'd treat these as candidates to prioritize through actual gameplay experiments. The objective would be to take our original adventure from an engine demonstration toward a convincing playable experience.

---

### Q361 — Maintaining two development tracks


Should SPIEL maintain two complementary development tracks?

**The adventure track**

Develop Spieler through the flagship adventure, expanding its capabilities through actual storytelling and gameplay requirements.

**The framework track**

Explore lighter and more extensive SPIEL adoption through existing Cartport games, including procedural generation, asset compilation and automated testing.

➡️ **Yes.** This would help us avoid accidentally designing a framework that only works for adventure games or a generic game framework that never quite delivers a compelling adventure.

---

### Q362 — Backstage's first incarnation


Should Backstage initially exist as a collection of command-line inspection and debugging capabilities before becoming a graphical application?

For example:

```sh
spiel inspect
spiel budget
spiel explain
spiel replay
spiel coverage
```

➡️ **Yes.** This would give us useful Backstage functionality early and allow the eventual graphical environment to build on proven interfaces.

We could identify those tools collectively as Backstage from the beginning.

---

### Q363 — Establishing a first roadmap


Should we publish an initial roadmap organized around capabilities and demonstrated outcomes, without committing to calendar dates?

| Milestone | Primary objective |
|---|---|
| v0.1 | Independent framework and successful Cartport integration |
| v0.2 | Expressive adventures and physical interaction |
| v0.3 | Reusable vocabulary, properties and libraries |
| v0.4 | Generation and asset compilation |
| v0.5 | Expanded Monkey Lives and Backstage |
| Future | Additional targets, advanced simulation and authoring tools |
| v1.0 | A stable, documented and independently usable game creation framework |

➡️ **Yes.** I'd treat everything beyond the immediate milestone as provisional. We should be free to reorder development when actual games reveal better priorities.

---

### Q364 — The definition of SPIEL 1.0


Should the eventual 1.0 release be defined by the maturity and completeness of a coherent set of capabilities, without requiring implementation of every idea discussed during this interview?

➡️ **Absolutely yes.** I'd want SPIEL 1.0 to be something an independent author can confidently adopt, learn, build upon and use to release an original game.

Completing every long-term ambition we've discussed isn't a prerequisite for achieving that.

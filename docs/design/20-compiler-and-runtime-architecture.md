# Round 20 — Compiler and runtime architecture

[Design record](README.md) · Q305–Q324 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Implementation language

### Q305 — The compiler's implementation language


Should we continue developing the compiler in Python for the foreseeable future?

There are several reasonable candidates.

| Language | Advantages for SPIEL |
|---|---|
| Python | Existing implementation, rapid experimentation, extensive tooling |
| Rust | Standalone executables, performance, strong type system |
| C# | Excellent tooling, compiler infrastructure, cross-platform development |
| TypeScript | Browser integration and development tools |
| Lua | Familiarity for PICO-8 developers and runtime integration |

➡️ **Yes, initially.** I'd continue with Python while we're discovering the language and architecture. We already have working code and considerable freedom to experiment.

I'd keep the language specification independent of Python and revisit the implementation language when we have concrete performance, distribution or maintenance requirements.

---

### Q306 — A separate runtime implementation language


Should each target's runtime be implemented using whatever language is most appropriate for that target?

For example:

| Target | Possible implementation |
|---|---|
| PICO-8 | PICO-8 Lua |
| Picotron | Picotron Lua |
| Backstage reference runtime | Python initially |
| Browser | JavaScript or WebAssembly |
| Desktop | An appropriate native runtime |

➡️ **Yes.** I'd establish common execution semantics and conformance tests while allowing each implementation to take advantage of its environment.

---

### Q307 — A deliberately small dependency footprint


Should the core compiler remain usable with as few external dependencies as practical?

➡️ **Yes.** I'd favor standard-library functionality where it meets our needs. More substantial dependencies for artwork conversion, graphical editing, optimization and AI integrations could remain optional.

Somebody compiling a small text adventure shouldn't need to install an entire multimedia development environment.

---

## The compiler pipeline

### Q308 — A staged compiler


Should SPIEL evolve into a compiler with clearly separated stages?

I envision something like this:

```text
          SPIEL source files
                  |
          Lexical analysis
                  |
               Parsing
                  |
          Syntax representation
                  |
       Vocabulary and name resolution
                  |
          Semantic validation
                  |
       Intermediate representation
                  |
       Generation and optimization
                  |
       Target-specific compilation
                  |
          Cartridge assembly
                  |
          Validation report
```

➡️ **Yes.** I'd separate responsibilities so that the language, optimizations, target implementations and development tools can evolve independently.

We can introduce those boundaries incrementally as the prototype grows.

---

### Q309 — A common intermediate representation


Should the compiler translate SPIEL into a common intermediate representation, or IR, before producing target-specific output?

For example, these two statements:

```spiel
give the lantern to the dragon
```

```spiel
give lantern to dragon
```

Might both become something conceptually equivalent to:

```text
TRANSFER
  entity: lantern
  destination: dragon
```

The PICO-8 backend could then choose a compact instruction, while Backstage could retain detailed information about the transfer.

➡️ **Yes.** I think this is one of our most consequential architectural decisions. A common IR would allow different targets, debugging tools, optimizers and validators to share an understanding of the same program.

---

### Q310 — Preserving meaning throughout compilation


Should the compiler preserve the relationship between generated instructions and the original source, even after optimization?

For example, a single SPIEL statement might expand into several library operations, which are subsequently optimized into one Lua expression.

➡️ **Yes.** I'd retain development-time mappings that allow Backstage to trace the generated result back through those transformations. These mappings generally wouldn't need to occupy cartridge space.

---

### Q311 — A formal grammar


Should SPIEL have a published, machine-readable grammar describing its fundamental syntax?

For example, using a notation such as EBNF:

```text
condition = "if" expression block
          | "unless" expression block ;

action    = verb arguments ;
```

➡️ **Yes.** I'd document the core grammar formally while allowing declared vocabulary to extend the available sentence patterns. The compiler, formatter and editor should agree about what constitutes valid source.

---

### Q312 — Static type checking


Should SPIEL have a type system that catches invalid operations before a game runs?

For example:

```spiel
give kitchen to dragon
```

The compiler might respond:

```text
The kitchen is a room.
The action "give" requires a transferable object.

Did you intend to give the dragon
something located in the kitchen?
```

➡️ **Yes.** I'd favor type inference and meaningful game-oriented types. Authors shouldn't need to write conventional type declarations for every value, but the compiler should use everything it knows to identify mistakes.

The type system should also allow an author to create a game in which transferring ownership of a room is perfectly legitimate.

---

## The execution model

### Q313 — Compact bytecode


Should Spieler eventually use a compact instruction encoding rather than the Lua tables currently used by our prototypes?

A hypothetical sequence:

```spiel
give ticket to player
say porter "Here you are."
open gate
```

Could become a compact series of operation codes and resource identifiers.

➡️ **Yes, where measurements justify it.** The current tables are excellent for understanding and debugging the prototype. I'd introduce compact bytecode when we can demonstrate a worthwhile reduction in cartridge cost without unacceptable execution overhead.

---

### Q314 — Mixing compiled and interpreted execution


Should a single game be able to use interpreted instructions for some operations and generated native code for others?

For instance:

- Dialogue might use compact bytecode.
- Character movement might use shared runtime functions.
- Collision detection might become specialized Lua.
- Puzzle definitions might become packed data.
- Fixed scenery might become sprite or map data.

➡️ **Yes.** I'd avoid forcing every feature through a universal interpreter. Different kinds of content have different performance and storage characteristics.

---

### Q315 — Specializing the runtime


Should the compiler be able to generate specialized versions of runtime operations based on what it knows about a particular game?

Suppose a game has exactly four collectible items. Its inventory could potentially be represented by four bits instead of a general-purpose collection.

Similarly, a game containing only one controllable actor might not need a general-purpose player management system.

➡️ **Yes.** I'd allow the compiler to specialize data structures and operations whenever it can preserve their defined behavior. Backstage should be able to explain those decisions.

---

### Q316 — An independent reference interpreter


Should the project maintain a deliberately straightforward implementation of SPIEL's execution semantics, even if it is substantially slower and larger than the optimized cartridge runtime?

➡️ **Yes.** I'd use a reference interpreter as an executable description of the language. When the optimized PICO-8 runtime behaves differently, we would have a separate implementation against which to investigate the discrepancy.

We would still need independent conformance tests because both implementations could misunderstand the specification.

---

## Optimization and resource management

### Q317 — Optimization passes


Should compiler optimizations be individually identifiable and configurable?

Examples might include:

```text
constant folding
unused entity elimination
unreachable instruction elimination
duplicate dialogue consolidation
inventory specialization
sprite deduplication
animation table compression
```

➡️ **Yes.** I'd want the ability to disable an individual optimization when investigating a problem and measure its impact independently.

---

### Q318 — Searching for the best compilation


Should SPIEL optionally try several valid compilation strategies and select the best result for a particular resource budget?

For example:

```text
Strategy A
  7,940 tokens
  14,100 compressed bytes

Strategy B
  7,520 tokens
  14,800 compressed bytes

Strategy C
  7,810 tokens
  13,900 compressed bytes
```

➡️ **Yes.** This could become an especially interesting use of the development machine's resources. Authors could request a quick development build or spend considerably longer searching for an efficient release build.

The familiar hill-climbing methodology could apply to the compiler itself.

---

### Q319 — Memory allocation


Should the precompiler maintain an explicit model of the target machine's available memory and resource regions?

For PICO-8, this could include sprite data, map data, sound data, shared regions, available general-purpose storage and any memory reserved by the game.

➡️ **Yes.** The compiler should understand resource ownership, detect overlapping allocations and explain the consequences of choosing one storage strategy over another.

This would become particularly important when packing bytecode or dialogue into otherwise unused cartridge regions.

---

### Q320 — Resource lifetimes


Should the compiler understand that different assets and resources may be needed at different times?

For instance, the artwork for the opening sequence might never be needed again after the player leaves the boat. Later scenes might reuse some of that working memory.

➡️ **Yes.** I'd explore lifetime-aware allocation, temporary working regions and resource overlays where supported. SPIEL should only reuse a region when it can establish that the previous contents are no longer needed or can be restored.

---

## Maintaining the language

### Q321 — A versioned language


Should every SPIEL project be able to declare which version of the language it uses independently of the installed compiler version?

```spiel
language spiel 1.0

game "The Unexpected Exit"
  target pico8
```

➡️ **Yes.** A newer compiler could continue accepting older language versions while providing migration tools and compatibility warnings.

---

### Q322 — A distinction between the language and its libraries


Should we deliberately keep the fundamental language relatively small, implementing as many higher-level concepts as practical through libraries?

Consider these categories.

| Core language | Library capabilities |
|---|---|
| Definitions | Inventory |
| Conditions | Dialogue |
| Expressions | Navigation |
| Types | Agriculture |
| Events | Weather |
| Actions | Combat |
| Relationships | Puzzle solving |
| Modules | Character routines |

➡️ **Yes.** I'd prefer to demonstrate that a feature cannot reasonably be expressed through existing language mechanisms before expanding the core grammar.

This could help prevent SPIEL from becoming an enormous collection of unrelated special cases.

---

### Q323 — A compiler accessible as a library


Should other applications be able to invoke SPIEL's compiler directly through a documented programming interface?

For example, Backstage, Cartport, an editor extension or a third-party tool might want to compile a scene, inspect a definition or retrieve diagnostics without launching a separate command-line process.

➡️ **Yes.** I'd make the compiler available through a reusable library, with the command-line interface, Backstage and MCP integration acting as consumers.

---

### Q324 — A conformance test suite


Should SPIEL maintain a collection of small programs that establish the expected behavior of every language feature?

For example:

```spiel
test transferring_an_object
  create lantern
  give lantern to dragon

  expect dragon has lantern
  expect lantern has one owner
```

The same test could be executed against every compatible runtime.

➡️ **Yes.** I'd consider the conformance suite part of the language specification. Third-party implementations could use it to establish compatibility, and our own compiler could use it to detect regressions.

---

## A proposed architectural relationship

If we agree on these decisions, the conceptual relationship between our components becomes clearer.

```text
                 Authors and agents
                         |
           +-------------+-------------+
           |             |             |
       Backstage        CLI           MCP
           |             |             |
           +-------------+-------------+
                         |
                   SPIEL compiler
                         |
              Shared program model
                         |
        +----------------+----------------+
        |                |                |
    Analysis        Optimization      Generation
        |                |                |
        +----------------+----------------+
                         |
              Target implementations
                         |
        +----------------+----------------+
        |                |                |
      PICO-8         Backstage        Future targets
        |                |                |
        +----------------+----------------+
                         |
                    Monkey Lives
```

Spieler would supply adventure-specific semantics, runtime capabilities and libraries within this architecture. Other engines could eventually occupy the same position.

What I particularly like about this arrangement is that **Backstage, Monkey Lives and the compiler would all understand the same game**. We wouldn't need to independently teach three different systems what a dragon is, what it owns, where it can go or why it refuses to board the boat.

---

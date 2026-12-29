# Round 10 — The SPIEL language

[Design record](README.md) · Q117–Q133 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

We've been using hypothetical syntax throughout this interview. Some examples resemble conventional programming languages. Others are beginning to look rather like Inform.

It's time to decide how far we want to take that.

## Grammar and readability

### Q117 — Natural language versus concise instructions


Consider three ways of expressing the same idea.

**A — Our current SPIEL style**

```spiel
object window sprite 16
  frame open 17

on open window
  show window open
```

**B — A more descriptive style**

```spiel
object window
  appearance closed
  can be opened

when player opens window
  change window to open
```

**C — An Inform-inspired style**

```spiel
The window is an openable object.
The window is initially closed.

When the player opens the window:
  The window becomes open.
```

Should we pursue something closest to **B**, with some of the readability of C?

➡️ **Yes.** I'd favor a concise, readable language with a predictable grammar. It should be comfortable to write by hand, easy to teach, straightforward to parse and pleasant to read.

---

### Q118 — Optional English connective words


Should SPIEL accept equivalent instructions with or without certain English articles and connective words?

```spiel
give lantern to dragon
```

```spiel
give the lantern to the dragon
```

```spiel
move knight to bridge
```

```spiel
move the knight to the bridge
```

➡️ **Yes.** I'd allow a carefully defined set of optional words wherever they improve readability without introducing ambiguity. Both forms would compile to identical instructions.

---

### Q119 — Indentation


Should SPIEL continue using indentation to establish the structure of a program?

```spiel
when player opens cupboard
  if cupboard is empty
    say player "Nothing."
  otherwise
    reveal contents
```

➡️ **Yes.** I'd retain indentation-based blocks and avoid requiring braces, closing keywords or punctuation at the end of every instruction. We've already implemented this successfully in our prototype.

---

### Q120 — Capitalization


Should SPIEL be case-insensitive for its vocabulary and entity references while preserving capitalization in displayed text?

For example:

```spiel
When the player opens the Window
  Say Dragon "Good morning!"
```

➡️ **Yes.** I'd allow authors to capitalize instructions naturally. `Dragon`, `dragon` and `DRAGON` would ordinarily identify the same entity. Quoted text would retain its original spelling and capitalization, subject to the capabilities of the target font.

---

### Q121 — Meaningful names containing spaces


Should authors be able to name things naturally without requiring underscores?

```spiel
object brass lantern
object royal theatre ticket
actor elderly gentleman
room upstairs kitchen

give brass lantern to elderly gentleman
```

➡️ **Yes.** I'd support multiword names, resolved against declared entities and the grammar of the instruction. When a sentence has more than one possible interpretation, the compiler should explain the ambiguity and offer a way to disambiguate it.

---

## Vocabulary and meaning

### Q122 — Synonyms


Should authors be able to declare that multiple words or phrases refer to the same concept?

```spiel
actor dragon
  also called Ferdinand
  also called fire breather
  also called old fellow
```

```spiel
verb take
  also called pick up
  also called collect
  also called acquire
```

➡️ **Yes.** I'd treat synonyms as an authoring convenience that can also be exposed through an optional text-based player interface. Games with no text parser would incur no runtime cost for author-only synonyms.

---

### Q123 — Pronouns and implied subjects


Should SPIEL understand contextual references such as `it`, `him`, `her`, `them`, `self` and `here` when their meaning is unambiguous?

```spiel
when player examines lantern
  if it is lit
    extinguish it
  otherwise
    light it
```

➡️ **Yes, conservatively.** I'd support references whose meaning can be established through the surrounding grammatical structure. If the compiler cannot determine which object the author meant, it should ask for an explicit name through a diagnostic.

---

### Q124 — Author-defined sentence patterns


Should authors be able to define entirely new instruction patterns?

For example, a farming game's author might define:

```spiel
define irrigate (field) using (water source)
  transfer water from water source to field
  increase moisture of field by 10
```

Then use it elsewhere:

```spiel
irrigate north field using river
```

➡️ **Yes.** This is how I'd implement our earlier decision to let authors teach SPIEL new vocabulary. The parameters should have declared meanings and types, allowing the compiler to detect mistakes and provide useful suggestions.

---

### Q125 — A dictionary for each game


Should SPIEL maintain a project-specific dictionary of recognized nouns, verbs, properties, relationships and expressions?

Imagine being able to ask the development tools:

```text
What can I do with a lantern?
```

And receive:

```text
Lantern

Properties
  brightness
  fuel
  lit

Available actions
  take
  drop
  light
  extinguish
  refill
  examine

Defined in
  objects/lantern.spiel
```

➡️ **Yes.** This dictionary could support documentation, editor completion, error messages, debugging and Monkey Lives. Most of it would exist exclusively on the development machine.

---

## How much programming should SPIEL expose?

### Q126 — Variables and arithmetic


Should SPIEL support conventional mathematical expressions alongside readable instructions?

```spiel
set damage to strength * 2 + bonus
set distance to speed * elapsed
increase score by 100
decrease lantern fuel by 1
```

➡️ **Yes.** I'd make ordinary arithmetic available without forcing authors to express every calculation in English. Mathematics already has a concise and familiar vocabulary.

---

### Q127 — Collections and iteration


Should authors be able to operate on groups of entities without individually naming each one?

```spiel
for each lantern in village
  light it
```

```spiel
for each actor in kitchen
  if actor is frightened
    move actor to nearest exit
```

```spiel
choose random unsolved puzzle
```

➡️ **Yes.** I'd make collections, filtering and iteration fundamental capabilities. The precompiler could expand known collections during the build or generate runtime iteration where their membership changes.

---

### Q128 — Questions as expressions


Should SPIEL allow authors to ask questions about their world using readable expressions?

```spiel
if dragon can see player
  wave at player

if every lantern in village is lit
  begin festival

if no passenger is aboard boat
  stop boat

if number of remaining tiles is 0
  complete deal
```

➡️ **Yes.** I'd support queries as a central part of the language, including `every`, `any`, `none`, `nearest`, `farthest`, `first`, `last` and `number of`.

This could become one of SPIEL's most useful capabilities across genres.

---

### Q129 — Reusable definitions that return answers


Should authors be able to define their own questions?

```spiel
define whether dragon is free
  answer dragon is off duty
    and knight is present
    and substitute is ready
```

Then elsewhere:

```spiel
if dragon is free
  invite dragon aboard boat
```

➡️ **Yes.** I'd support reusable questions alongside reusable actions. Questions should ordinarily inspect the world without changing it, making them safe for conditions, validation and automated testing.

---

### Q130 — Recursion and unrestricted loops


Should SPIEL allow potentially unbounded operations, such as recursive definitions and loops that continue until a condition is satisfied?

```spiel
while enemies remain
  spawn reinforcement
```

➡️ **I'd recommend allowing them under controlled conditions.** Build-time programs could support more extensive computation. Runtime programs should have safeguards against accidentally consuming an entire frame, exhausting memory or freezing the cartridge.

---

## Language consistency

### Q131 — One language for authoring and testing


Should the same SPIEL vocabulary be usable across game definitions, procedural generators, automated testing and debugging?

For example, the expression:

```spiel
dragon is free
```

Could appear in a story:

```spiel
if dragon is free
  begin final performance
```

A generator:

```spiel
require dragon is free before sunset
```

A test:

```spiel
expect dragon is free
```

Or a debugger:

```spiel
inspect whether dragon is free
```

➡️ **Yes.** I'd make a shared understanding of the game's vocabulary one of the foundations of SPIEL. Authors should only need to define what it means for the dragon to be free once.

---

### Q132 — A canonical representation


Should SPIEL provide an automatic formatter that can convert any valid source file into a consistent, conventional style?

➡️ **Yes.** Authors could write with their preferred capitalization and optional vocabulary, while projects could adopt a consistent formatting convention. The formatter should preserve comments and meaning.

---

### Q133 — Compiler assistance


Should SPIEL's compiler actively help authors discover how to express something when they write an invalid instruction?

For example:

```text
kitchen.spiel, line 23

  illuminate the lantern

I don't know the action "illuminate".

The lantern supports these actions:
  light
  extinguish
  refill

Did you mean:

  light the lantern
```

➡️ **Yes.** I'd consider the quality of compiler diagnostics just as important as the readability of the language. The compiler should use its understanding of the project's vocabulary to teach the author how to correct a mistake.

---

One thing I find especially compelling about **Q124, Q125, Q129 and Q131** is the possibility that each game gradually develops its own specialized language.

A farming game teaches SPIEL about agriculture. Feynjong teaches it about particle interactions. Our adventure teaches it about the obligations of a dragon employed by an amusement park.

And those specialized vocabularies could eventually be packaged, shared and imported by other authors.

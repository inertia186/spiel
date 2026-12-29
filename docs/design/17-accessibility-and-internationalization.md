# Round 17 — Accessibility and internationalization

[Design record](README.md) · Q245–Q264 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

One of the advantages of designing a framework ourselves is that we can make certain accommodations available to every game from the beginning.

## Controls and interaction

### Q245 — Remappable controls


Should SPIEL provide a standard facility for remapping controls wherever the target platform permits it?

➡️ **Yes.** Games should define meaningful actions such as `jump`, `examine`, `confirm` and `cancel`. Players could assign those actions to their preferred controls, and on-screen instructions should reflect the current assignments.

---

### Q246 — Alternative input methods


Should SPIEL support alternative ways of performing actions that ordinarily require precise or sustained physical input?

For example:

- Toggle instead of hold.
- Sequential presses instead of simultaneous buttons.
- Automatic repetition instead of rapid tapping.
- Adjustable input buffering.
- Single-button menu navigation.

➡️ **Yes.** I'd make these reusable input capabilities that authors can enable and configure. Our experience with rapid input in Feynjong already demonstrates how much the interpretation of a button press matters.

---

### Q247 — Adjustable timing


Should players be able to adjust the speed of certain game mechanics independently?

```spiel
accessibility
  dialogue speed adjustable
  reaction time adjustable
  menu timeout optional
  simulation speed adjustable
```

➡️ **Yes.** Authors should be able to identify which timing constraints are essential to their game's design and which can safely be relaxed.

---

## Visual accessibility

### Q248 — Information beyond color


Should SPIEL encourage authors to avoid communicating essential information exclusively through color?

Oscillarium, for example, uses different colors to distinguish waveforms. It could also distinguish them through line patterns, symbols or labels.

➡️ **Yes.** I'd eventually provide validation tools that identify potentially ambiguous color combinations and help authors supply alternate representations.

---

### Q249 — Alternative palettes


Should games be able to supply several accessibility-oriented palettes through the same palette system we established earlier?

```spiel
palette standard
palette high_contrast
palette colorblind_friendly
palette monochrome
```

➡️ **Yes.** I'd also like Backstage to preview scenes under different palettes and simulated viewing conditions, allowing authors to identify problems before shipping.

---

### Q250 — Text readability


Should SPIEL provide standard capabilities for adjusting text size, spacing, contrast and presentation?

On a small display, larger text could require additional dialogue pages or a temporarily expanded conversation panel.

➡️ **Yes.** I'd have the text layout system reflow content automatically where practical. The compiler should identify important text that cannot be displayed under supported configurations.

---

### Q251 — Reduced motion and flashing


Should SPIEL allow players to reduce or disable screen shake, flashing effects, rapid transitions, decorative particles and other potentially uncomfortable visual effects?

➡️ **Yes.** Authors should be able to classify effects as decorative or informative and provide alternative cues when disabling an effect would otherwise conceal important information.

---

## Sound and alternative presentation

### Q252 — Captions for environmental sounds


Should SPIEL allow authors to associate meaningful textual descriptions with sound effects?

```spiel
sound dragon_roar
  caption "A tremendous roar from the bridge."

sound approaching_boat
  caption "A boat approaches from upstream."
```

➡️ **Yes.** This would benefit players who cannot hear the game, people playing with the sound muted and games in which sound provides important navigational information.

Oubliette is a particularly interesting candidate for this capability.

---

### Q253 — Describing the world without graphics


Should SPIEL allow an author to provide textual descriptions of rooms, characters, objects and changing conditions?

```spiel
room kitchen
  description
    "A small kitchen overlooking the river.
     A pie cools beside the open window."

  when window is closed
    description
      "The window is shut against the heat."
```

➡️ **Yes.** These descriptions could support screen readers on compatible platforms, text-based previews, debugging and alternative presentations of graphical adventures.

---

### Q254 — A text-adventure presentation


Given our Inform inspiration, should Spieler eventually be capable of presenting a suitably authored graphical adventure as a text adventure?

Imagine the same underlying kitchen scene rendered like this.

```text
UPSTAIRS KITCHEN

A pie cools beside the window.
Below, another boat approaches the bridge.

You can see a window, a pie and a staircase.

> OPEN WINDOW

You open the window.

> WAVE AT BOAT

A child in the back row waves back.
```

➡️ **Yes.** I'd make this an optional presentation mode for compatible games. The graphical and textual experiences could share the same world, objects, rules, dialogue and progression.

Some puzzles would naturally require alternate descriptions or interactions.

---

## Internationalization

### Q255 — Stable identifiers for text


Should SPIEL automatically assign stable identifiers to translatable dialogue, descriptions, menu labels and other player-facing text?

➡️ **Yes.** Authors should be able to write naturally, while the compiler maintains the information necessary to export translations, identify changed lines and reconnect translated material with its original context.

---

### Q256 — Translation context


Should translators receive contextual information alongside each piece of text?

For example:

```text
Speaker: Knight
Location: Stone bridge
Emotion: Offended
Audience: Dragon
Previous line: "Is that a real sword?"

Text:
  "It was real enough last Tuesday."
```

➡️ **Yes.** Context is particularly important in comedy. Backstage could eventually provide a translation workspace with character information, scene previews and the ability to test translated dialogue in place.

---

### Q257 — Language-dependent grammar


Should SPIEL provide facilities for pluralization, grammatical gender, pronouns, word order and other language-dependent constructions?

For example, displaying the number of remaining dragons might require more than appending an `s` to the English word.

➡️ **Yes.** I'd keep grammatical rules in language-specific resources and allow the precompiler to resolve as much as possible ahead of time.

---

### Q258 — Language-specific builds


Should authors be able to compile separate editions of a game for individual languages?

```sh
spiel build --target pico8 --language en
spiel build --target pico8 --language es
spiel build --target pico8 --language fr
```

➡️ **Yes.** This is particularly appropriate for PICO-8, where including several complete translations could consume valuable cartridge space. More capable targets could offer language selection during play.

---

### Q259 — Translating SPIEL itself


Should SPIEL eventually permit authors to write their actual source instructions in languages other than English?

For example, an author might write the Spanish equivalent of:

```spiel
cuando el jugador abre la ventana
  decir "¡Hola!"
```

➡️ **Yes, eventually.** I'd establish an English reference grammar first, then investigate language-specific vocabularies and grammars that produce the same underlying program representation.

This is a considerably larger undertaking than translating a game's dialogue, so I'd keep it a distinct future capability.

---

## Assistance and player preferences

### Q260 — A standard hint system


Should Spieler provide an optional framework for progressive hints?

For example, when attempting to find a convincing replacement for the dragon's roar:

1. *Perhaps somebody in town knows something about sound.*
2. *The theatre puts on a rather convincing performance.*
3. *Examine the washtub backstage.*
4. *Combine the washtub with the drainpipe.*

➡️ **Yes.** Authors should control the hints, their availability and how much they reveal. Spieler could use its knowledge of objectives and completed prerequisites to avoid suggesting something the player has already accomplished.

---

### Q261 — Detecting player frustration


Should games be able to recognize patterns suggesting that a player might benefit from assistance?

Examples might include repeatedly failing the same interaction, wandering between two rooms without making progress or attempting the same unsuccessful puzzle solution.

➡️ **Yes, with restraint.** I'd make assistance optional and configurable. Curiosity and experimentation should be allowed to continue without a character constantly interrupting to explain the puzzle.

---

### Q262 — Persistent accessibility preferences


Should accessibility preferences be stored independently of an individual saved game?

A player who prefers larger text, reduced motion and captions shouldn't have to reconfigure those preferences every time they begin a new adventure.

➡️ **Yes.** I'd also like compatible SPIEL games on a shared host, such as Cartport, to be capable of honoring common preferences when the player chooses to share them.

---

### Q263 — Accessibility testing through Monkey Lives


Should Monkey Lives be capable of simulating players with restricted input methods or access to information?

```spiel
monkey one_button
  controls single_button

monkey silent
  hearing none

monkey monochrome
  vision grayscale

monkey slow_reader
  reading speed 60 words per minute
```

➡️ **Yes.** This could help reveal puzzles that depend exclusively on sound, interfaces that demand simultaneous button presses and dialogue that disappears prematurely.

Such simulations would supplement testing with actual players who use those accommodations.

---

### Q264 — Accessibility as a build report


Should Backstage provide an accessibility report alongside the cartridge budget and Monkey Lives coverage reports?

An illustrative report might look like this.

```text
ACCESSIBILITY REVIEW

Dialogue overflow                 0
Uncaptioned essential sounds      2
Color-only distinctions           3
Unavoidable timed interactions    1
Missing object descriptions       7
Unsupported control alternatives  2
```

➡️ **Yes.** I'd distinguish verified problems, potential concerns and checks requiring human judgment. Authors could establish their own release requirements for particular categories.

---

I find **Q254 and Q263** especially interesting together.

If we describe a world thoroughly enough that a player can experience it through text, then we also have a structured way for a monkey to understand what a player has been told about that world. The same investment could support accessibility, automated exploration, debugging and an entirely different style of gameplay.

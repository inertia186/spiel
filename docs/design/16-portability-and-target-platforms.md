# Round 16 — Portability and target platforms

[Design record](README.md) · Q227–Q244 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

Our starting point remains PICO-8. I think it's worth preserving that constraint even as we consider more ambitious possibilities.

## The identity of a target

### Q227 — PICO-8 as the reference target


Should PICO-8 remain SPIEL's primary target, with new language capabilities ordinarily demonstrated on PICO-8 before we consider them mature?

➡️ **Yes.** I'd use PICO-8 to keep us disciplined about resource consumption, simplicity and efficient implementation. Capabilities explicitly intended for more powerful machines could be exceptions.

---

### Q228 — Additional target platforms


Should we establish an architectural intention to eventually support additional targets?

My proposed initial list would be:

| Target | Purpose |
|---|---|
| **PICO-8** | Primary fantasy-console target |
| **Picotron** | Larger and more ambitious fantasy-computer games |
| **Backstage** | Development, inspection and automated testing |
| **Web** | Standalone browser games independent of PICO-8 |
| **Desktop** | Native standalone games |
| **Headless** | Simulation, validation and automated playtesting without graphics |

➡️ **Yes.** I'd treat these as potential destinations, with PICO-8 and Backstage receiving our immediate architectural attention. We wouldn't need to implement all six to establish a useful framework.

---

### Q229 — Third-party targets


Should somebody outside the SPIEL project be able to develop a compiler backend for another platform without modifying SPIEL itself?

Imagine an enthusiast who wants to target TIC-80, an old home computer, a handheld console or even a text terminal.

➡️ **Yes.** I'd eventually provide a documented interface through which a target can declare its capabilities, consume compiled game definitions and produce its own executable output.

---

## Writing portable games

### Q230 — Explicit platform capabilities


Should each target describe its capabilities in a machine-readable form?

For example:

```spiel
target pico8
  resolution 128 by 128
  palette 16 colors
  controls 6 buttons
  audio channels 4
```

Additional capabilities could describe storage, networking, available fonts, numerical precision, processing limits and supported input devices.

➡️ **Yes.** The compiler could use this information to validate projects, select implementations and provide useful diagnostics before a game reaches the target.

---

### Q231 — Declaring game requirements


Should a game be able to declare the capabilities it requires independently of a particular machine?

```spiel
game "The Unexpected Exit"

requires
  graphics
  persistent storage
  directional input
  at least 2 action buttons

optional
  mouse
  speech
  widescreen
```

➡️ **Yes.** The compiler should be able to identify compatible targets and explain why a particular game cannot run on another one.

---

### Q232 — Platform-specific instructions


Should authors be able to explicitly provide different implementations for different platforms within the same project?

```spiel
for pico8
  use compact_inventory
  use pixel_portraits

for picotron
  use detailed_inventory
  use illustrated_portraits

for web
  enable mouse
  enable touch
```

➡️ **Yes.** I'd support conditional compilation and platform-specific resources while encouraging authors to keep shared game logic in one place.

---

### Q233 — Enhanced editions


Should the same SPIEL project be capable of producing substantially different editions of a game?

Imagine our adventure released in three forms.

- **PICO-8 Edition** — Compact pixel graphics, short dialogue and a carefully curated selection of rooms.
- **Picotron Edition** — Larger environments, additional animation and more elaborate conversations.
- **Desktop Edition** — Illustrated backgrounds, voice acting, accessibility options and additional chapters.

➡️ **Yes.** I'd let authors explicitly define editions that share a common world and story while adding or replacing selected content.

An edition should be a creative decision independent of the hardware target.

---

### Q234 — A minimum common denominator


Should SPIEL permit authors to use capabilities that have no reasonable equivalent on other platforms?

For example, a mouse-driven game could require a mouse. A game designed around PICO-8's unusual graphical characteristics could deliberately depend on them.

➡️ **Yes.** Portability should be available to authors who want it. It shouldn't prevent somebody from creating a game that celebrates a particular machine.

---

## Preserving gameplay across machines

### Q235 — A common numerical model


Should SPIEL provide a portable arithmetic model for calculations that need to behave consistently across platforms?

Consider Oscillarium's waveforms, Pixel's Progress's jumping physics or Oubliette's procedural generation. Small numerical differences could eventually produce substantially different outcomes.

➡️ **Yes.** I'd provide a well-defined portable arithmetic model alongside explicitly selected target-native arithmetic. Authors should know when their calculations depend on platform-specific behavior.

---

### Q236 — Independent simulation and rendering rates


Should SPIEL separate the rate at which a game updates its world from the rate at which it displays that world?

For example, the same adventure could simulate its world at 30 ticks per second while a more powerful machine renders interpolated animation at 60 frames per second or higher.

➡️ **Yes.** This would improve portability, deterministic replay and animation quality. Authors should retain precise control when a game deliberately depends on individual frames.

---

### Q237 — Abstract player intentions


Should game scripts primarily respond to meaningful actions instead of physical buttons?

```spiel
when player confirms
  examine selected object

when player cancels
  close inventory
```

With a separate input definition:

```spiel
controls pico8
  confirm z
  cancel x

controls desktop
  confirm enter
  cancel escape
```

➡️ **Yes.** I'd establish a logical input layer that can accommodate directional buttons, keyboards, controllers, mice, touchscreens and accessibility devices. Direct hardware input should remain available when necessary.

---

### Q238 — Cross-platform Monkey Lives


Should a Monkey Lives test written for one target be capable of running against another target?

For example:

```spiel
life friendly_passenger
  climb stairs
  open window
  wave at boat
  expect kid waves_back
```

The PICO-8 monkey might navigate with directional buttons. The desktop monkey might click the window.

➡️ **Yes.** Intent-based tests should be portable when the same actions exist. Exact button recordings should retain their original input and target information.

This would give us a way to establish that two editions deliver equivalent experiences even when their controls differ.

---

### Q239 — Cross-platform saved games


Should SPIEL eventually support transferring progress between compatible editions and platforms?

Imagine starting the adventure on a handheld device and continuing on a desktop with enhanced graphics.

➡️ **Yes.** I'd define a portable representation of shared progress, with explicit migration rules when editions differ. The author should decide what happens when a destination lacks a location, item or capability present in the original game.

---

## Delivering a game

### Q240 — A common build command


Should authors be able to build for multiple platforms using the same development tools?

```sh
spiel build --target pico8
spiel build --target picotron
spiel build --target web
spiel build --target desktop
spiel build --all
```

➡️ **Yes.** I'd make target selection part of the ordinary compiler workflow. Each backend could perform whatever additional packaging steps its platform requires.

---

### Q241 — Distinguishing native web builds from PICO-8 exports


Should SPIEL eventually support producing a genuine standalone web game independently of PICO-8's HTML export functionality?

This would give us two distinct browser delivery options.

- A PICO-8 game running through its browser player.
- A SPIEL game running through a dedicated browser runtime.

➡️ **Yes.** I'd preserve the existing PICO-8 delivery workflow while allowing a future browser backend to take advantage of capabilities such as larger displays, touch interfaces and additional accessibility features.

---

### Q242 — Building without proprietary development tools


Should as much of the SPIEL development workflow as possible function without requiring proprietary software?

For example, an author could write a game, compile its source, run Monkey Lives, inspect the world and generate a text-based cartridge using freely available tools. Platform-specific tools would be used where required for native execution, verification or packaging.

➡️ **Yes.** This would make SPIEL more approachable as an open-source project and enable contributors to participate without owning every supported platform.

We should clearly distinguish what our tools can validate independently from what requires actual execution on the target.

---

### Q243 — Archival and preservation


Should SPIEL projects be capable of producing a self-contained archival bundle containing everything necessary to reconstruct a game, subject to redistribution rights?

```text
unexpected-exit.spielproject
├── Source
├── Assets
├── Libraries
├── Dependency lock
├── Build configuration
├── Compiler version
├── Reference recordings
├── Regression tests
└── Rebuild instructions
```

➡️ **Yes.** I'd like somebody twenty years from now to have a reasonable chance of rebuilding one of our games, even if Cartport, GitHub or our original development machines no longer exist.

---

## A philosophical question

### Q244 — Is SPIEL itself a virtual platform?


Given everything we've agreed upon, should we eventually define an abstract SPIEL machine with well-specified semantics for entities, instructions, events, time, state and randomness?

Such a machine could have several implementations.

- PICO-8 could execute a highly optimized subset through generated Lua and compact interpreters.
- Backstage could execute the complete model with extensive inspection facilities.
- A browser could implement the same semantics using JavaScript or WebAssembly.
- Future targets could provide their own implementations.

➡️ **Yes, conceptually.** I'd establish a common execution specification without requiring every target to run a literal virtual machine. A compiler should remain free to generate specialized native code wherever it can preserve the specified behavior.

This could become the component that ties the entire framework together.

---

There's a rather enjoyable progression here.

We started with the idea of an adventure interpreter **for a fantasy console**. We're now discussing whether SPIEL should describe an abstract game machine that can be implemented on several platforms, including fantasy consoles.

I think our original constraint remains just as important, however. If we can't make the dragon wave at a passing boat on PICO-8, the grander architecture hasn't earned its keep.

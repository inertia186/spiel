# Round 1 — What are we actually building?

[Design record](README.md) · Q1–Q8 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

### Q1 — The ultimate ambition

Should it be our ambition to eventually express an entire game in SPIEL, including its rules, mechanics, assets and behavior, without requiring the author to write Lua?

➡️ **Yes.** I'd make that a long-term ambition while preserving the ability to adopt SPIEL incrementally. An author should be able to write an entire adventure in SPIEL or use three directives in an otherwise handwritten game.

---

### Q2 — The intended author

Should someone who understands game design but has never programmed be able to create a complete game using SPIEL?

➡️ **Yes.** A playwright should be able to write an adventure. A puzzle designer should be able to construct puzzles. Programming knowledge should become necessary only when introducing capabilities that the framework doesn't already provide.

---

### Q3 — Genre independence

Should SPIEL aspire to support virtually every genre represented in Cartport, including platformers, simulations, dungeon crawlers, puzzle games and adventures?

➡️ **Yes.** I'd give SPIEL a common foundation and allow specialized capabilities for different genres. Spieler would be the first specialized engine in that ecosystem.

---

### Q4 — The identity of Spieler

Should Spieler remain specifically an adventure engine, even if SPIEL eventually becomes capable of describing almost any game?

➡️ **Yes.** I'd preserve the distinction.

| Component | Responsibility |
|---|---|
| SPIEL | The language and authoring framework |
| SPIEL precompiler | Transforming source into cartridge-ready content and code |
| Spieler | Executing interactive adventures |
| Monkey Lives | Exercising and verifying games |

Other specialized engines could eventually join Spieler.

---

### Q5 — The importance of PICO-8

Should PICO-8 remain our primary platform while allowing SPIEL to eventually target other platforms, such as Picotron, a standalone Lua runtime or a browser?

➡️ **Yes.** I'd make PICO-8 the definitive first implementation. Wherever practical, the language should describe what happens in a game independently of how a particular machine accomplishes it.

---

### Q6 — Creative freedom

Should a player be able to experience two games built with Spieler without necessarily recognizing that they share an engine?

➡️ **Yes.** The controls, interface, dialogue presentation, camera, movement, visual style and pacing should be customizable. Even the familiar adventure-game verb interface should be optional.

This is particularly relevant given your observations about the demo controls.

---

### Q7 — Monkey Lives

Should Monkey Lives eventually be a framework-wide capability available to every SPIEL game, including games that use no Spieler runtime whatsoever?

➡️ **Yes.** I'd like an author to be able to describe how a game should behave, how an automated player can interact with it, and what constitutes success or failure. That should apply equally to solving a Feynjong deal, completing a platforming level, surviving a dungeon or getting a dragon onto a ride.

---

### Q8 — What drives development?

Should we develop SPIEL and Spieler through the needs of actual games, with the long-term vision guiding which capabilities we generalize?

➡️ **Yes.** I'd use Cartport as our proving ground. Each existing game presents a different challenge, and the untitled adventure gives us a reason to develop capabilities that none of our existing games currently need.

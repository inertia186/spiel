# Round 18 — Players, protagonists and multiplayer

[Design record](README.md) · Q265–Q284 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

## Who is the player?

### Q265 — Separating players from characters


Should SPIEL make a fundamental distinction between a player and the character that player controls?

For example:

```spiel
player one controls visitor
player two controls dragon
```

The visitor and dragon would remain ordinary actors in the world regardless of who controls them.

➡️ **Yes.** I'd treat players as sources of decisions and characters as inhabitants of the game world. A human, a monkey, an automated behavior or a recorded performance could potentially control the same character.

---

### Q266 — Switching protagonists


Should a single player be able to switch between multiple playable characters during an adventure?

Imagine switching between the visitor, the dragon and the knight. Each has access to different locations, abilities and information.

```spiel
when player enters dragon_den
  transfer control to dragon
```

➡️ **Yes.** I'd support both author-directed changes and player-selected switching. Each character should retain their position, inventory, relationships, knowledge and unfinished activities.

---

### Q267 — Multiple simultaneous perspectives


Should an author be able to present several perspectives on the same world simultaneously?

Imagine the visitor standing at the kitchen window while the dragon watches from the bridge.

```spiel
view upper
  follow visitor

view lower
  follow dragon
```

➡️ **Yes.** I'd support split screens, picture-in-picture views, surveillance monitors and other arrangements where practical. Multiple views could also be useful in single-player games.

---

### Q268 — Characters continuing without the player


When the player relinquishes control of a character, should that character be capable of resuming autonomous behavior?

The player might take temporary control of the knight to position him for a performance. Once control returns to the visitor, the knight resumes his ordinary duties.

➡️ **Yes.** I'd allow authors to specify what happens when control changes, including resuming a routine, remaining stationary, following another character or pursuing an assigned objective.

---

## Companions and delegated behavior

### Q269 — Companions


Should Spieler provide reusable capabilities for characters who accompany the player?

```spiel
companion dragon
  follow visitor
  maintain distance 12
  wait when instructed
  avoid crowded rooms
```

➡️ **Yes.** I'd support following, waiting, regrouping, navigating together and responding to simple instructions. Individual games could supply specialized companion behavior.

---

### Q270 — Giving instructions to other characters


Should a player be able to ask another character to perform an action using the same underlying vocabulary available to the player?

```spiel
ask knight to open gate
ask baker to distract guard
ask dragon to light lantern
```

➡️ **Yes.** The receiving character could consider their knowledge, abilities, obligations and relationship with the player before agreeing, refusing or proposing an alternative.

This would open up some wonderful opportunities for comedy.

---

### Q271 — Coordinated actions


Should SPIEL support actions that require several characters to cooperate?

```spiel
action lift piano
  requires 2 participants
  requires combined strength >= 80
  requires both participants near piano
```

➡️ **Yes.** Cooperative puzzle solving should work whether the participants are controlled by humans, autonomous characters or monkeys.

And we would finally have an explanation for how they get the piano into the bakery.

---

## Local multiplayer

### Q272 — Simultaneous multiplayer


Should SPIEL support multiple human players acting concurrently within the same game world?

Examples include cooperative adventures, competitive arcade games, shared farming and multiplayer puzzle solving.

➡️ **Yes.** I'd provide player-specific input, preferences, interfaces and state, subject to the capabilities of the target platform. Single-player games should incur no unnecessary multiplayer overhead.

---

### Q273 — Turn-based and pass-and-play multiplayer


Should SPIEL support multiplayer games in which several people share one controller or take alternating turns?

```spiel
game "Royal Succession"
  players 2 to 4
  turns clockwise

when turn ends
  conceal private information
  announce next player
```

➡️ **Yes.** This would be particularly suitable for board games, card games, strategy games and social deduction games on constrained hardware.

---

### Q274 — Asymmetric multiplayer


Should different players be able to have entirely different controls, abilities, objectives and interfaces within the same game?

Imagine our ride adventure with two human players.

- One explores the village as the visitor.
- The other operates the attraction from the control booth, controlling boats, lighting, effects and mechanical scenery.

Neither can solve the adventure independently.

➡️ **Yes.** I'd allow player roles to be independently defined. This could become an especially interesting application of SPIEL's world model and event system.

---

### Q275 — Private information


Should SPIEL understand that different players can legitimately possess different information about the same world?

```spiel
player one knows secret_passage
player two knows combination

secret culprit visible only to detective
```

➡️ **Yes.** I'd extend the knowledge system to accommodate separate players, teams and shared discoveries. The framework should help authors avoid accidentally revealing private information through the wrong interface.

---

### Q276 — Conflicting actions


Suppose two players attempt to pick up the same brass tray during the same simulation tick.

Should SPIEL provide explicit policies for resolving competing actions?

Possible policies include:

- First valid action succeeds.
- Random selection among valid participants.
- Alternating priority.
- Character attributes determine the winner.
- Both actions fail.
- A custom rule resolves the conflict.

➡️ **Yes.** I'd provide deterministic defaults and allow authors to override them. Multiplayer games should never accidentally duplicate a unique item because two players acted simultaneously.

---

## Monkeys as participants

### Q277 — Computer-controlled opponents


Should the strategies developed for Monkey Lives also be usable as the basis for computer-controlled opponents and companions in released games?

For example, a monkey that becomes proficient at a card game could eventually become an opponent the human player can challenge.

➡️ **Yes.** I'd allow suitable strategies to be compiled into runtime behavior. Expensive training, experimentation and search could remain on the development machine, with only the resulting decision-making capabilities shipped in the cartridge.

---

### Q278 — Monkeys playing against each other


Should Monkey Lives support tournaments in which competing strategies play against one another?

```spiel
tournament village_championship
  participants
    cautious
    aggressive
    opportunist
    veteran

  rounds 1000
  rotate starting player
  record win rates
```

➡️ **Yes.** This could be particularly useful for evaluating game balance, identifying dominant strategies and discovering whether one starting position provides an unfair advantage.

---

### Q279 — Human and monkey cooperation


Should a monkey be capable of occupying a vacant multiplayer role?

For example, a cooperative game designed for two players might provide an automated partner when only one human is available.

➡️ **Yes.** I'd support authors defining which roles can be automated, whether automation can be adjusted during play and what happens when a human assumes control.

---

### Q280 — Recorded players as ghosts


Should a recorded playthrough be capable of participating in another game session?

Consider:

- Racing against your previous performance.
- Watching a demonstration of a difficult jump.
- Cooperating with an earlier version of yourself.
- Completing a puzzle by coordinating with your previous life.

➡️ **Yes.** I'd support both noninteractive ghosts and recorded actors that participate in the simulation. The latter would need explicit rules for handling situations where the current world differs from the recorded one.

---

## Beyond local multiplayer

### Q281 — Network multiplayer


Should SPIEL's long-term architecture accommodate networked multiplayer on platforms capable of supporting it?

➡️ **Yes.** I'd design player identity, input, simulation and state ownership so that networked play remains possible. I would defer implementing a networking system until we have a concrete game and suitable target that require it.

PICO-8 should remain fully useful without network connectivity.

---

### Q282 — Asynchronous multiplayer


Should SPIEL support games in which players participate at different times?

For example, somebody could make a move in a strategy game, export the resulting state and pass it to another player. Alternatively, a shared host could manage the exchange.

➡️ **Yes.** This could build upon the persistence and portable state mechanisms we've already discussed. It would also enable interesting multiplayer experiences without requiring continuous connectivity.

---

### Q283 — Shared challenges


Should SPIEL support challenges that multiple independent players experience under identical starting conditions?

Imagine Cartport offering:

- Today's Feynjong deal.
- Today's Oubliette dungeon.
- A weekly Pixel's Progress speedrunning challenge.
- A procedurally generated mystery shared by everyone.

➡️ **Yes.** I'd allow authors to define a challenge through its seed, rules, content version, starting state and scoring criteria. Compatible hosts such as Cartport could distribute those challenges.

---

### Q284 — Verifiable performances


Should a player be able to submit a completed playthrough that another system can independently replay and verify?

Imagine somebody claiming to have completed a seemingly impossible dungeon. They could submit their recording, and Cartport could execute it against the corresponding game version to verify the claimed result.

➡️ **Yes.** I'd build upon Monkey Lives recordings, deterministic execution and cartridge identification. This could support competitions, leaderboards, community challenges and reproducible speedruns.

We should distinguish verifying that a recorded performance is possible from establishing that a human performed it unaided.

---

## An interesting consequence

We now have several potential ways to control the very same character.

| Controller | Source of decisions |
|---|---|
| Human | Live input |
| Autonomous actor | Authored behaviors and motivations |
| Monkey | Testing strategy |
| Veteran monkey | Accumulated experience |
| Ghost | Recorded input |
| Remote player | Network-delivered input |
| Director | Scripted choreography |

If we establish this distinction carefully, **a character doesn't need to know who or what is controlling it.** The character still has the same abilities, physical limitations, possessions and obligations.

That's a potentially powerful foundation for both gameplay and testing.

---

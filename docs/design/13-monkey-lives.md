# Round 13 — Monkey Lives

[Design record](README.md) · Q171–Q190 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

We've already established that Monkey Lives should support exact button recordings, scripted intentions, multiple levels of knowledge and deterministic replay across the entire SPIEL framework.

Let's explore what else a monkey should be capable of doing.

## The nature of a monkey

### Q171 — Monkeys as programmable characters


Should a monkey itself be something an author can define in SPIEL?

```spiel
monkey curious
  knowledge player
  prefers unexplored rooms
  examines unfamiliar objects
  talks to everyone
  avoids repeating unsuccessful actions
```

```spiel
monkey reckless
  knowledge player
  ignores warnings
  takes unnecessary risks
  tries unusual combinations
```

➡️ **Yes.** I'd let authors create reusable player personalities with behaviors, preferences, limitations and strategies. These could be shared through libraries just like other SPIEL definitions.

---

### Q172 — Different kinds of players


Should Monkey Lives include a standard collection of player personalities?

| Monkey | Behavior |
|---|---|
| **Random** | Presses buttons without understanding the game. |
| **Curious** | Investigates unfamiliar objects and locations. |
| **Impatient** | Skips dialogue, presses rapidly and rarely waits. |
| **Cautious** | Avoids danger and conserves resources. |
| **Collector** | Attempts to acquire everything. |
| **Completionist** | Pursues every objective and optional discovery. |
| **Speedrunner** | Attempts to finish as quickly as possible. |
| **Veteran** | Applies knowledge accumulated through previous lives. |
| **Contrarian** | Deliberately disobeys instructions and conventions. |
| **Destructive** | Attempts to invalidate assumptions and break game rules. |

➡️ **Yes.** Different monkeys should expose different weaknesses. The impatient monkey alone could be particularly valuable given our experience with rapid input and transitions in Feynjong.

---

### Q173 — Multiple lives and accumulated experience


Should monkeys be able to retain knowledge between playthroughs, learning from their previous mistakes?

For instance, a monkey playing Pixel's Progress might remember that a particular jump requires stepping backward before making its approach.

➡️ **Yes.** I'd distinguish between individual lives and the experience accumulated by a monkey across its lifetime. Tests should explicitly specify whether that experience is retained or reset.

---

### Q174 — Evolution of strategies


Should Monkey Lives eventually support automatically improving a playing strategy through repeated experimentation?

Imagine running a thousand generations of monkeys, varying their decisions and retaining strategies that improve survival or completion rates.

➡️ **Yes.** I'd support this as an optional development-machine capability. Authors should be able to define what constitutes improvement, inspect the resulting strategy and evaluate it against previously unseen scenarios.

This could turn some of our existing hill-climbing experiments into a standard framework feature.

---

## How a monkey interacts with a game

### Q175 — Playing by the rules


Should a monkey claiming to have completed a game be required to do so through controls available to a human player?

For instance, an omniscient monkey could know that the kitchen window needs to be opened, but it would still have to navigate to the kitchen and operate the controls.

➡️ **Yes.** I'd distinguish a legitimate playthrough from a test fixture that directly manipulates game state. Both are valuable, but their results establish different things.

---

### Q176 — Artificial starting conditions


Should an author be able to place a monkey into a specific situation without requiring it to play through the entire preceding game?

```spiel
scenario last_boat
  start in kitchen
  player has lantern
  window is open
  dragon is waiting
  next boat arrives in 5 seconds
```

Then:

```spiel
life investigate_last_boat
  begin with last_boat
  examine window
  expect boat arrives
```

➡️ **Yes.** I'd support reusable test scenarios, including deliberately improbable or normally unreachable states. The results should identify how the starting conditions were established.

---

### Q177 — Branching from a previous life


Should Monkey Lives allow us to take a recorded playthrough, return to a particular moment and explore different decisions from there?

Imagine a monkey has spent ten minutes reaching the Royal Theatre. We could branch its recording into several alternate futures.

```spiel
branch at entering_theatre
  try talking to manager
  try stealing costume
  try entering backstage
  try leaving immediately
```

➡️ **Yes.** This could dramatically reduce the cost of investigating difficult situations. The original recording should remain intact, with each alternate outcome retaining its ancestry.

---

### Q178 — Observing human players


Should SPIEL optionally support recording an actual human playthrough in the same format used by Monkey Lives?

A player could encounter a bug, save their recording and send it to the author. The author could replay it, inspect the game state and branch from the moment before the problem occurred.

➡️ **Yes.** I'd make this an explicit playtest capability, enabled with the player's knowledge. Where platform limitations permit, human and automated recordings should be interchangeable.

---

## Discovering defects

### Q179 — Invariants


Should an author be able to describe things that must always remain true, regardless of how the game is played?

```spiel
always
  inventory contains no duplicate unique items
  player occupies a valid location
  remaining lives >= 0
  score >= 0
```

For Feynjong:

```spiel
always
  remaining particle count is even
```

➡️ **Yes.** I'd make invariants a fundamental testing capability. Monkey Lives could check them after every relevant state change and capture the first violation.

---

### Q180 — Deliberate attempts to break the game


Should authors be able to instruct monkeys to pursue outcomes that are supposed to be impossible?

```spiel
challenge
  obtain two royal crowns
  enter theatre without ticket
  spend more money than player possesses
  complete adventure without meeting dragon
```

➡️ **Yes.** I'd let authors identify prohibited outcomes, suspected exploits and interesting challenges. Finding a successful route would produce a recording demonstrating exactly how it happened.

Of course, completing the adventure without meeting the dragon might turn out to be a wonderful secret ending.

---

### Q181 — Detecting unwinnable games


Should Monkey Lives be capable of investigating whether a player can reach a state from which the game can no longer be completed?

Consider a perfectly healthy character standing in a perfectly functional town, having accidentally sold the only object required to finish the adventure.

➡️ **Yes.** I'd make softlock investigation a dedicated testing capability. The framework should distinguish between:

- A demonstrated recovery route.
- A proven absence of a recovery route.
- A monkey that exhausted its search without finding one.

Those are three very different results.

---

### Q182 — Automatically minimizing failures


Suppose a monkey discovers a defect after 30,000 button presses.

Should Monkey Lives attempt to find the shortest sequence of actions that reproduces the same defect?

➡️ **Yes.** I'd preserve the original recording and generate a reduced reproduction where possible. A four-action explanation of a failure is considerably easier to investigate than twenty minutes of apparently unrelated gameplay.

The reduced recording would have to reproduce the same failure reliably.

---

### Q183 — Permanent regression tests


Should a discovered failure be convertible into a human-readable SPIEL regression test?

For example:

```spiel
life interrupted_ticket_exchange
  give ticket to porter
  await announcement
  dismiss announcement

  expect player has suitcase
  expect player lacks ticket
  expect suitcase count is 1
```

➡️ **Yes.** The framework could propose a regression test based on the recording, with the author confirming the intended behavior. The exact original inputs should remain available when the defect depends on timing.

---

## Measuring a game

### Q184 — Coverage


Should SPIEL automatically report which parts of a game have been exercised?

An illustrative report might look like this.

```text
MONKEY LIVES — The Unexpected Exit

Lives played                 10,000
Completed adventures          3,842

Rooms visited                 27 / 28
Objects examined              84 / 91
Conversation branches        142 / 176
Puzzle solutions               9 / 12
Endings discovered             2 / 3
Invariants violated                0

Unvisited room
  theatre_cellar
```

➡️ **Yes.** I'd want coverage measured in terms meaningful to the game author, alongside conventional code and instruction coverage. Authors should be able to investigate exactly which branches remain unexplored.

---

### Q185 — Discoverability


Should Monkey Lives attempt to measure how difficult it is to discover a solution, independently of how difficult it is to execute?

For instance, an omniscient monkey might solve the dragon's problem in thirty seconds. A curious monkey with only player-visible information might spend an hour examining the bakery.

➡️ **Yes.** Comparing those results could identify obscure clues, poorly communicated mechanics and unexpected distractions.

I'd be careful to describe this as evidence about the simulated players. Actual human playtesting remains essential.

---

### Q186 — Game balance


Should authors be able to use Monkey Lives to establish explicit expectations about game balance?

```spiel
experiment beginner_dungeon
  play 1000 lives
  using novice

  expect completion rate between 60% and 80%
  expect average duration under 10 minutes
  expect no unavoidable deaths
```

➡️ **Yes.** I'd support repeatable experiments with controlled seeds, player strategies, budgets and measurable outcomes. Results should include enough information to distinguish meaningful changes from random variation.

---

### Q187 — First-class hill climbing


Should the hill-climbing methodology we've been developing in Cartport become a formal part of Monkey Lives?

For example:

```spiel
hill first_attempt
  using experienced_player
  seeds 1 through 144
  measure levels completed without retry
  target 144
  preserve previous best
```

➡️ **Yes.** I'd support explicitly defined measurements, baselines, targets, regression thresholds and historical comparisons.

The framework should also distinguish between improving the monkey, improving the game and correcting the measurement itself.

---

## Watching the monkeys

### Q188 — A spectator mode


Should we be able to actually watch a monkey play a game?

Imagine choosing a recorded life and watching it at normal speed, accelerated speed or one frame at a time.

➡️ **Yes.** I'd make visual replay an important development capability. There's a substantial difference between reading that a monkey failed to climb a staircase and watching it walk into the same flowerpot forty-seven times.

---

### Q189 — Explaining decisions


Should a monkey be capable of explaining why it made a particular decision?

For example:

```text
12:04   Entered bakery.

12:05   Selected brass tray.
        Goal: construct replacement dragon.
        Reason: passenger described two yellow eyes.

12:07   Attempted to take tray.
        Result: baker refused.

12:08   Selected conversation with baker.
        Reason: obtain permission.
```

➡️ **Yes.** Strategy-driven monkeys should expose the observations, goals and decision rules that led to their actions. Random monkeys should identify the relevant random selection.

This would help us determine whether a confusing result belongs to the game or the monkey.

---

### Q190 — A Monkey Lives laboratory


Should Monkey Lives eventually have its own graphical development environment?

I'm imagining something where an author could:

- Launch batches of monkeys.
- Watch individual playthroughs.
- Inspect the current world state.
- Browse failures and replay recordings.
- Compare builds and strategies.
- Examine coverage and heat maps.
- Branch from previous decisions.
- Track hills and regressions.
- Export reproducible test cases.

➡️ **Yes.** I'd develop the underlying capabilities as command-line tools and public interfaces first, then build a graphical laboratory around them. Cartport could eventually offer an optional demonstration of that environment.

---

There's something particularly appealing about the direction this is going.

An author could spend an afternoon writing a little adventure, leave a thousand monkeys playing it overnight, and return the following morning to discover:

- Three ways to solve a puzzle they hadn't anticipated.
- A conversation nobody managed to discover.
- A bakery from which there is no escape.
- A monkey that completed the adventure without ever getting off the boat.
- And somebody who somehow acquired seven dragons.

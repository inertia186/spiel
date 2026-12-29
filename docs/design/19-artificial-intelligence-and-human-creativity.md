# Round 19 — Artificial intelligence and human creativity

[Design record](README.md) · Q285–Q304 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

We've already established that SPIEL must be capable of operating entirely offline without generative AI. I consider that an important foundational decision.

Let's explore what additional possibilities become available when an author *chooses* to work with AI.

## AI-assisted authoring

### Q285 — Designing SPIEL for AI authors


Should we deliberately design SPIEL to be easy for AI coding agents to understand, generate, inspect and modify alongside human authors?

➡️ **Yes.** A consistent grammar, meaningful vocabulary, explicit relationships, deterministic compilation and excellent diagnostics would benefit both. I'd consider AI-assisted development a first-class authoring workflow.

---

### Q286 — Natural language to SPIEL


Should Backstage eventually allow an author to describe a desired scene in ordinary conversational language?

For example:

> Add a nervous little man who operates the bridge. He's terrified of the dragon but pretends otherwise. He should occasionally check his pocket watch and become increasingly agitated if a boat is late.

Backstage could propose character definitions, behaviors, dialogue and corresponding Monkey Lives tests.

➡️ **Yes.** I'd have the assistant produce ordinary, editable SPIEL source. The author could inspect, accept, modify or reject the proposed changes. The resulting game would remain independent of the AI that helped create it.

---

### Q287 — Conversational editing


Should an author be able to request changes to an existing game conversationally?

For example:

> Make the dragon slightly more impatient, but only after the player has promised to find a replacement.

Or:

> The bakery puzzle is too obvious. Give me three alternative solutions that use objects already present in the village.

➡️ **Yes.** I'd want the assistant to understand the existing project's vocabulary, relationships, objectives and constraints before proposing changes. Backstage could display the affected definitions and a reviewable comparison.

---

### Q288 — AI as a creative collaborator


Should Backstage support brainstorming independently of implementation?

An author could ask:

- What could the knight be hiding?
- What are five amusing uses for the brass tray?
- How could the player solve this puzzle without stealing anything?
- Which characters have unexplored relationships?
- Does this ending contradict anything established earlier?

➡️ **Yes.** I'd make a clear distinction between discussing ideas and changing the project. An author should be able to spend an afternoon developing a story without committing any of those ideas to the game.

---

### Q289 — A project-specific creative brief


Should a SPIEL project contain an optional, human-readable description of its creative intentions?

For example:

```spiel
vision
  genre comedy adventure

  tone
    gentle absurdity
    theatrical humor
    occasional melancholy

  principles
    reward curiosity
    avoid permanent death
    never ridicule the player

  avoid
    modern internet references
    breaking the fourth wall
```

This could guide human collaborators, AI assistants and certain development-time checks.

➡️ **Yes.** I'd treat creative direction as part of the project's development material, with no runtime cost unless the game explicitly uses it.

---

## Integrating external development tools

### Q290 — An agent-friendly command-line interface


Should SPIEL expose essentially every important development capability through command-line tools that AI agents can operate directly?

For example:

```sh
spiel inspect dragon
spiel references brass_tray
spiel validate
spiel build
spiel test
spiel budget
spiel replay failure-42
```

➡️ **Yes.** I'd provide both readable output for human developers and structured output for automation. This would make SPIEL usable from Codex, Claude Code, conventional development environments and continuous integration systems.

---

### Q291 — An MCP server


Should SPIEL eventually provide an official Model Context Protocol server exposing its development capabilities to compatible AI assistants?

An assistant could potentially ask the project directly:

- Which rooms contain the dragon?
- What prevents the player from completing this objective?
- Which assets consume the most cartridge space?
- What happened during the last failed Monkey Life?
- Can this proposed change fit inside the cartridge?

➡️ **Yes.** I'd build the MCP server around the same underlying interfaces used by Backstage and the command-line tools. Read-only inspection, project modification and execution should have distinct permissions.

---

### Q292 — Context-efficient project exploration


Should SPIEL provide specialized tools for retrieving only the information relevant to a particular development task?

Suppose a game contains 500 rooms and an AI assistant is investigating a problem with the bakery window.

The assistant could request a focused collection containing:

- The window definition.
- Both views of the window.
- Relevant interactions and events.
- Associated artwork.
- Tests and failed recordings.
- Dependencies that affect its behavior.

➡️ **Yes.** This could substantially improve the reliability and efficiency of AI-assisted maintenance. It would also be useful for human authors investigating unfamiliar projects.

---

## AI-assisted assets

### Q293 — Generating development assets


Should Backstage support optional integrations with generative tools for creating artwork, sprites, animation concepts, sound effects and other assets?

➡️ **Yes.** I'd provide an import and conversion workflow that respects target limitations. Generated material should become ordinary project assets that the author can inspect, edit, replace and preserve.

The author should be able to use the same workflow with assets created entirely by hand.

---

### Q294 — Preserving the origin of assets


Should SPIEL optionally maintain provenance information describing how assets were created?

For example:

```text
Asset: dragon_idle

Author: Anthony
Origin: Hand-edited generated artwork
Source: dragon-concept.png
Palette conversion: village
Last modified: 2026-12-29
```

This could also include attribution, license information and source material supplied by collaborators.

➡️ **Yes.** I'd keep provenance alongside the development assets, independently of the cartridge, with facilities for producing credits and identifying missing licensing information.

---

### Q295 — Generating within a resource budget


Should an AI assistant working with SPIEL be able to understand and respect explicit resource limits?

For example:

> Add a working grandfather clock to the bakery. You have four sprite slots and 85 Lua tokens available. Reuse existing sound effects.

➡️ **Yes.** The assistant should be able to build its proposed change, measure its actual cost and revise it when necessary. The compiler would remain the authority on whether the result fits.

---

## AI-assisted testing

### Q296 — AI-generated Monkey Lives


Should an AI assistant be able to examine a game's source and propose automated playtests that the author hasn't considered?

Examples might include:

- Giving the dragon two conflicting instructions.
- Leaving during a scheduled performance.
- Attempting to sell an essential puzzle item.
- Saving while a character is changing rooms.
- Interrupting a conversation with another conversation.

➡️ **Yes.** I'd have the assistant generate ordinary, reproducible Monkey Lives definitions that can become part of the permanent test suite.

---

### Q297 — An AI-controlled monkey


Should Monkey Lives support an optional AI-controlled player that approaches a game through observation, reasoning and experimentation?

Imagine giving a monkey this instruction:

> You are visiting an amusement park. Your objective is to discover what happens beyond the bridge. You have never played this game before.

The monkey could inspect available information, develop hypotheses, choose actions and periodically reconsider its strategy.

➡️ **Yes.** I'd keep its access to information configurable and record its observations, selected actions and stated explanations. Successful playthroughs should be reproducible through ordinary deterministic replay without requiring another AI invocation.

---

### Q298 — Automated investigation and repair


Should Backstage eventually support a workflow in which an AI assistant investigates a failed Monkey Life, proposes a correction and verifies it against the game's existing tests?

For example:

```text
Failure detected
  Duplicate suitcase after interrupted exchange

Investigation
  Inventory grant executed twice

Proposed correction
  Move grant after conversation resumes

Verification
  Original failure reproduced
  Corrected reproduction passed
  Existing regression suite passed
  Cartridge cost unchanged
```

➡️ **Yes.** I'd support a reviewable cycle of reproduction, investigation, proposed correction and verification. Authors should retain control over whether the correction becomes part of their game.

---

### Q299 — AI-assisted optimization


Should SPIEL allow an assistant to search for more efficient implementations while preserving behavior?

Imagine asking:

> Recover 400 tokens without changing gameplay, removing dialogue or reducing the artwork.

The assistant could investigate alternative data representations, consolidation of repeated behaviors and more efficient runtime implementations.

➡️ **Yes.** I'd combine this with our budget reports, deterministic recordings and regression tests. Every claimed improvement should include measured savings and an explanation of what was verified.

---

## AI during gameplay

### Q300 — Runtime generative AI


Should SPIEL's architecture eventually accommodate optional runtime AI capabilities on platforms that support them?

This might include characters capable of unscripted conversation, dynamically generated quests or responses to free-form player input.

➡️ **Yes, as an optional extension.** I'd keep the core language and traditional Spieler runtime fully functional without it. Games using a runtime AI service should explicitly declare that dependency and define what happens when it becomes unavailable.

---

### Q301 — Authority over the game world


If an AI-controlled character improvises dialogue, should the game's established rules remain authoritative over what that character can actually accomplish?

Suppose an AI-controlled baker tells the player:

> Of course! You can have the royal crown.

Unfortunately, the baker doesn't own the royal crown.

➡️ **Yes.** An AI character could lie, misunderstand, speculate or make a promise. Actually transferring the crown would require a valid action through the game's ordinary rules.

That distinction protects the integrity of the simulation while leaving plenty of room for interesting dialogue.

---

### Q302 — Recording nondeterministic responses


Should games that use external AI services be capable of preserving the responses received during a particular playthrough?

➡️ **Yes.** Where appropriate and with suitable privacy controls, Monkey Lives should be able to replay recorded responses without invoking the external service again. That would allow us to investigate a specific failure even if the underlying model subsequently changes.

---

## Independence and author control

### Q303 — Provider independence


Should SPIEL avoid depending on any particular AI provider, model or subscription?

➡️ **Yes.** I'd support optional integrations through documented interfaces, including local models where suitable. The author should choose their tools, determine what project information can leave their machine and control associated costs.

---

### Q304 — A completely AI-free development experience


Should we explicitly guarantee that somebody can install SPIEL, follow its tutorials, write a complete game, test it, debug it and distribute it without ever needing an AI account, API key or internet connection after obtaining the required tools?

➡️ **Absolutely yes.** I'd make this a permanent project principle.

AI assistance should be an opportunity available to authors who want it.

---

## A particularly interesting possibility

I can imagine somebody starting Backstage, creating a project and spending an afternoon working like this:

> **Author:** I'd like to make a game about a lighthouse keeper who discovers that the lighthouse is attracting ships.
>
> **Assistant:** What does the keeper believe the lighthouse is supposed to be doing?
>
> **Author:** Keeping them away, obviously.
>
> **Assistant:** And when did he first notice that wasn't happening?

The author develops the premise through conversation, gradually creates scenes, defines rules, watches monkeys explore the island and eventually downloads a playable cartridge.

Everything the assistant helped produce remains readable, editable, testable and available to the author independently.

In a sense, **SPIEL could become a common language between a human game designer, an AI collaborator and a game engine.**

---

We've crossed **300 questions**, and there are still some important areas to resolve. In particular, we've discussed what SPIEL should eventually accomplish much more extensively than how we should actually build it.

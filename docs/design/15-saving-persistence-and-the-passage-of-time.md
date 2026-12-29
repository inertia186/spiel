# Round 15 — Saving, persistence and the passage of time

[Design record](README.md) · Q211–Q226 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

We've spent considerable time discussing how a world comes into existence and how it behaves. Now we need to decide what happens to that world when the player goes away.

## Remembering the game

### Q211 — Automatic persistence


Should SPIEL be capable of determining which portions of a game's state need to be saved, without requiring an author to manually implement serialization?

➡️ **Yes.** I'd have the compiler derive a persistence plan from the game's definitions. Authors should be able to examine that plan, customize it and understand its storage requirements.

---

### Q212 — Different lifetimes for state


Should authors be able to specify how long a particular piece of information survives?

```spiel
remember score for this game
remember visited rooms for this adventure
remember unlocked chapters permanently
forget temporary effects when leaving room
```

Possible lifetimes might include:

| Lifetime | Survives until |
|---|---|
| Action | The current action finishes |
| Scene | The current scene ends |
| Visit | The player leaves the location |
| Life | The character dies |
| Session | The game closes |
| Adventure | The player starts a new game |
| Profile | The player explicitly clears their progress |

➡️ **Yes.** This would be useful across virtually every genre represented in Cartport.

---

### Q213 — Saving anywhere


Should an author be able to allow the player to save at virtually any moment, including during conversations, animations and interrupted performances?

Imagine saving while the knight is halfway through his oath of vengeance, with a conversation about his knees suspended in the background.

➡️ **Yes, where the target permits it.** I'd support complete snapshots as well as smaller saves taken at safe points. The compiler should explain when a particular save policy exceeds the available storage.

---

### Q214 — Checkpoints and autosaving


Should checkpoints be expressible as ordinary SPIEL instructions?

```spiel
checkpoint entering_village

when player discovers secret_passage
  autosave

when dragon boards boat
  checkpoint final_performance
```

➡️ **Yes.** Authors could establish automatic recovery points, chapter boundaries and named states. Monkey Lives could also use these checkpoints as starting points for experiments.

---

### Q215 — Multiple save slots and player profiles


Should SPIEL provide an abstraction for save slots and player profiles, allowing individual target platforms to implement them according to their capabilities?

➡️ **Yes.** An author could request multiple adventures, shared achievements and individual preferences. The precompiler should identify which arrangements are practical on the selected target.

---

## Undo, retries and alternate histories

### Q216 — Undo as a framework capability


Should SPIEL provide built-in support for undoing actions?

Feynjong already benefits from undo. An adventure might allow the player to reconsider a fatal decision. A strategy game might permit rewinding a complete turn.

```spiel
allow undo
  history 10 actions
```

➡️ **Yes.** I'd let authors establish undo boundaries and limits. Depending on the game, SPIEL could use snapshots, recorded changes or deterministic reconstruction.

---

### Q217 — Preserving knowledge through failure


Should some information be capable of surviving death, undo or a return to an earlier checkpoint?

Imagine the player discovers a secret passage, dies and returns to the beginning. The character may have forgotten the passage, but the human player certainly hasn't.

➡️ **Yes.** Authors should be able to distinguish character knowledge, player discoveries and permanent progression. This could also support time-loop adventures and roguelikes.

---

### Q218 — Restoring randomness


When the player restores a saved game or undoes an action, should the random number generators ordinarily return to their previous states?

For example, repeatedly reloading immediately before opening a treasure chest would ordinarily reveal the same treasure.

➡️ **Yes.** I'd restore randomness by default to preserve consistency and reproducibility. Authors could deliberately introduce rerolling or changing circumstances as a game mechanic.

---

### Q219 — Alternative timelines


Should games be able to explicitly manipulate their own history as part of gameplay?

```spiel
remember timeline before_explosion

when player activates time_machine
  restore timeline before_explosion
  retain player knowledge
```

➡️ **Yes.** I'd expose selected persistence and restoration capabilities to game authors. The technology supporting saves and Monkey Lives could also enable time travel, alternate realities, parallel timelines and games where previous attempts become part of the story.

---

## Persistent worlds

### Q220 — Time passing while the game is closed


Should an author be able to specify whether a world continues to evolve while the player is away?

Consider Aggreculture. A player plants tomatoes on Monday evening and returns on Thursday.

```spiel
while away
  advance crop growth
  preserve player health
  suspend hostile encounters
```

➡️ **Yes, where a suitable clock is available.** I'd make this an explicit choice. The normal behavior should be to resume the world exactly as the player left it.

---

### Q221 — Efficient representation of persistent state


Should the compiler automatically exploit knowledge of the game to reduce the amount of information required for a save?

For example:

- Eight solved exhibits can be represented by eight bits.
- A door with four possible states needs only two bits.
- An unchanged generated room may need no additional storage.
- A character's default properties needn't be repeatedly stored.

➡️ **Yes.** I'd treat save-data optimization as another precompiler responsibility. Backstage should provide a detailed breakdown of storage consumption and identify opportunities for improvement.

---

### Q222 — Portable save codes


Should SPIEL support generating human-readable passwords or compact codes that players can use to transfer progress between machines?

Imagine somebody starts an adventure on Cartport, then wants to continue on a handheld PICO-8 device.

```text
Continue your adventure

  BAKER-7K4M-DRAGON-92
```

➡️ **Yes.** Where progress can be represented compactly, this would be particularly valuable for fantasy consoles. The framework could generate codes with error detection and explain which portions of progress they preserve.

---

## When the game itself changes

### Q223 — Stable identities


Should SPIEL assign persistent identities to objects, locations, characters and other saved resources independently of their names or positions in the source code?

For example, renaming `brass_tray` to `serving_platter` shouldn't cause an existing player's inventory to lose the item.

➡️ **Yes.** I'd maintain stable identities during compilation and provide explicit facilities for renaming, replacing and retiring persistent definitions.

---

### Q224 — Save migration


Should authors be able to describe how saved games from earlier versions are upgraded?

```spiel
migrate from version 1
  replace old_lantern with brass_lantern
  set player reputation to neutral

  if player is in demolished_tower
    move player to town_square
```

➡️ **Yes.** The compiler should identify incompatible changes and help authors provide migrations. Monkey Lives could test old saves against new releases.

---

### Q225 — Protecting existing saves


Should SPIEL make it difficult for a game update to accidentally destroy a player's existing progress?

➡️ **Yes.** I'd validate stored data before using it, detect incompatible versions, preserve existing saves during failed migrations wherever possible and require explicit handling of destructive changes.

A player shouldn't lose twenty hours of progress because somebody rearranged the kitchen.

---

### Q226 — Save compatibility as a release test


Should previously recorded save states become part of a project's automated regression suite?

For example:

```spiel
test upgrade_from_first_release
  load saved game "before_bridge"
  expect player has lantern
  expect dragon remembers player
  expect bridge is accessible
```

➡️ **Yes.** I'd encourage authors to preserve representative saves from significant releases. The test suite could verify that players can continue their adventures after an upgrade, including reaching subsequent objectives.

---

## Something particularly interesting

There's an opportunity here to unify several capabilities we've been discussing.

| Capability | Underlying requirement |
|---|---|
| Saving a game | Capture world state |
| Loading a game | Restore world state |
| Undo | Restore an earlier state |
| Monkey Lives | Reproduce a sequence of states |
| Time-travel debugging | Inspect earlier states |
| Branching experiments | Explore alternate states |
| Time-loop adventures | Selectively restore states |
| Save migration | Transform states between versions |

Perhaps SPIEL should eventually have a common internal model for describing and transferring world state, with different storage strategies for different circumstances. A development machine could afford a comprehensive snapshot, while a PICO-8 cartridge might retain only a handful of carefully packed values.

We should investigate that architectural possibility when we get to implementation.

---

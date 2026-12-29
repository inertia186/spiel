# Round 5 — How the player experiences a game

[Design record](README.md) · Q43–Q56 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

I'd like to distinguish what Spieler is *capable* of doing from the experience it provides when an author hasn't customized anything.

## Movement and interaction

### Q43 — Walking around


Should Spieler support direct character movement, where the player uses the directional controls to walk around a scene?

Our current demos allow the player to cycle through interactive objects. The character doesn't actually need to walk over to them.

➡️ **Yes.** I'd make direct movement the default for our adventure. Walking down that little street you had only ever seen from the boat is central to the fantasy. Authors should retain the ability to create games with entirely different navigation models.

---

### Q44 — Point and click


Should Spieler also support traditional point-and-click interaction, including a movable cursor, mouse input where available, and automatic character navigation?

➡️ **Yes.** An author should be able to choose between direct movement, point and click, cycling through targets, menu-driven navigation or a combination. Ideally, the underlying story scripts would remain identical.

---

### Q45 — Walkable areas and pathfinding


Should an author be able to draw or describe the areas through which characters can travel, allowing Spieler to determine how to reach a destination?

```spiel
room kitchen
  walkable floor
  obstacle table
  obstacle stove

  interaction window
    approach from south
    face north
```

➡️ **Yes.** Spieler should understand walkable areas, obstacles, approach points and facing directions. Authors could supply a simple collection of waypoints for inexpensive navigation or use more sophisticated pathfinding when the game warrants it.

---

### Q46 — Physical proximity


Should interacting with something ordinarily require the character to be close enough to perform the action?

For example, the player could look at a window from across the room, but would have to approach it to open it.

➡️ **Yes.** I'd let individual actions specify their physical requirements.

```spiel
action look
  range visible

action open
  range touch

action shout
  range audible
```

If automatic navigation is enabled, Spieler could walk the character into position before performing the action.

---

## Verbs and discovery

### Q47 — A default interaction model


Should Spieler offer a context-sensitive interaction model specifically designed around PICO-8's limited controls?

My proposed default would be:

| Control | Normal play |
|---|---|
| Directional buttons | Walk |
| Z | Perform the suggested action or confirm |
| X | Open additional actions and inventory |
| Directional buttons in a menu | Select an option |
| Z in a menu | Confirm |
| X in a menu | Cancel or go back |

➡️ **Yes.** I'd make the most common interaction immediately accessible while keeping the richer vocabulary available through a secondary interface. Authors could replace this entire arrangement.

---

### Q48 — A traditional verb interface


Should Spieler include an optional classic adventure-game interface with a persistent list of verbs?

For example:

```text
 GIVE      OPEN      WALK TO
 PICK UP   CLOSE     LOOK AT
 USE       PUSH      TALK TO
```

➡️ **Yes.** I'd treat this as one of several standard interface designs supplied with Spieler. It could be particularly useful for games that encourage experimentation with unusual combinations of verbs and objects.

---

### Q49 — Discovering interactive objects


Should authors be able to decide whether interactive objects are automatically identified to the player?

Consider three possible experiences.

- An icon appears whenever the character approaches something interesting.
- Holding a button highlights everything interactive in the current room.
- The player must discover interactive objects through observation and experimentation.

➡️ **Yes.** I'd support all three, with proximity feedback and an optional highlight feature as the default. Authors could deliberately conceal objects when discovery is part of a puzzle.

---

### Q50 — Entertaining unsuccessful actions


Should Spieler encourage authors to provide interesting responses to actions that don't advance the game?

For instance, the player attempts to pick up the dragon.

> **You**
> I think I'm going to need a bigger pocket.
>
> **Dragon**
> I've been working on that.

➡️ **Yes.** I'd support responses at several levels of specificity, from a particular combination of verb and object through to a general fallback. Authors could supply collections of responses to avoid repeating the same joke.

Trying something ridiculous should sometimes be its own reward.

---

## Inventory and puzzle solving

### Q51 — Combining objects


Should an inventory item be usable on another inventory item, an actor, a location or an object in the environment?

```spiel
use drainpipe with washtub
use brass_tray with dragon
give pie to knight
pour water into lantern
```

➡️ **Yes.** I'd make interactions involving multiple entities a fundamental language capability. This would also support crafting, trading, equipment, cooking and machinery in other genres.

---

### Q52 — Protecting the pleasure of deduction


Should Spieler avoid automatically revealing which inventory item solves a particular puzzle?

Suppose the player approaches a locked door while carrying a key, a fish and a brass tray.

Should Spieler automatically offer **Unlock with key**, or should the player have to think of using the key?

➡️ **I'd recommend requiring the player to make the connection by default.** Spieler can make performing an action easy while leaving the deduction to the player. Authors could enable automatic item selection for routine interactions or as an accessibility option.

---

### Q53 — Multiple solutions


Should a puzzle be capable of accepting several solutions, including solutions that the author didn't individually anticipate?

Perhaps the player can convince the knight to leave his post, distract him, impersonate an official, or arrange for somebody else to relieve him.

➡️ **Yes.** I'd let authors describe a desired world condition independently of the means by which the player achieves it.

```spiel
objective cross_bridge
  complete when knight permits passage
    or bridge is unguarded
    or player has crossed river
```

Monkey Lives could then search for alternative solutions and unintended shortcuts.

---

### Q54 — Unwinnable situations


Should Spieler provide explicit support for preventing players from accidentally making an adventure impossible to complete?

Imagine eating the only pie that could persuade the knight to abandon his post.

➡️ **Yes.** I'd provide authors with tools to identify important objects, irreversible decisions, required conditions and recovery opportunities. Monkey Lives should actively seek situations in which the player remains alive and free to move but can no longer finish the game.

Authors could still deliberately create games with permanent consequences.

---

## Presentation

### Q55 — Perspective and camera


Should Spieler support more than one perspective within the same game?

Our ride adventure might benefit from several.

- A scrolling side view while riding in the boat.
- A three-quarter view while walking through town.
- A close-up of the kitchen window.
- A first-person view while examining a mechanism.
- A wide establishing shot of the bridge during a performance.

➡️ **Yes.** I'd allow each scene to define its own presentation, camera behavior, scrolling, depth ordering and interaction method. The physical window should retain its identity throughout every view.

---

### Q56 — Cinematic direction


Should SPIEL provide a vocabulary for directing scenes, much as somebody might write stage directions in a screenplay?

```spiel
fade to black
cut to bridge

camera follow dragon
dragon looks toward river

pause 1 second

say dragon "what happens next?"

pan to approaching_boat over 3 seconds
fade out
```

➡️ **Yes.** Camera movement, actor positioning, lighting, transitions, timing and visual emphasis should be available to authors as reusable instructions. This could also support opening sequences, tutorials, attract modes and endings for games that otherwise make very little use of Spieler.

---

One thing I particularly want to preserve throughout these decisions is **the player's freedom to be curious**.

Getting off the ride is itself an act of curiosity. It would be fitting if the entire adventure rewarded the player for wondering what would happen if they tried something the game didn't explicitly suggest.

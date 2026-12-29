# Round 12 — Graphics, artwork, animation and sound

[Design record](README.md) · Q151–Q170 · Accepted direction · [Implemented syntax](../language/SPIEL.md)

PICO-8 already provides wonderful little tools for drawing sprites, constructing maps and composing sound effects. I would hate for SPIEL to inadvertently take that experience away from an author.

At the same time, our precompiler gives us opportunities to create assets that would be tedious to produce manually.

## Artwork and asset creation

### Q151 — Respecting native editors


Should an author be able to continue using PICO-8's native sprite, map, sound and music editors while using SPIEL for the rest of the game?

➡️ **Yes.** I'd allow an editable PICO-8 cartridge to serve as an asset source. SPIEL could extract the relevant resources during compilation, allowing artists to work entirely within their familiar environment.

---

### Q152 — Asset ownership


Should each asset have an explicitly identified authoritative source?

For example:

| Asset | Authoritative source |
|---|---|
| Dragon sprites | PICO-8 sprite editor |
| Kitchen background | External PNG |
| Brick wall | Procedural SPIEL drawing |
| Character dialogue | SPIEL source |
| Dragon's roar | PICO-8 sound editor |

➡️ **Yes.** The precompiler should understand which resources it owns and which belong to the author. It should detect conflicting ownership and protect manually edited artwork from accidental regeneration.

---

### Q153 — A drawing language


Should SPIEL provide its own vocabulary for constructing artwork out of drawing instructions?

```spiel
drawing cottage
  rectangle walls at 4 12 size 24 16 brown
  triangle roof from 2 12 to 16 2 to 30 12 red
  rectangle door at 13 18 size 6 10 dark_brown
  window at 7 16
  window at 22 16
```

➡️ **Yes.** I'd make drawings reusable definitions that can be rendered into finished assets during compilation or drawn dynamically during gameplay.

This would be particularly useful for architecture, vegetation, geometric patterns and interface elements.

---

### Q154 — Parametric artwork


Should an author be able to define artwork that accepts parameters?

```spiel
drawing cottage
  parameter width
  parameter height
  parameter roof_color
  parameter chimney
  parameter windows

  ...
```

```spiel
draw cottage
  width 32
  height 24
  roof_color red
  chimney true
  windows 3
```

➡️ **Yes.** A single cottage definition could produce an entire village of visually related buildings. Artists could establish a visual language for a game without individually drawing every variation.

---

### Q155 — Transforming and combining assets


Should SPIEL support creating new artwork through transformations of existing artwork?

```spiel
sprite dragon_left
  mirror dragon_right

sprite angry_dragon
  copy dragon
  replace green with red
  overlay angry_eyes

sprite damaged_shield
  copy shield
  overlay cracks
```

➡️ **Yes.** I'd support mirroring, rotation, recoloring, cropping, layering, masking and compositing. The precompiler could decide whether a transformation warrants another stored asset or can be performed inexpensively during drawing.

---

### Q156 — Palette independence


Should authors be able to define meaningful color names and themes independently of the target platform's numerical palette?

```spiel
palette village
  sky dark_blue
  sunlight yellow
  stone light_gray
  shadow dark_purple

palette village_night
  sky black
  sunlight orange
  stone dark_gray
  shadow dark_blue
```

➡️ **Yes.** An artist could draw using conceptual colors and change the appearance of an entire scene by selecting another palette. The compiler should report colors that cannot be represented faithfully on a particular target.

---

## Constructing scenes

### Q157 — Layers and depth


Should Spieler understand that a scene consists of multiple visual layers?

```spiel
room village
  layer sky
  layer distant_hills
  layer buildings
  layer street
  layer actors
  layer foreground
  layer interface
```

➡️ **Yes.** I'd support fixed layers, scrolling layers, parallax, foreground objects and automatic depth ordering where appropriate.

The player should be able to walk behind a tree, in front of a house and underneath a bridge without requiring a bespoke drawing routine for every situation.

---

### Q158 — Visual attachment points


Should artwork be able to define named positions that other objects and effects can attach to?

```spiel
sprite dragon
  anchor feet at 16 31
  anchor mouth at 28 8
  anchor eyes at 24 5
  anchor speech at 16 0
```

Then:

```spiel
emit fire from dragon mouth
attach spectacles to dragon eyes
```

➡️ **Yes.** This would simplify positioning characters, holding equipment, emitting particles, displaying speech and aligning animation frames of different sizes.

Perhaps it would even help future announcers find their way down from the rafters.

---

### Q159 — Collision and interaction geometry


Should artwork be allowed to define separate areas for drawing, physical collision, interaction and occlusion?

A large tree might occupy 32×48 pixels, while only its trunk prevents the player from walking through it.

```spiel
object oak
  appearance oak_tree
  collision trunk
  interaction entire_tree
  foreground branches
```

➡️ **Yes.** These areas serve different purposes. Authors should be able to define them visually or through SPIEL, with sensible defaults for simpler games.

---

## Animation

### Q160 — Reusable animation definitions


Should an animation be an independent asset that can be shared, modified and applied to different entities?

```spiel
animation walk
  frames 1 2 3 2
  duration 0.4 seconds
  repeat

animation wave
  frames 4 5 6 5 4
  duration 1 second
  repeat twice
```

➡️ **Yes.** I'd support named animations, varying frame durations, looping, reversing, pauses and completion events. Multiple characters could share animation timing while supplying their own artwork.

---

### Q161 — Animation events


Should individual animation frames be capable of triggering game events?

```spiel
animation strike
  frame windup for 4 ticks
  frame swing for 3 ticks
  frame impact for 2 ticks
    play sound clang
    apply damage
  frame recover for 5 ticks
```

➡️ **Yes.** This would synchronize footsteps, impacts, projectiles and other effects. Essential game events should be identified explicitly so that skipping or interrupting an animation doesn't accidentally lose them.

---

### Q162 — Procedural animation


Should SPIEL support movement and visual effects that are calculated mathematically instead of relying on individually drawn frames?

```spiel
animate lantern
  sway between -8 and 8 degrees
  period 3 seconds

animate boat
  bob vertically by 2 pixels
  period 2 seconds

animate ghost
  drift toward player
  fade in and out
```

➡️ **Yes.** I'd include reusable movement patterns, interpolation, easing, oscillation and other mathematical effects. Oscillarium already gives us an interesting foundation for thinking about wave-driven animation.

---

### Q163 — Particle systems


Should effects such as smoke, sparks, rain, snow, splashes, falling leaves and dragon fire be available as configurable capabilities?

```spiel
effect dragon_fire
  emit from dragon mouth
  direction west
  colors yellow orange red
  lifetime 20 ticks
  maximum particles 32
  gravity upward
```

➡️ **Yes.** I'd support both reusable presets and custom definitions, with explicit resource limits. Authors could decide how important an effect is when the target platform is under load.

---

## Sound and music

### Q164 — Sound as an environmental property


Should sounds be associated with things in the game world?

```spiel
actor dragon
  sound walking heavy_steps
  sound breathing low_rumble
  sound angry tremendous_roar

object clock
  sound idle ticking
  sound activate chime
```

➡️ **Yes.** This would allow an author to give entities recognizable acoustic identities. The runtime could manage when those sounds should be heard, based on behavior, location and available resources.

---

### Q165 — Sound priorities


PICO-8 has four simultaneous audio channels. Should SPIEL provide a way to manage competing sounds automatically?

Imagine music is playing, rain is falling, the knight is walking, a clock is ticking and the dragon suddenly roars.

➡️ **Yes.** I'd support sound categories, priorities, interruption policies and optional channel reservations. The dragon's roar could temporarily take precedence over the clock without permanently disrupting the soundtrack.

---

### Q166 — Procedural sound effects


Should SPIEL provide a language for constructing sound effects from parameters and transformations?

```spiel
sound door_slam
  character heavy
  duration short
  pitch low
  decay rapid
```

```spiel
sound distant_door_slam
  derive from door_slam
  reduce volume
  soften attack
```

➡️ **Yes.** I'd allow authors to work at several levels of detail, from configurable sound recipes to explicit waveform and envelope instructions. Where possible, the compiler could turn these definitions into native PICO-8 sound data ahead of time.

---

### Q167 — Music direction


Should authors be able to describe when music changes in response to the game world?

```spiel
when player enters village
  play music village_theme

when dragon approaches
  transition to danger_theme

when dragon falls asleep
  resume village_theme
```

➡️ **Yes.** I'd support named musical cues, transitions, looping, variation and contextual changes. The author could direct the soundtrack independently of how the musical material was composed.

---

### Q168 — Shared source material for audio and graphics


Should SPIEL allow the same underlying mathematical or procedural definition to influence both visual and audio output?

Oscillarium is a particularly interesting example. A waveform could determine the shape of a plotted line, the behavior of an animation and characteristics of a sound.

➡️ **Yes.** I'd make reusable mathematical definitions available to multiple systems. A game could establish a meaningful relationship between what the player sees, hears and manipulates.

---

## Artistic direction

### Q169 — A visual style as a reusable library


Should SPIEL allow authors to package an entire artistic style into a reusable library?

Imagine:

```spiel
import style storybook

room bakery
  building cottage
  furniture wooden_table
  lighting warm
  weather rain
```

The style library might supply palettes, drawing recipes, animation conventions, fonts, textures, shadows and interface components.

➡️ **Yes.** A talented artist could develop a visual vocabulary that another author uses to construct a consistent world. Individual assets and presentation choices should remain replaceable.

---

### Q170 — A distinction between logical and physical resolution


Should a game be able to describe its world independently of the number of pixels available on the target platform?

For example, a room could be defined as 20 tiles wide regardless of whether those tiles are rendered at 8×8 or 16×16 pixels.

➡️ **Yes.** I'd support logical coordinates, tiles and physical pixels. Authors working specifically with PICO-8 should retain exact pixel control, while projects intended for multiple platforms could use more abstract measurements.

---

We're now describing a framework in which an author could create a village by hand, generate it from rules, construct it from a library of architectural drawings or combine all three approaches.

And, crucially, that village could be compiled into an ordinary PICO-8 map and sprite sheet. The finished cartridge might need absolutely no knowledge of how the village was constructed.

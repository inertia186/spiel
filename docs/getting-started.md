# The Last Boat

The last boat is leaving. You are locked in the attic. There's a lamp
on a table and a door with a brass handle. Where did you put the key?

## 1. Make an editable copy

[Install SPIEL](../README.md#get-started) and run these commands from
the same directory. Pick a new directory name for each copy.

```sh
spiel example lamp attic
spiel run attic/lamp.spiel
```

The copy contains [the story](../src/spiel/examples/lamp/lamp.spiel),
[art and scenery](../src/spiel/examples/lamp/lamp.p8) and
[a playthrough](../src/spiel/examples/lamp/lamp.lives.spiel).
The art file is a template. Load the built cartridge to play.

## 2. Catch the boat

Press **Z** to light the lamp. A key appears. Press **Right**, then **Z**
to take it. The cursor returns to the lamp. Press **Right** to select
the door. In the development checkout, **hold X** and press **Right**
to select the key. Keep holding **X** and press **Z** to unlock the
door. Releasing **X** before pressing **Z** puts the key away.

In the published 0.1.0 package, tap **X** to select the key and then
press **Z**.

## 3. Read the scene

Open `attic/lamp.spiel`. The first declaration, `start attic`, chooses the
starting room. The actor, objects and item each name a sprite slot in the
template. The indented `frame` lines name alternate drawings.

The room places each entity by its top-left pixel. The key starts hidden.
Here is the first action.

```text
  on light lamp
    show lamp lit
    unless has key
      show key idle
```

The handler gives the lamp a **light** verb. The first instruction changes
the lamp's appearance. The next two lines reveal the key unless the player
already holds it. The **take** handler adds it to the inventory.

The door offers **open** when the player is empty-handed. It gives a hint
until the door opens. Using the key runs a different handler.

```text
  on use key with door
    show door open
    say player "just in time for the last boat."
```

Change the last line to `say player "wait for me!"`. Keep the indentation
and lowercase text. The template supplies the sprites and draws the attic.
SPIEL inserts the compiled story and Spieler at its `-- insert spieler` line.

## 4. Build and test your version

```sh
spiel check attic/lamp.spiel
spiel build attic/lamp.spiel
spiel test --cart build/lamp.p8 --lives attic/lamp.lives.spiel
```

The test checks that the key appears, enters your inventory and opens
the door. It also runs a random life. Try `spiel run attic/lamp.spiel` to
read your new ending. The tests check the speaker and door state, so you
can change the wording freely.

## 5. Add another room

Study a multi-file project by copying The Ride. Supply the art template
explicitly when it has a different name from the first story file.

```sh
spiel example ride river
spiel build river/riverbank.spiel river/kitchen.spiel river/bridge.spiel \
  --template river/ride.p8 -o build/ride.p8
spiel test --cart build/ride.p8 --lives river/ride.lives.spiel
```

See [the language reference](language/SPIEL.md) for how the stairs connect
the rooms and how the shared window remembers its appearance. Follow the
`two_rows` life to see how the knight and the child help the dragon.

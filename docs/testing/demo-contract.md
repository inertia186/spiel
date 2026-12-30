# Spieler first sketch

Run two small adventures from the existing SPIEL examples with identical
engine code. The ride uses a window visible from two rooms. The station
adds a conversation, a ticket and a recurring station announcement.

The player can select a visible target, choose a verb and try a carried
item. A closed window should get a joke. Two waves before the next boat
should get one reply. Leaving cancels a pending wave but keeps the window
open. Walk and wave while the boat passes, including on its first tick.
At the station, change a highlighted option or exchange a ticket while
the announcement continues. Neither caption should require a button.
With the announcement marked `cutscene`, restore the highlighted option
afterward and never repeat a ticket exchange.

Keep the scripts editable and the carts standalone. Leave other games'
builds alone. Test both carts in native PICO-8 before adding more rooms.

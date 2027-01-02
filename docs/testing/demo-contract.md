# Spieler first sketch

Run two small adventures from the existing SPIEL examples with identical
engine code. The ride shows the same window from the boat, dock and kitchen. The station
adds a conversation, a ticket and a recurring station announcement.

The player can select a visible target, choose a verb and try a carried
item. The landing appears once per trip and waits while the player reads.
Board again to see the same window from the water. A closed window
should get a joke. Two waves before the next boat
should get one reply. Leaving cancels a pending wave but keeps the window
open. Walk and wave while the boat passes, including on its first tick.
Invite the dragon and ask the knight to cover the show. A returned
wave saves two rows, even when it came before the invitation. Board
with the dragon, keep the ride photo and show it to him on the bridge.
Ordinary service resumes after that trip. Play again with the wrench.
The top of the bridge gives a clue. Tuning the echo underneath replaces
the knight's roar. Tuning before meeting the dragon must still require
his invitation. Both routes leave the wrench available for the pie.

Hold X and select an item with Left/Right in each demo. Up/Down should
change the action without moving the player. Release X to cancel or
press Z while holding X to confirm. Hold Z after climbing to check
that the player stays upstairs. Hold Z when talking to the porter and
check that the game leaves the question open. At the bridge, check that Return
works on every row at the left edge. Check that the dock sign adds
**Board now** when the second requirement is met. On the riverbank
a yellow arrow should mark the boat until you collect the ride photo.
The kitchen should distinguish **Wave sent** from **2 rows saved** and
point back to the stairs when the boat is ready.

Walk down to the bridge rail. Hold an item selected while the knight
speaks. Release X, wave to a passing boat and reserve
both seats without opening the kitchen window. A player one pixel back
from the rail cannot reach the child.

At the station, change a highlighted option or exchange a ticket while
the announcement continues. Neither caption should require a button.
With the announcement marked `cutscene`, restore the highlighted option
afterward and never repeat a ticket exchange.

Keep the scripts editable and the carts standalone. Leave other games'
builds alone. Test both carts in native PICO-8 before adding more rooms.

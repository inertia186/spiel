# 0007 · Acknowledge a player action

**Experimental for 0.2**

A wave at the kitchen window can succeed several seconds before a
passenger waves back. The player needs to know immediately that the
game received the gesture. Picking up a ticket during an announcement
also benefits from a short confirmation.

Use `notice "text"` in an action or fallback. A foreground line of
dialogue would require another press. A background line could wait
behind the announcer. One transient line under any caption keeps the
menu and controls visible. The story still owns the eventual result.

There is one slot and no queue. A newer notice replaces the old one.
Another action or a room change clears it early. Keep essential clues
in the world or in repeatable dialogue because a player may miss a
notice. Monkey Lives checks the countdown and Backstage traces the
source line that supplied the text.
